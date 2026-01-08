"""
FastAPI main application with query, status, and tool endpoints.

Provides the REST API for the AI Agent system with streaming support,
health checks, and tool invocation.
"""

from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional, Dict, Any
import json

from app.config import get_settings
from app.api.models import QueryRequest, QueryResponse, ToolRequest, StatusResponse
from app.agent.agent_adapter import get_agent_adapter, AgentEvent
from app.agent.ollama_adapter import OllamaAdapter
from app.vectorstore.chroma_store import ChromaDBStore
from app.tools.registry import get_tool_registry
from app.utils.logging import setup_logging

logger = setup_logging(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Agent API",
    description="API for AI Agent with RAG and tool calling capabilities",
    version="0.1.0"
)

# Add CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances (initialized on startup)
agent_adapter = None
vector_store = None
tool_registry = None


@app.on_event("startup")
async def startup_event():
    """
    Initialize components on application startup.
    
    Sets up vector store, tool registry, and agent adapter
    for handling requests.
    """
    global agent_adapter, vector_store, tool_registry
    
    logger.info("Initializing FastAPI application...")
    
    # Initialize vector store
    vector_store = ChromaDBStore()
    logger.info(f"Vector store initialized with {vector_store.get_collection_count()} documents")
    
    # Initialize tool registry
    tool_registry = get_tool_registry()
    logger.info(f"Tool registry initialized with {len(tool_registry.get_all_tools())} tools")
    
    # Initialize agent adapter
    agent_adapter = get_agent_adapter(
        adapter_type="langchain",
        vector_store=vector_store,
        tools=tool_registry.get_all_tools()
    )
    logger.info("Agent adapter initialized")


@app.get("/")
async def root():
    """
    Root endpoint.
    
    Returns:
        Welcome message
    """
    return {
        "message": "AI Agent API",
        "version": "0.1.0",
        "endpoints": {
            "query": "/api/query",
            "status": "/api/status",
            "tools": "/api/tools/{tool_name}"
        }
    }


@app.post("/api/query")
async def query(request: QueryRequest):
    """
    Process a query with the AI agent.
    
    Supports both streaming and non-streaming responses with
    RAG retrieval and tool calling.
    
    Args:
        request: Query request with query text and options
        
    Returns:
        StreamingResponse (if stream=True) or QueryResponse
    """
    logger.info(f"Received query request (stream={request.stream})")
    
    if request.stream:
        # Return streaming response
        async def event_generator():
            """
            Generate Server-Sent Events for streaming.
            
            Yields formatted SSE events from agent processing.
            """
            try:
                for event in agent_adapter.ask(
                    request.query,
                    session_id=request.session_id,
                    stream=True,
                    conversation_history=request.conversation_history
                ):
                    # Format as SSE
                    event_data = json.dumps(event.to_dict())
                    yield f"data: {event_data}\n\n"
                
                # Send final done event
                yield f"data: {json.dumps({'type': 'done'})}\n\n"
                
            except Exception as e:
                logger.error(f"Error during streaming: {str(e)}")
                error_event = {
                    "type": "error",
                    "error": str(e)
                }
                yield f"data: {json.dumps(error_event)}\n\n"
        
        return StreamingResponse(
            event_generator(),
            media_type="text/event-stream"
        )
    else:
        # Non-streaming response
        try:
            events = list(agent_adapter.ask(
                request.query,
                session_id=request.session_id,
                stream=False,
                conversation_history=request.conversation_history
            ))
            
            logger.info(f"Received {len(events)} events from agent")
            
            # Extract final event data
            final_event = next(
                (e for e in reversed(events) if e.type == AgentEvent.FINAL),
                None
            )
            
            if not final_event:
                raise HTTPException(status_code=500, detail="No final response from agent")
            
            logger.info(f"Final event data type: {type(final_event.data)}, value: {final_event.data}")
            
            # Extract sources
            sources = []
            for event in events:
                if event.type == AgentEvent.RAG_SOURCES:
                    if isinstance(event.data, dict):
                        sources = event.data.get("sources", [])
                    break
            
            # Handle final event data
            if isinstance(final_event.data, dict):
                response_text = final_event.data.get("text", "")
            else:
                # If data is a string, use it directly
                response_text = str(final_event.data)
            
            return QueryResponse(
                text=response_text,
                sources=sources,
                session_id=request.session_id or "default"
            )
            
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            import traceback
            logger.error(traceback.format_exc())
            raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/status", response_model=StatusResponse)
async def status():
    """
    Get health status of all system components.
    
    Checks connectivity to Ollama, ChromaDB status, and
    tool registry availability.
    
    Returns:
        StatusResponse with component health information
    """
    import os
    
    logger.info("Status check requested")
    logger.info(f"ENV OLLAMA_URL: {os.environ.get('OLLAMA_URL', 'NOT SET')}")
    
    current_settings = get_settings()
    logger.info(f"SETTINGS ollama_url: {current_settings.ollama_url}")
    
    # Check Ollama health
    ollama_adapter = OllamaAdapter()
    ollama_healthy = ollama_adapter.check_health()
    
    # Check ChromaDB
    chroma_healthy = True
    chroma_count = 0
    try:
        chroma_count = vector_store.get_collection_count()
    except Exception as e:
        logger.error(f"ChromaDB health check failed: {e}")
        chroma_healthy = False
    
    # Check tools
    tools_count = len(tool_registry.get_all_tools())
    
    # Overall status
    overall_healthy = ollama_healthy and chroma_healthy
    
    return StatusResponse(
        status="healthy" if overall_healthy else "degraded",
        ollama={
            "healthy": ollama_healthy,
            "url": current_settings.ollama_url,
            "model": current_settings.ollama_model
        },
        chroma={
            "healthy": chroma_healthy,
            "document_count": chroma_count
        },
        tools={
            "count": tools_count,
            "available": [tool.name for tool in tool_registry.get_all_tools()]
        }
    )


def verify_tool_token(x_tool_token: Optional[str] = Header(None)) -> str:
    """
    Verify tool authentication token.
    
    Args:
        x_tool_token: Token from X-Tool-Token header
        
    Returns:
        Validated token
        
    Raises:
        HTTPException: If token is invalid
    """
    settings = get_settings()
    
    if x_tool_token != settings.demo_tool_token:
        raise HTTPException(
            status_code=401,
            detail="Invalid tool token"
        )
    
    return x_tool_token


@app.post("/api/tools/{tool_name}")
async def execute_tool(
    tool_name: str,
    request: ToolRequest,
    token: str = Depends(verify_tool_token)
):
    """
    Execute a tool by name with parameters.
    
    Requires authentication via X-Tool-Token header.
    
    Args:
        tool_name: Name of the tool to execute
        request: Tool request with parameters
        token: Validated authentication token
        
    Returns:
        Tool execution result
    """
    logger.info(f"Tool execution requested: {tool_name}")
    
    result = tool_registry.execute_tool(tool_name, **request.parameters)
    
    if not result.get("ok"):
        raise HTTPException(
            status_code=400,
            detail=result.get("error", "Tool execution failed")
        )
    
    return result


@app.get("/api/tools")
async def list_tools():
    """
    List all available tools with their schemas.
    
    Returns:
        List of tool definitions
    """
    return {
        "tools": tool_registry.get_tool_schemas()
    }
