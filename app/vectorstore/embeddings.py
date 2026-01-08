"""
Embedding provider abstraction for generating vector embeddings.

Supports multiple embedding backends including sentence-transformers
(local) and Ollama embeddings, with a common interface for extensibility.
"""

from abc import ABC, abstractmethod
from typing import List, Optional
import numpy as np
from sentence_transformers import SentenceTransformer
from app.config import get_settings
from app.utils.logging import setup_logging

logger = setup_logging(__name__)


class EmbeddingProvider(ABC):
    """
    Abstract base class for embedding providers.
    
    Defines the interface that all embedding implementations must follow,
    allowing the system to swap embedding backends without code changes.
    """
    
    @abstractmethod
    def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding vector for a single text.
        
        Args:
            text: Input text to embed
            
        Returns:
            List of floats representing the embedding vector
        """
        pass
    
    @abstractmethod
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embedding vectors for multiple texts (batch operation).
        
        Args:
            texts: List of input texts to embed
            
        Returns:
            List of embedding vectors
        """
        pass
    
    @abstractmethod
    def get_dimension(self) -> int:
        """
        Get the dimensionality of embeddings produced.
        
        Returns:
            Integer dimension of embedding vectors
        """
        pass


class SentenceTransformerProvider(EmbeddingProvider):
    """
    Embedding provider using sentence-transformers library.
    
    Runs embeddings locally without external API dependencies,
    using the all-MiniLM-L6-v2 model by default (384 dimensions).
    """
    
    def __init__(self, model_name: Optional[str] = None):
        """
        Initialize sentence-transformers embedding model.
        
        Args:
            model_name: Optional model name override, defaults to config value
        """
        settings = get_settings()
        self.model_name = model_name or settings.embedding_provider
        
        logger.info(f"Loading sentence-transformers model: {self.model_name}")
        
        # Load the model (caches locally on first use)
        self.model = SentenceTransformer(self.model_name)
        
        logger.info(f"Model loaded successfully, dimension: {self.get_dimension()}")
    
    def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for a single text.
        
        Args:
            text: Input text to embed
            
        Returns:
            Embedding vector as list of floats
        """
        # Model returns numpy array, convert to list
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding.tolist()
    
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts in batch.
        
        Batch processing is more efficient than individual calls
        for multiple texts.
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embedding vectors
        """
        if not texts:
            return []
        
        # Batch encoding is more efficient
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings.tolist()
    
    def get_dimension(self) -> int:
        """
        Get embedding dimension from the model.
        
        Returns:
            Integer dimension (e.g., 384 for all-MiniLM-L6-v2)
        """
        return self.model.get_sentence_embedding_dimension()


class OllamaEmbeddingProvider(EmbeddingProvider):
    """
    Embedding provider using Ollama API.
    
    Falls back to Ollama's embedding endpoint if local
    sentence-transformers are not desired. Requires Ollama
    to be running and configured with an embedding-capable model.
    """
    
    def __init__(self, model_name: str = "llama2"):
        """
        Initialize Ollama embedding provider.
        
        Args:
            model_name: Ollama model name to use for embeddings
        """
        settings = get_settings()
        self.model_name = model_name
        self.ollama_url = settings.ollama_url
        
        # Note: Dimension depends on the specific Ollama model
        # Default assumption for llama2-based embeddings
        self._dimension = 4096
        
        logger.info(f"Initialized Ollama embedding provider with model: {self.model_name}")
    
    def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding using Ollama API.
        
        Args:
            text: Input text to embed
            
        Returns:
            Embedding vector
        """
        import httpx
        
        # Call Ollama embeddings endpoint
        url = f"{self.ollama_url}/api/embeddings"
        payload = {
            "model": self.model_name,
            "prompt": text
        }
        
        response = httpx.post(url, json=payload, timeout=30.0)
        response.raise_for_status()
        
        result = response.json()
        return result.get("embedding", [])
    
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts.
        
        Note: Ollama API doesn't support batch operations,
        so this calls the API sequentially for each text.
        
        Args:
            texts: List of texts to embed
            
        Returns:
            List of embedding vectors
        """
        return [self.embed_text(text) for text in texts]
    
    def get_dimension(self) -> int:
        """
        Get embedding dimension.
        
        Returns:
            Assumed dimension based on model
        """
        return self._dimension


def get_embedding_provider(provider_name: Optional[str] = None) -> EmbeddingProvider:
    """
    Factory function to create the appropriate embedding provider.
    
    Determines which embedding backend to use based on configuration
    and returns an instance of the appropriate provider.
    
    Args:
        provider_name: Optional override for provider selection
        
    Returns:
        EmbeddingProvider instance
    """
    settings = get_settings()
    provider = provider_name or settings.embedding_provider
    
    # Check if it's a sentence-transformers model
    if provider.startswith("sentence-transformers/") or "/" in provider:
        return SentenceTransformerProvider(provider)
    elif provider.lower() == "ollama":
        return OllamaEmbeddingProvider(settings.ollama_model)
    else:
        # Default to sentence-transformers
        logger.warning(f"Unknown provider '{provider}', defaulting to sentence-transformers")
        return SentenceTransformerProvider()
