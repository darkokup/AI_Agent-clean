"""
Pydantic models for API request/response validation.

Defines data structures for API endpoints with validation
and documentation support.
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class QueryRequest(BaseModel):
    """
    Request model for query endpoint.
    """
    query: str = Field(
        ...,
        description="User query or question",
        min_length=1
    )
    session_id: Optional[str] = Field(
        None,
        description="Optional session identifier for context"
    )
    stream: bool = Field(
        False,
        description="Whether to stream the response"
    )
    top_k: Optional[int] = Field(
        None,
        description="Number of documents to retrieve (overrides default)",
        ge=1,
        le=20
    )
    conversation_history: Optional[List[Dict[str, str]]] = Field(
        None,
        description="Optional conversation history for context (list of {role, content} dicts)"
    )


class SourceInfo(BaseModel):
    """
    Information about a RAG source document.
    """
    id: str
    source: str
    snippet: str
    score: float
    metadata: Dict[str, Any] = {}


class QueryResponse(BaseModel):
    """
    Response model for non-streaming queries.
    """
    text: str = Field(
        ...,
        description="Generated response text"
    )
    sources: List[SourceInfo] = Field(
        default_factory=list,
        description="RAG source documents cited"
    )
    session_id: str = Field(
        ...,
        description="Session identifier"
    )
    tool_calls: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="Tools called during processing"
    )


class ToolRequest(BaseModel):
    """
    Request model for tool execution.
    """
    parameters: Dict[str, Any] = Field(
        default_factory=dict,
        description="Tool-specific parameters"
    )


class OllamaStatus(BaseModel):
    """
    Ollama service status information.
    """
    healthy: bool
    url: str
    model: str


class ChromaStatus(BaseModel):
    """
    ChromaDB status information.
    """
    healthy: bool
    document_count: int


class ToolsStatus(BaseModel):
    """
    Tools registry status information.
    """
    count: int
    available: List[str]


class StatusResponse(BaseModel):
    """
    Response model for status endpoint.
    """
    status: str = Field(
        ...,
        description="Overall system status (healthy, degraded, unhealthy)"
    )
    ollama: OllamaStatus
    chroma: ChromaStatus
    tools: ToolsStatus
