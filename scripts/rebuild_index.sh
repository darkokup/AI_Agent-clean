#!/bin/bash

# Rebuild ChromaDB index script
# Deletes existing ChromaDB data and recreates the collection

set -e

echo "🔄 Rebuilding ChromaDB index..."
echo ""
echo "⚠️  WARNING: This will delete all existing documents in ChromaDB!"
read -p "Are you sure you want to continue? (y/N): " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Aborted."
    exit 0
fi

# Load environment variables
if [ -f .env ]; then
    export $(grep -v '^#' .env | xargs)
fi

CHROMA_DIR=${CHROMA_DIR:-./data/chroma}

echo "🗑️  Deleting ChromaDB data directory: $CHROMA_DIR"
rm -rf "$CHROMA_DIR"

echo "✅ ChromaDB index cleared"
echo ""
echo "📥 To rebuild with documents, run:"
echo "   python scripts/ingest_docs.py <path_to_documents>"
echo ""
