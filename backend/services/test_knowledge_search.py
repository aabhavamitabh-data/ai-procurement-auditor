from backend.services.knowledge_base import search_knowledge


query = "What should happen when an invoice price is significantly higher than the agreed purchase order price?"


results = search_knowledge(query, top_k=3)


print("\n===== SEMANTIC SEARCH RESULTS =====\n")

for result in results:

    print(f"Source: {result['source']}")
    print(f"Similarity: {result['score']:.4f}")
    print(f"Text: {result['text']}")
    print("-" * 80)
    