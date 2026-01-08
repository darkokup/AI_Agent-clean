"""
Configuration module for AI Agent application.

Loads environment variables and provides centralized configuration
for all application components including Ollama, ChromaDB, FastAPI,
Flask, RAG settings, and security tokens.
"""

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    
    All configuration values have sensible defaults and can be
    overridden via environment variables or .env file.
    """
    
    # Ollama Configuration
    ollama_url: str = Field(
        default="http://localhost:11434",
        description="URL for Ollama API endpoint"
    )
    ollama_model: str = Field(
        default="llama2",
        description="Ollama model name to use for inference"
    )
    ollama_timeout: int = Field(
        default=120,
        description="Timeout in seconds for Ollama API calls"
    )
    
    # ChromaDB Configuration
    chroma_dir: str = Field(
        default="./data/chroma",
        description="Directory path for ChromaDB persistence"
    )
    chroma_collection: str = Field(
        default="ai_agent_docs",
        description="ChromaDB collection name"
    )
    
    # Embedding Configuration
    embedding_provider: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2",
        description="Embedding model provider/name"
    )
    
    # FastAPI Configuration
    fastapi_host: str = Field(
        default="0.0.0.0",
        description="Host address for FastAPI server"
    )
    fastapi_port: int = Field(
        default=8000,
        description="Port for FastAPI server"
    )
    
    # Flask Configuration
    flask_host: str = Field(
        default="0.0.0.0",
        description="Host address for Flask server"
    )
    flask_port: int = Field(
        default=5000,
        description="Port for Flask server"
    )
    flask_debug: bool = Field(
        default=False,
        description="Enable Flask debug mode"
    )
    
    # Streaming Configuration
    streaming_chunk_size: int = Field(
        default=64,
        description="Size of text chunks for streaming responses"
    )
    
    # RAG Configuration
    rag_k: int = Field(
        default=4,
        description="Number of documents to retrieve for RAG"
    )
    chunk_size: int = Field(
        default=500,
        description="Token size for document chunking"
    )
    chunk_overlap: int = Field(
        default=100,
        description="Overlap size between document chunks"
    )
    
    # Security Configuration
    demo_tool_token: str = Field(
        default="my_demo_token_change_in_production",
        description="Token for authenticating tool endpoint calls"
    )
    
    # Logging Configuration
    log_level: str = Field(
        default="INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)"
    )
    
    class Config:
        """Pydantic configuration for loading from .env file."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Global settings instance (will be refreshed on each get_settings call for development)
_settings = None


def get_settings() -> Settings:
    """
    Get the global settings instance.
    
    Returns:
        Settings: The application settings object
    """
    global _settings
    if _settings is None:
        import os
        print(f"[CONFIG DEBUG] Creating new Settings instance")
        print(f"[CONFIG DEBUG] OLLAMA_URL env var: {os.environ.get('OLLAMA_URL', 'NOT SET')}")
        _settings = Settings()
        print(f"[CONFIG DEBUG] Settings.ollama_url = {_settings.ollama_url}")
    return _settings
