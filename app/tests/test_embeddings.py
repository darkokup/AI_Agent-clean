"""
Unit tests for embedding providers.
"""

import pytest
from app.vectorstore.embeddings import (
    SentenceTransformerProvider,
    get_embedding_provider
)


def test_sentence_transformer_provider():
    """Test sentence-transformers embedding provider."""
    provider = SentenceTransformerProvider()
    
    # Test single embedding
    text = "This is a test sentence."
    embedding = provider.embed_text(text)
    
    assert isinstance(embedding, list)
    assert len(embedding) == provider.get_dimension()
    assert all(isinstance(x, float) for x in embedding)


def test_sentence_transformer_batch():
    """Test batch embedding generation."""
    provider = SentenceTransformerProvider()
    
    texts = [
        "First test sentence.",
        "Second test sentence.",
        "Third test sentence."
    ]
    
    embeddings = provider.embed_texts(texts)
    
    assert len(embeddings) == len(texts)
    assert all(len(emb) == provider.get_dimension() for emb in embeddings)


def test_get_embedding_provider():
    """Test embedding provider factory."""
    provider = get_embedding_provider()
    
    assert provider is not None
    assert hasattr(provider, 'embed_text')
    assert hasattr(provider, 'embed_texts')
    assert hasattr(provider, 'get_dimension')
