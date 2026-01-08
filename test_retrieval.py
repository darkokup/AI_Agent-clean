"""Quick test script to verify vector store retrieval of MV Ocean Pearl III"""

from app.vectorstore.chroma_store import ChromaDBStore
from app.agent.agent_adapter import LangChainAgentAdapter

# Initialize vector store
print("Initializing vector store...")
store = ChromaDBStore()
print(f"Vector store has {store.get_collection_count()} documents\n")

# Test retrieval
query = "MV Ocean Pearl III Miami departure port"
print(f"Searching for: {query}")
results = store.search(query, top_k=3)

print(f"\nFound {len(results)} results:\n")
for i, result in enumerate(results, 1):
    print(f"Result {i}:")
    print(f"  Source: {result['source']}")
    print(f"  Score: {result['score']:.3f}")
    print(f"  Text: {result['text'][:250]}...")
    print()

# Test agent
print("\n" + "="*80)
print("Testing agent response...")
print("="*80)

agent = LangChainAgentAdapter(vector_store=store, tools=[])
query = "What information do you have about the ship with name MV Ocean Pearl III?"
print(f"\nQuery: {query}\n")

events = list(agent.ask(query, stream=False))
for event in events:
    print(f"Event type: {event.type}")
    if event.type == "rag_sources":
        print(f"  Found {len(event.data.get('sources', []))} sources")
    elif event.type == "final":
        print(f"  Response: {event.data}")
    print()
