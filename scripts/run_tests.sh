#!/bin/bash

# Test runner script
# Runs all tests with coverage reporting

set -e

echo "🧪 Running AI Agent Tests..."
echo ""

# Check if pytest is installed
if ! python -c "import pytest" 2>/dev/null; then
    echo "❌ pytest not installed. Installing dependencies..."
    pip install -r requirements.txt
fi

# Run tests with coverage
echo "📊 Running tests with coverage..."
python -m pytest app/tests/ -v --cov=app --cov-report=html --cov-report=term

echo ""
echo "✅ Tests complete!"
echo ""
echo "📈 Coverage report generated in htmlcov/index.html"
echo ""
