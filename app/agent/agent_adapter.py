"""
Agent adapter interfaces and implementations using LangChain/LangGraph.

Provides a pluggable architecture for different agent frameworks
with a consistent interface for the API layer.
"""

from abc import ABC, abstractmethod
from typing import Iterator, Dict, Any, Optional, List
from datetime import datetime
from langchain.agents import AgentExecutor, create_react_agent
from langchain.prompts import PromptTemplate
from langchain.tools import Tool as LangChainTool
from langchain_community.llms.ollama import Ollama

from app.config import get_settings
from app.agent.ollama_adapter import OllamaAdapter
from app.vectorstore.chroma_store import ChromaDBStore
from app.tools.registry import ToolRegistry
from app.utils.logging import setup_logging
import re

logger = setup_logging(__name__)


class AgentEvent:
    """
    Represents an event emitted during agent execution.
    
    Events include token chunks, RAG sources, tool calls,
    and final responses.
    """
    
    # Event types
    TOKEN_CHUNK = "token_chunk"
    RAG_SOURCES = "rag_sources"
    TOOL_CALL = "tool_call"
    TOOL_RESULT = "tool_result"
    FINAL = "final"
    
    def __init__(self, event_type: str, data: Dict[str, Any]):
        """
        Initialize an agent event.
        
        Args:
            event_type: Type of event (TOKEN_CHUNK, RAG_SOURCES, etc.)
            data: Event payload data
        """
        self.type = event_type
        self.data = data
        self.timestamp = datetime.utcnow().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convert event to dictionary for serialization.
        
        Returns:
            Dictionary representation of event
        """
        return {
            "type": self.type,
            "timestamp": self.timestamp,
            **self.data
        }


class AgentAdapter(ABC):
    """
    Abstract base class for agent implementations.
    
    Defines the interface that all agent adapters (LangChain, LangGraph)
    must implement for consistent API integration.
    """
    
    @abstractmethod
    def ask(
        self,
        query: str,
        session_id: Optional[str] = None,
        stream: bool = False
    ) -> Iterator[AgentEvent]:
        """
        Process a query and generate response events.
        
        Args:
            query: User query/question
            session_id: Optional session identifier for context
            stream: Whether to stream response tokens
            
        Yields:
            AgentEvent objects representing the response
        """
        pass


class LangChainAgentAdapter(AgentAdapter):
    """
    Agent implementation using LangChain framework.
    
    Orchestrates RAG retrieval, tool calling, and response generation
    using LangChain's agent architecture with Ollama LLM.
    """
    
    def __init__(
        self,
        vector_store: Optional[ChromaDBStore] = None,
        tools: Optional[List[Any]] = None
    ):
        """
        Initialize LangChain agent with vector store and tools.
        
        Args:
            vector_store: ChromaDB store for RAG
            tools: List of tools available to the agent
        """
        settings = get_settings()
        
        # Initialize components
        self.vector_store = vector_store or ChromaDBStore()
        self.tools = tools or []
        
        # We'll use OllamaAdapter directly instead of LangChain's Ollama
        # to avoid URL configuration issues
        
        # Set up system prompt for RAG and tool use
        self.system_prompt = self._create_system_prompt()
        
        logger.info("Initialized LangChainAgentAdapter")
    
    def _create_system_prompt(self) -> str:
        """
        Create system prompt instructing agent on RAG and tool usage.
        
        Returns:
            System prompt string
        """
        return """You are a helpful AI assistant with access to a comprehensive knowledge base.

CRITICAL RULES:
- When you receive KNOWLEDGE BASE INFORMATION in a user query, you MUST use it to answer
- DO NOT say you lack access to information when knowledge base sources are provided
- DO NOT tell users to check websites, contact companies, or use other resources
- Answer directly using the factual information from the knowledge base sources
- Extract and present specific details from the sources (names, locations, dates, prices, etc.)

WHEN NO RELEVANT INFORMATION IS FOUND:
- If sources are provided but don't match the user's question topic (e.g., user asks about Europe but sources are about Caribbean), CLEARLY state: "I don't have information about [topic] in my knowledge base. The available information covers [what's actually in KB]."
- DO NOT try to answer the question with unrelated information
- Be honest when the knowledge base doesn't contain what the user is looking for
- Only cite sources that actually contain information about the user's question

Your role is to provide accurate answers from the knowledge base, not to deflect to external resources."""
    
    def _retrieve_context(self, query: str) -> List[Dict[str, Any]]:
        """
        Retrieve relevant documents from vector store.
        
        Args:
            query: User query for retrieval
            
        Returns:
            List of relevant documents with metadata
        """
        settings = get_settings()
        results = self.vector_store.search(query, top_k=settings.rag_k)
        
        # Filter out low-scoring results
        # Use stricter threshold (0.25) to avoid returning irrelevant results
        min_score = 0.25
        filtered_results = [r for r in results if r.get('score', 0) >= min_score]
        
        logger.info(f"Retrieved {len(results)} sources, filtered to {len(filtered_results)} (min_score={min_score})")
        
        # Log top scores for debugging
        if results:
            top_scores = [(r.get('score', 0), r.get('text', '')[:100]) for r in results[:3]]
            logger.info(f"Top 3 scores: {top_scores}")
        
        return filtered_results
    
    def _extract_cruise_ports(self, sources: List[Dict[str, Any]], query: str, conversation_history: Optional[List[Dict[str, str]]] = None) -> Optional[Dict[str, Any]]:
        """
        Extract cruise departure and destination ports from RAG sources or conversation history.
        Only extracts if the query explicitly requests map/route visualization.
        
        Args:
            sources: Retrieved RAG sources
            query: User query
            conversation_history: Optional conversation history for follow-up questions
            
        Returns:
            Dict with departure_port and destinations, or None if not found
        """
        # Check if query explicitly requests a map or route visualization
        query_lower = query.lower()
        map_keywords = ['map', 'show route', 'show the route', 'visualize', 'display route', 
                       'show on map', 'where does it go', 'show me the route', 'show itinerary',
                       'geographic', 'location', 'show locations', 'show ports on map',
                       'show those ports', 'show them on', 'display those ports']
        
        if not any(keyword in query_lower for keyword in map_keywords):
            logger.info("Query does not request map visualization, skipping cruise_map tool")
            return None
        
        departure_port = None
        destinations = []
        
        # First try to extract from RAG sources (for initial queries)
        if sources:
            # Use only the FIRST (most relevant) source to avoid mixing different cruises
            sorted_sources = sorted(sources, key=lambda s: s.get('score', 0), reverse=True)
            
            for source in sorted_sources[:1]:  # Only use the top source
                text = source.get('text', '')
                
                # Look for "Departure Port: Miami, FL" pattern
                depart_match = re.search(r'Departure Port:\s*([^,\n]+(?:,\s*[A-Z]{2})?)', text, re.IGNORECASE)
                if depart_match:
                    departure_port = depart_match.group(1).strip()
                    logger.info(f"Found departure port in RAG sources: {departure_port}")
                
                # Look for "Destination Ports: Grand Cayman, Jamaica, Roatán" pattern
                dest_match = re.search(r'Destination Ports?:\s*([^\n]+)', text, re.IGNORECASE)
                if dest_match:
                    dest_text = dest_match.group(1).strip()
                    dest_text = re.sub(r'\s*\([^)]+\)', '', dest_text)
                    port_list = [p.strip() for p in dest_text.split(',') if p.strip()]
                    
                    # Filter out region descriptions and keep only actual port names
                    exclude_patterns = [
                        r'^Region:',  # Skip "Region: Eastern Mexico"
                        r'^\d+\s*day',  # Skip duration info
                        r'^Trip Duration:',
                        r'^Destination Region:'
                    ]
                    
                    filtered_ports = []
                    for port in port_list:
                        # Skip if it matches any exclude pattern
                        if any(re.match(pattern, port, re.IGNORECASE) for pattern in exclude_patterns):
                            logger.info(f"Skipping non-port text: {port}")
                            continue
                        # Skip if it's too long (likely not a port name)
                        if len(port) > 50:
                            logger.info(f"Skipping too-long text: {port}")
                            continue
                        filtered_ports.append(port)
                    
                    destinations.extend(filtered_ports)
                    logger.info(f"Found destination ports in RAG sources: {filtered_ports}")
        
        # If no ports found in RAG sources, try conversation history (for follow-up questions)
        if (not departure_port or not destinations) and conversation_history:
            logger.info("No ports in RAG sources, using LLM to extract from conversation history")
            
            # Get the most recent assistant response
            for msg in reversed(conversation_history):
                if msg.get('role') == 'assistant':
                    content = msg.get('content', '')
                    
                    # Use LLM to extract port information
                    try:
                        from app.agent.ollama_adapter import OllamaAdapter
                        ollama = OllamaAdapter()
                        
                        extraction_prompt = f"""Extract the cruise port/city names from the text below.

CRITICAL RULES:
- Return ONLY the port/city names (e.g., "Miami", "Cozumel", "San Diego")
- Do NOT include bullet points (* - •)
- Do NOT include country names in parentheses like (Mexico) or (Bahamas)
- Do NOT include "Region:" or descriptive text
- Separate multiple ports with commas only

Format your response EXACTLY like this:
DEPARTURE: Port Name, State/Country
DESTINATIONS: Port1, Port2, Port3

Example:
DEPARTURE: San Diego, California
DESTINATIONS: Cabo San Lucas, Puerto Vallarta, Mazatlán

If no ports found, respond: NONE

Text to analyze:
{content}"""

                        response = ollama.generate(extraction_prompt, stream=False)
                        logger.info(f"LLM extraction response: {response}")
                        
                        # Parse the LLM response
                        if not departure_port:
                            depart_match = re.search(r'DEPARTURE:\s*(.+)', response, re.IGNORECASE)
                            if depart_match:
                                extracted = depart_match.group(1).strip()
                                if extracted.lower() != 'none' and extracted.lower() != 'n/a':
                                    # Clean up any remaining asterisks or parentheses
                                    extracted = re.sub(r'[\*\-•]', '', extracted).strip()
                                    extracted = re.sub(r'\s*\([^)]+\)', '', extracted).strip()
                                    departure_port = extracted
                                    logger.info(f"LLM extracted departure port: {departure_port}")
                        
                        if not destinations:
                            dest_match = re.search(r'DESTINATIONS:\s*(.+)', response, re.IGNORECASE)
                            if dest_match:
                                dest_text = dest_match.group(1).strip()
                                if dest_text.lower() != 'none' and dest_text.lower() != 'n/a':
                                    # Clean up any asterisks, parentheses before splitting
                                    dest_text = re.sub(r'[\*\-•]', '', dest_text)
                                    dest_text = re.sub(r'\s*\([^)]+\)', '', dest_text)
                                    # Split by comma
                                    port_list = [p.strip() for p in dest_text.split(',') if p.strip()]
                                    destinations = port_list[:10]
                                    logger.info(f"LLM extracted destination ports: {destinations}")
                        
                        # If we found both, stop searching
                        if departure_port and destinations:
                            break
                            
                    except Exception as e:
                        logger.error(f"Error using LLM for port extraction: {e}")
                        # Continue to next message if LLM fails
                        continue
                    
                    break  # Only check the most recent assistant message
        
        # Return if we have valid cruise route information
        if departure_port and destinations:
            logger.info(f"Extracted cruise route: {departure_port} -> {destinations}")
            return {
                'departure_port': departure_port,
                'destinations': destinations[:10]
            }
        
        logger.info("Could not extract complete cruise route information")
        return None
    
    def ask(
        self,
        query: str,
        session_id: Optional[str] = None,
        stream: bool = False,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> Iterator[AgentEvent]:
        """
        Process query with RAG and tool support.
        
        Retrieves relevant context, generates response with citations,
        and handles tool calls as needed.
        
        Args:
            query: User query
            session_id: Optional session ID
            stream: Whether to stream response
            conversation_history: Optional list of previous messages for context
            
        Yields:
            AgentEvent objects for each step of processing
        """
        logger.info(f"Processing query (session={session_id}, stream={stream})")
        
        # Step 1: Retrieve relevant documents using ONLY the current query
        # (not polluted by conversation history)
        rag_sources = self._retrieve_context(query)
        
        if rag_sources:
            # Emit RAG sources event
            yield AgentEvent(
                AgentEvent.RAG_SOURCES,
                {"sources": rag_sources}
            )
        
        # Step 1.5: Check if we should auto-call cruise_map tool
        cruise_info = self._extract_cruise_ports(rag_sources, query, conversation_history)
        if cruise_info:
            try:
                # Get cruise_map tool from registry
                tool_registry = ToolRegistry()
                cruise_tool = tool_registry.get_tool('cruise_map')
                
                if cruise_tool:
                    logger.info(f"Auto-calling cruise_map tool with: {cruise_info}")
                    
                    # Emit tool call event
                    yield AgentEvent(
                        AgentEvent.TOOL_CALL,
                        {
                            "tool": "cruise_map",
                            "input": cruise_info
                        }
                    )
                    
                    # Execute the tool - convert list to comma-separated string
                    destination_ports_str = ', '.join(cruise_info['destinations'])
                    tool_result = cruise_tool.execute(
                        departure_port=cruise_info['departure_port'],
                        destination_ports=destination_ports_str
                    )
                    
                    # Emit tool result event
                    yield AgentEvent(
                        AgentEvent.TOOL_RESULT,
                        {
                            "tool": "cruise_map",
                            "result": tool_result
                        }
                    )
            except Exception as e:
                logger.error(f"Error calling cruise_map tool: {e}")
        
        # Step 2: Construct prompt with context
        context_text = "\n\n".join([
            f"Source [{i+1}] ({doc['source']}):\n{doc['text']}"
            for i, doc in enumerate(rag_sources)
        ])
        
        # Build conversation context if provided
        conversation_context = ""
        if conversation_history and len(conversation_history) > 0:
            # Include recent conversation for context (last 3 exchanges)
            recent_history = conversation_history[-6:]  # Last 3 Q&A pairs
            conversation_context = "RECENT CONVERSATION:\n" + "\n".join([
                f"{msg['role'].upper()}: {msg['content']}"
                for msg in recent_history
            ]) + "\n\n"
        
        if rag_sources:
            augmented_query = f"""{conversation_context}KNOWLEDGE BASE INFORMATION:

{context_text}

===END OF KNOWLEDGE BASE===

CURRENT USER QUESTION: {query}

CRITICAL INSTRUCTIONS - YOU MUST FOLLOW THESE EXACTLY:
1. The information above from the knowledge base contains FACTS about the user's question
2. You MUST use ONLY the information from the knowledge base sources to answer
3. DO NOT say "I don't have access to real-time information" - YOU HAVE THE INFORMATION ABOVE
4. DO NOT suggest the user check websites or contact anyone - ANSWER FROM THE SOURCES PROVIDED
5. If the sources contain information about what the user asked, provide that information directly
6. Extract specific details: ship names, routes, ports, dates, prices, etc. from the sources
7. If a source mentions a different ship/topic than asked, ignore that source
8. DO NOT make up information - only use what's in the sources above
9. DO NOT mention maps, visualizations, or say "[Insert map here]" unless you actually generated one
10. Pay close attention to specific details like departure cities - if the user asks about Tampa, only mention Tampa cruises, not Miami cruises

YOUR ANSWER (using only the knowledge base information above):"""
        else:
            augmented_query = f"""{conversation_context}CURRENT USER QUESTION: {query}

CRITICAL INSTRUCTIONS:
- Answer the user's question directly and accurately
- If this is a follow-up question, use the recent conversation context above
- DO NOT mention maps, visualizations, or tools unless the user specifically requested them
- DO NOT say "[Insert map here]" or reference any features you're not actually providing
- Be concise and factual

YOUR ANSWER:"""
        
        # Step 3: Generate response
        if stream:
            # Stream token chunks
            ollama = OllamaAdapter()
            response_chunks = ollama.generate(
                prompt=augmented_query,
                system_prompt=self.system_prompt,
                stream=True
            )
            
            full_response = ""
            for chunk in response_chunks:
                if "response" in chunk:
                    token = chunk["response"]
                    full_response += token
                    
                    # Yield token chunk event
                    yield AgentEvent(
                        AgentEvent.TOKEN_CHUNK,
                        {"text": token}
                    )
            
            # Yield final event
            yield AgentEvent(
                AgentEvent.FINAL,
                {
                    "text": full_response,
                    "sources": rag_sources
                }
            )
        else:
            # Non-streaming response
            ollama = OllamaAdapter()
            response = ollama.generate(
                prompt=augmented_query,
                system_prompt=self.system_prompt,
                stream=False
            )
            # generate() returns a string in non-streaming mode
            
            # Yield final event
            yield AgentEvent(
                AgentEvent.FINAL,
                {
                    "text": response,
                    "sources": rag_sources
                }
            )


class LangGraphAgentAdapter(AgentAdapter):
    """
    Agent implementation using LangGraph framework.
    
    Provides graph-based agent orchestration as an alternative
    to LangChain's linear agent architecture.
    """
    
    def __init__(
        self,
        vector_store: Optional[ChromaDBStore] = None,
        tools: Optional[List[Any]] = None
    ):
        """
        Initialize LangGraph agent.
        
        Args:
            vector_store: ChromaDB store for RAG
            tools: List of tools available to the agent
        """
        # Note: This is a simplified implementation
        # Full LangGraph integration would use graph-based orchestration
        self.vector_store = vector_store or ChromaDBStore()
        self.tools = tools or []
        
        logger.info("Initialized LangGraphAgentAdapter (simplified)")
    
    def ask(
        self,
        query: str,
        session_id: Optional[str] = None,
        stream: bool = False
    ) -> Iterator[AgentEvent]:
        """
        Process query using LangGraph orchestration.
        
        Note: This is a simplified implementation that delegates
        to LangChainAgentAdapter. A full implementation would use
        LangGraph's graph-based execution model.
        
        Args:
            query: User query
            session_id: Optional session ID
            stream: Whether to stream response
            
        Yields:
            AgentEvent objects
        """
        # Delegate to LangChain adapter for now
        # In a full implementation, this would use LangGraph's graph execution
        adapter = LangChainAgentAdapter(self.vector_store, self.tools)
        yield from adapter.ask(query, session_id, stream)


def get_agent_adapter(
    adapter_type: str = "langchain",
    vector_store: Optional[ChromaDBStore] = None,
    tools: Optional[List[Any]] = None
) -> AgentAdapter:
    """
    Factory function to create the appropriate agent adapter.
    
    Args:
        adapter_type: Type of adapter ("langchain" or "langgraph")
        vector_store: Optional ChromaDB store
        tools: Optional list of tools
        
    Returns:
        AgentAdapter instance
    """
    if adapter_type.lower() == "langgraph":
        return LangGraphAgentAdapter(vector_store, tools)
    else:
        return LangChainAgentAdapter(vector_store, tools)
