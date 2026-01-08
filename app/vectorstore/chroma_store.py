"""
ChromaDB integration for vector storage and retrieval.

Manages document ingestion, embedding storage, and similarity search
using ChromaDB as the vector database backend.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
import chromadb
from chromadb.config import Settings as ChromaSettings
from app.config import get_settings
from app.vectorstore.embeddings import get_embedding_provider, EmbeddingProvider
from app.utils.logging import setup_logging
from app.utils.helpers import generate_doc_id, truncate_text

logger = setup_logging(__name__)


class ChromaDBStore:
    """
    ChromaDB vector store for document embeddings and retrieval.
    
    Handles document ingestion with chunking, embedding generation,
    storage in ChromaDB, and similarity-based retrieval for RAG.
    """
    
    def __init__(
        self,
        embedding_provider: Optional[EmbeddingProvider] = None,
        collection_name: Optional[str] = None
    ):
        """
        Initialize ChromaDB connection and embedding provider.
        
        Args:
            embedding_provider: Optional custom embedding provider
            collection_name: Optional collection name override
        """
        settings = get_settings()
        
        # Set up embedding provider
        self.embedding_provider = embedding_provider or get_embedding_provider()
        
        logger.info(f"Initializing ChromaDB at: {settings.chroma_dir}")
        # Use PersistentClient for data persistence across runs
        self.client = chromadb.PersistentClient(path=settings.chroma_dir)
        
        # Get or create collection
        self.collection_name = collection_name or settings.chroma_collection
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"description": "AI Agent document embeddings"}
        )
        
        logger.info(f"ChromaDB collection '{self.collection_name}' ready")
    
    def add_documents(
        self,
        texts: List[str],
        metadatas: List[Dict[str, Any]],
        ids: Optional[List[str]] = None
    ) -> None:
        """
        Add documents to the vector store with embeddings.
        
        Generates embeddings for all texts and stores them in ChromaDB
        along with metadata for retrieval and citation.
        
        Args:
            texts: List of document text chunks to add
            metadatas: List of metadata dicts for each chunk
            ids: Optional list of document IDs (generated if not provided)
        """
        if not texts:
            logger.warning("No texts provided to add_documents")
            return
        
        # Generate IDs if not provided
        if ids is None:
            ids = [
                generate_doc_id(text, meta.get("source", "unknown"))
                for text, meta in zip(texts, metadatas)
            ]
        
        logger.info(f"Adding {len(texts)} documents to ChromaDB")
        
        # Generate embeddings in batch for efficiency
        embeddings = self.embedding_provider.embed_texts(texts)
        
        # Add to ChromaDB collection
        self.collection.add(
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
            ids=ids
        )
        
        logger.info(f"Successfully added {len(texts)} documents")
    
    def search(
        self,
        query: str,
        top_k: Optional[int] = None,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for similar documents using semantic similarity.
        
        Embeds the query and finds the most similar documents
        from the vector store using cosine similarity.
        
        Args:
            query: Search query text
            top_k: Number of results to return (defaults to config value)
            filter_metadata: Optional metadata filter for search
            
        Returns:
            List of dictionaries containing document data and scores
        """
        settings = get_settings()
        k = top_k or settings.rag_k
        
        logger.info(f"Searching for top {k} documents matching query")
        
        # Generate query embedding
        query_embedding = self.embedding_provider.embed_text(query)
        
        # Search ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=k,
            where=filter_metadata
        )
        
        # Format results for easier consumption
        formatted_results = []
        
        if results and results["documents"] and len(results["documents"]) > 0:
            docs = results["documents"][0]
            metadatas = results["metadatas"][0] if results["metadatas"] else []
            distances = results["distances"][0] if results["distances"] else []
            ids = results["ids"][0] if results["ids"] else []
            
            for i, doc in enumerate(docs):
                formatted_results.append({
                    "id": ids[i] if i < len(ids) else f"doc_{i}",
                    "text": doc,
                    "snippet": truncate_text(doc, 200),
                    "metadata": metadatas[i] if i < len(metadatas) else {},
                    "score": 1 - distances[i] if i < len(distances) else 0.0,  # Convert distance to similarity
                    "source": metadatas[i].get("source", "Unknown") if i < len(metadatas) else "Unknown"
                })
        
        logger.info(f"Found {len(formatted_results)} matching documents")
        return formatted_results
    
    def delete_collection(self) -> None:
        """
        Delete the entire collection (for rebuilding/cleanup).
        
        WARNING: This permanently removes all documents and embeddings.
        """
        logger.warning(f"Deleting collection: {self.collection_name}")
        self.client.delete_collection(self.collection_name)
        logger.info("Collection deleted")
    
    def get_collection_count(self) -> int:
        """
        Get the number of documents in the collection.
        
        Returns:
            Number of documents stored
        """
        return self.collection.count()
    
    def get_collection_info(self) -> Dict[str, Any]:
        """
        Get information about the collection.
        
        Returns:
            Dictionary with collection metadata and stats
        """
        return {
            "name": self.collection_name,
            "count": self.get_collection_count(),
            "metadata": self.collection.metadata
        }
