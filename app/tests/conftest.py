"""
Pytest configuration file.
"""

import pytest
import os

# Set test environment variables
os.environ["LOG_LEVEL"] = "ERROR"
os.environ["OLLAMA_URL"] = "http://localhost:11434"
os.environ["OLLAMA_MODEL"] = "llama2"
