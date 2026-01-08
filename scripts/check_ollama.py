"""Quick diagnostic to check Ollama configuration"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import get_settings

settings = get_settings()
print(f"OLLAMA_URL from config: {settings.ollama_url}")
print(f"OLLAMA_MODEL from config: {settings.ollama_model}")

# Try to connect
import httpx
try:
    response = httpx.get(f"{settings.ollama_url}/api/tags", timeout=5)
    print(f"\n✓ Successfully connected to Ollama at {settings.ollama_url}")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"Available models: {[m['name'] for m in data.get('models', [])]}")
except Exception as e:
    print(f"\n✗ Failed to connect to Ollama: {e}")
