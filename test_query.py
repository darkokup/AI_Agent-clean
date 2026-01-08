"""Test if the backend can retrieve MV Ocean Pearl III"""
import requests
import json

# Test the backend API
url = "http://127.0.0.1:8000/api/query"
query = "I would like to take a cruise vacation from Miami, FL. I heard about the ship called MV Ocean Pearl III. I would like to go with that one. What do you know about it?"

payload = {
    "query": query,
    "stream": False
}

print(f"Testing query: {query}\n")
print("Sending request to backend...")

try:
    response = requests.post(url, json=payload, timeout=60)
    print(f"Status Code: {response.status_code}\n")
    
    if response.status_code == 200:
        data = response.json()
        print("Response:")
        print(f"Text: {data.get('text', 'N/A')}")
        print(f"\nSources found: {len(data.get('sources', []))}")
        for i, source in enumerate(data.get('sources', []), 1):
            print(f"\nSource {i}:")
            print(f"  File: {source.get('source', 'Unknown')}")
            print(f"  Score: {source.get('score', 0):.3f}")
            print(f"  Text preview: {source.get('text', '')[:150]}...")
    else:
        print(f"Error: {response.text}")
except requests.exceptions.ConnectionError:
    print("ERROR: Cannot connect to backend. Is it running on port 8001?")
except Exception as e:
    print(f"ERROR: {e}")
