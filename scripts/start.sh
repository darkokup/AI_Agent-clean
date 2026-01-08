#!/bin/bash

# Start script for AI Agent application
# This script starts all services using Docker Compose

set -e

echo "🚀 Starting AI Agent Application..."
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Error: Docker is not running. Please start Docker and try again."
    exit 1
fi

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Error: docker-compose is not installed. Please install it and try again."
    exit 1
fi

# Load environment variables if .env exists
if [ -f .env ]; then
    echo "📋 Loading environment variables from .env file..."
    export $(grep -v '^#' .env | xargs)
else
    echo "⚠️  No .env file found. Using default configuration."
    echo "   Copy .env.example to .env to customize settings."
fi

echo ""
echo "🐳 Starting Docker containers..."
docker-compose up -d

echo ""
echo "⏳ Waiting for services to be ready..."
sleep 5

# Check Ollama health
echo "🔍 Checking Ollama service..."
if curl -s http://localhost:11434/api/tags > /dev/null; then
    echo "✅ Ollama is running"
else
    echo "⚠️  Ollama may not be ready yet. It might take a few moments to start."
fi

# Check FastAPI health
echo "🔍 Checking FastAPI service..."
if curl -s http://localhost:8000/ > /dev/null; then
    echo "✅ FastAPI is running"
else
    echo "⚠️  FastAPI may not be ready yet. It might take a few moments to start."
fi

# Check Flask health
echo "🔍 Checking Flask frontend..."
if curl -s http://localhost:5000/health > /dev/null; then
    echo "✅ Flask frontend is running"
else
    echo "⚠️  Flask may not be ready yet. It might take a few moments to start."
fi

echo ""
echo "✨ AI Agent Application is starting!"
echo ""
echo "📝 Access the application:"
echo "   Frontend:  http://localhost:5000"
echo "   API:       http://localhost:8000"
echo "   API Docs:  http://localhost:8000/docs"
echo ""
echo "📊 View logs:"
echo "   docker-compose logs -f"
echo ""
echo "🛑 Stop the application:"
echo "   docker-compose down"
echo ""
