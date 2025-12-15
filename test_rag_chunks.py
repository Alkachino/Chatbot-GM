import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from myapp.utils.rag_service import RAGService

# Initialize RAG service
print("Initializing RAG service...")
rag = RAGService()
rag.initialize_vector_store()

# Test query for best practice 1
query = "cuales son las consecuencias de no cumplir con la best practice 1"
print(f"\n{'='*80}")
print(f"QUERY: {query}")
print(f"{'='*80}\n")

# Get relevant context with scores
context, docs_with_scores = rag.get_relevant_context_with_scores(query, k=10)

print(f"Found {len(docs_with_scores)} relevant chunks:\n")

for i, (doc, score) in enumerate(docs_with_scores):
    print(f"\n{'='*80}")
    print(f"CHUNK {i+1} - Similarity Score: {score:.4f}")
    print(f"Source: {doc.metadata.get('source', 'Unknown')}")
    print(f"Page: {doc.metadata.get('page', 'Unknown')}")
    print(f"{'='*80}")
    print(doc.page_content[:500])
    print("...")

# Also test for "best practice" in general
print("\n\n" + "="*80)
print("TESTING: Searching for 'best practice' mentions")
print("="*80 + "\n")

query2 = "best practice"
context2, docs2 = rag.get_relevant_context_with_scores(query2, k=15)

# Count which best practices are mentioned
bp_mentions = {}
for doc, score in docs2:
    content = doc.page_content.lower()
    for i in range(1, 8):
        if f"best practice {i}" in content or f"bp{i}" in content or f"bp {i}" in content:
            if i not in bp_mentions:
                bp_mentions[i] = []
            bp_mentions[i].append((doc, score))

print(f"Best Practices found in top 15 chunks:")
for bp_num in sorted(bp_mentions.keys()):
    print(f"  - Best Practice {bp_num}: {len(bp_mentions[bp_num])} mentions")

if bp_mentions:
    print(f"\nMissing Best Practices: {[i for i in range(1, 8) if i not in bp_mentions]}")
