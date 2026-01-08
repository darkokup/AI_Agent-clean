"""
Document ingestion script for loading files into ChromaDB.

Supports .txt, .md, and .pdf files with configurable chunking
and metadata extraction.
"""

import os
import sys
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime
import argparse

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import get_settings
from app.vectorstore.chroma_store import ChromaDBStore
from app.utils.helpers import chunk_text, generate_doc_id
from app.utils.logging import setup_logging

logger = setup_logging(__name__)


def load_text_file(file_path: str) -> str:
    """
    Load content from a text file.
    
    Args:
        file_path: Path to the text file
        
    Returns:
        File content as string
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()


def load_pdf_file(file_path: str) -> str:
    """
    Load content from a PDF file.
    
    Args:
        file_path: Path to the PDF file
        
    Returns:
        Extracted text content
    """
    try:
        from pypdf import PdfReader
    except ImportError:
        logger.error("pypdf not installed. Install with: pip install pypdf")
        return ""
    
    reader = PdfReader(file_path)
    text_parts = []
    
    for page in reader.pages:
        text = page.extract_text()
        if text:
            text_parts.append(text)
    
    return "\n\n".join(text_parts)


def ingest_file(
    file_path: str,
    store: ChromaDBStore,
    chunk_size: int,
    chunk_overlap: int
) -> int:
    """
    Ingest a single file into the vector store.
    
    Reads the file, chunks it, and adds all chunks to ChromaDB
    with appropriate metadata.
    
    Args:
        file_path: Path to the file to ingest
        store: ChromaDB store instance
        chunk_size: Size of text chunks
        chunk_overlap: Overlap between chunks
        
    Returns:
        Number of chunks added
    """
    file_ext = Path(file_path).suffix.lower()
    
    logger.info(f"Ingesting file: {file_path}")
    
    # Load content based on file type
    if file_ext in ['.txt', '.md']:
        content = load_text_file(file_path)
    elif file_ext == '.pdf':
        content = load_pdf_file(file_path)
    else:
        logger.warning(f"Unsupported file type: {file_ext}")
        return 0
    
    if not content or not content.strip():
        logger.warning(f"No content extracted from {file_path}")
        return 0
    
    # Chunk the content
    chunks = chunk_text(content, chunk_size, chunk_overlap)
    
    # Prepare metadata for each chunk
    file_name = Path(file_path).name
    metadatas = []
    chunk_ids = []
    
    for i, chunk in enumerate(chunks):
        metadata = {
            "source": file_name,
            "file_path": file_path,
            "chunk_index": i,
            "total_chunks": len(chunks),
            "created_at": datetime.utcnow().isoformat()
        }
        metadatas.append(metadata)
        
        # Generate unique ID for this chunk
        chunk_id = f"{generate_doc_id(chunk, file_name)}_chunk_{i}"
        chunk_ids.append(chunk_id)
    
    # Add all chunks to the store
    store.add_documents(
        texts=chunks,
        metadatas=metadatas,
        ids=chunk_ids
    )
    
    logger.info(f"Added {len(chunks)} chunks from {file_name}")
    return len(chunks)


def ingest_directory(
    directory: str,
    store: ChromaDBStore,
    chunk_size: int,
    chunk_overlap: int,
    recursive: bool = False
) -> int:
    """
    Ingest all supported files from a directory.
    
    Args:
        directory: Path to the directory
        store: ChromaDB store instance
        chunk_size: Size of text chunks
        chunk_overlap: Overlap between chunks
        recursive: Whether to search subdirectories
        
    Returns:
        Total number of chunks added
    """
    supported_extensions = {'.txt', '.md', '.pdf'}
    total_chunks = 0
    
    directory_path = Path(directory)
    
    if recursive:
        file_pattern = "**/*"
    else:
        file_pattern = "*"
    
    # Find all supported files
    for file_path in directory_path.glob(file_pattern):
        if file_path.is_file() and file_path.suffix.lower() in supported_extensions:
            chunks_added = ingest_file(
                str(file_path),
                store,
                chunk_size,
                chunk_overlap
            )
            total_chunks += chunks_added
    
    return total_chunks


def main():
    """
    Main entry point for the ingestion script.
    """
    parser = argparse.ArgumentParser(
        description="Ingest documents into ChromaDB vector store"
    )
    parser.add_argument(
        "path",
        help="Path to file or directory to ingest"
    )
    parser.add_argument(
        "--recursive",
        "-r",
        action="store_true",
        help="Recursively ingest files from subdirectories"
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=None,
        help="Chunk size for text splitting (default from config)"
    )
    parser.add_argument(
        "--chunk-overlap",
        type=int,
        default=None,
        help="Chunk overlap size (default from config)"
    )
    parser.add_argument(
        "--collection",
        type=str,
        default=None,
        help="ChromaDB collection name (default from config)"
    )
    
    args = parser.parse_args()
    
    # Get settings
    settings = get_settings()
    chunk_size = args.chunk_size or settings.chunk_size
    chunk_overlap = args.chunk_overlap or settings.chunk_overlap
    
    # Initialize vector store
    logger.info("Initializing ChromaDB store...")
    store = ChromaDBStore(collection_name=args.collection)
    
    # Get initial count
    initial_count = store.get_collection_count()
    logger.info(f"Current collection size: {initial_count} documents")
    
    # Ingest files
    path = Path(args.path)
    total_chunks = 0
    
    if path.is_file():
        total_chunks = ingest_file(str(path), store, chunk_size, chunk_overlap)
    elif path.is_dir():
        total_chunks = ingest_directory(
            str(path),
            store,
            chunk_size,
            chunk_overlap,
            args.recursive
        )
    else:
        logger.error(f"Path not found: {args.path}")
        sys.exit(1)
    
    # Get final count
    final_count = store.get_collection_count()
    
    logger.info(f"\nIngestion complete!")
    logger.info(f"Total chunks added: {total_chunks}")
    logger.info(f"Collection size: {initial_count} -> {final_count}")


if __name__ == "__main__":
    main()
