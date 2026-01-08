"""
Helper utilities for text processing and general operations.
"""

import hashlib
from typing import List, Optional


def generate_doc_id(text: str, source: str) -> str:
    """
    Generate a unique document ID from text and source.
    
    Uses MD5 hash of combined text and source to create
    a deterministic, unique identifier for documents.
    
    Args:
        text: The document text content
        source: The source identifier (filename, URL, etc.)
        
    Returns:
        Hexadecimal hash string as document ID
    """
    content = f"{source}:{text}"
    return hashlib.md5(content.encode()).hexdigest()


def chunk_text(
    text: str,
    chunk_size: int = 500,
    chunk_overlap: int = 100
) -> List[str]:
    """
    Split text into overlapping chunks for embedding.
    
    Chunks are created based on character count with configurable
    overlap to maintain context across chunk boundaries.
    
    Args:
        text: The text to chunk
        chunk_size: Target size of each chunk in characters
        chunk_overlap: Number of overlapping characters between chunks
        
    Returns:
        List of text chunks
    """
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        
        # Move start position forward, accounting for overlap
        next_start = end - chunk_overlap
        
        # Prevent infinite loop if overlap >= chunk_size
        if next_start <= start:
            start = end
        else:
            start = next_start
    
    return chunks


def truncate_text(text: str, max_length: int = 200) -> str:
    """
    Truncate text to maximum length with ellipsis.
    
    Args:
        text: Text to truncate
        max_length: Maximum length before truncation
        
    Returns:
        Truncated text with "..." appended if truncated
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."
