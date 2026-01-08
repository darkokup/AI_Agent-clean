"""
Unit tests for ChromaDB vector store.
"""

import pytest
import tempfile
import shutil
from pathlib import Path
from app.vectorstore.chroma_store import ChromaDBStore
from app.vectorstore.embeddings import SentenceTransformerProvider


@pytest.fixture
def temp_chroma_dir():
    """Create temporary directory for ChromaDB."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    shutil.rmtree(temp_dir)


@pytest.fixture
def vector_store(temp_chroma_dir, monkeypatch):
    """Create ChromaDB store with temporary storage."""
    # Override config to use temp directory
    monkeypatch.setenv("CHROMA_DIR", temp_chroma_dir)
    
    embedding_provider = SentenceTransformerProvider()
    store = ChromaDBStore(embedding_provider=embedding_provider)
    
    return store


def test_add_documents(vector_store):
    """Test adding documents to vector store."""
    texts = [
        "Python is a programming language.",
        "Machine learning is a subset of AI.",
        "ChromaDB is a vector database."
    ]
    
    metadatas = [
        {"source": "doc1.txt"},
        {"source": "doc2.txt"},
        {"source": "doc3.txt"}
    ]
    
    # Add documents
    vector_store.add_documents(texts, metadatas)
    
    # Verify count
    count = vector_store.get_collection_count()
    assert count == 3


def test_search(vector_store):
    """Test semantic search."""
    # Add test documents
    texts = [
        "Python is a high-level programming language.",
        "JavaScript is used for web development.",
        "ChromaDB stores vector embeddings."
    ]
    
    metadatas = [
        {"source": "python.txt"},
        {"source": "javascript.txt"},
        {"source": "chroma.txt"}
    ]
    
    vector_store.add_documents(texts, metadatas)
    
    # Search for programming languages
    results = vector_store.search("programming language", top_k=2)
    
    assert len(results) <= 2
    assert all("source" in r for r in results)
    assert all("score" in r for r in results)
    
    # First result should be most relevant
    if results:
        assert results[0]["score"] > 0


def test_collection_info(vector_store):
    """Test getting collection information."""
    info = vector_store.get_collection_info()
    
    assert "name" in info
    assert "count" in info
    assert "metadata" in info
