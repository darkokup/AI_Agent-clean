"""Test query about MV Ocean Pearl III to verify RAG is working"""

import requests
import json

def test_ocean_pearl_query():
    """Test that the agent retrieves and uses knowledge base info about MV Ocean Pearl III"""
    
    url = "http://localhost:8000/api/query"
    payload = {
        "query": "What is the route for MV Ocean Pearl III?",
        "stream": False
    }
    
    print("Sending query to backend...")
    response = requests.post(url, json=payload)
    
    if response.status_code == 200:
        data = response.json()
        print("\n=== RESPONSE ===")
        print(data.get("answer", "No answer"))
        
        print("\n=== SOURCES ===")
        sources = data.get("sources", [])
        print(f"Found {len(sources)} sources")
        for i, source in enumerate(sources, 1):
            print(f"\nSource {i}:")
            print(f"  File: {source.get('source', 'Unknown')}")
            print(f"  Score: {source.get('score', 0):.3f}")
            print(f"  Text snippet: {source.get('text', '')[:200]}...")
    else:
        print(f"Error: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    test_ocean_pearl_query()
