#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Diagnostic script to test RAG chunk retrieval for best practice queries.
This will help identify why only some best practices are being retrieved.
"""
import os
import sys
import io

# Set UTF-8 encoding for stdout
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Add project to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')

import django
django.setup()

from myapp.utils.rag_service import RAGService

def test_rag_retrieval():
    print("="*80)
    print("RAG CHUNK RETRIEVAL DIAGNOSTIC")
    print("="*80)
    
    # Initialize RAG service
    print("\n1. Initializing RAG service...")
    rag = RAGService()
    rag.initialize_vector_store()
    print("   [OK] RAG service initialized")
    
    # Test query
    query = "cuales son las consecuencias de no cumplir con la best practice 1"
    print(f"\n2. Testing query: '{query}'")
    print("-"*80)
    
    # Get relevant context with scores (using k=10 to see more chunks)
    context, docs_with_scores = rag.get_relevant_context_with_scores(query, k=10)
    
    print(f"\n3. Retrieved {len(docs_with_scores)} chunks:")
    print("-"*80)
    
    # Analyze which best practices are mentioned
    bp_found = set()
    
    for i, (doc, score) in enumerate(docs_with_scores):
        content_lower = doc.page_content.lower()
        
        # Check for best practice mentions
        for bp_num in range(1, 8):
            patterns = [
                f"best practice {bp_num}",
                f"bp{bp_num}",
                f"bp {bp_num}",
                f"práctica {bp_num}",
                f"buena práctica {bp_num}"
            ]
            if any(pattern in content_lower for pattern in patterns):
                bp_found.add(bp_num)
        
        print(f"\nChunk {i+1}:")
        print(f"  Score: {score:.4f}")
        print(f"  Source: {doc.metadata.get('source', 'Unknown')}")
        print(f"  Page: {doc.metadata.get('page', 'Unknown')}")
        print(f"  Preview: {doc.page_content[:200]}...")
    
    print("\n" + "="*80)
    print("4. SUMMARY:")
    print("-"*80)
    print(f"Best Practices found in top 10 chunks: {sorted(bp_found)}")
    print(f"Missing Best Practices: {[i for i in range(1, 8) if i not in bp_found]}")
    
    # Now test with a more general query
    print("\n" + "="*80)
    print("5. Testing broader query to find all best practices...")
    print("-"*80)
    
    query2 = "best practice"
    context2, docs2 = rag.get_relevant_context_with_scores(query2, k=20)
    
    bp_found_all = {}
    for doc, score in docs2:
        content_lower = doc.page_content.lower()
        for bp_num in range(1, 8):
            patterns = [
                f"best practice {bp_num}",
                f"bp{bp_num}",
                f"bp {bp_num}",
            ]
            if any(pattern in content_lower for pattern in patterns):
                if bp_num not in bp_found_all:
                    bp_found_all[bp_num] = []
                bp_found_all[bp_num].append((score, doc.metadata.get('page', 'Unknown')))
    
    print(f"\nBest Practices found in top 20 chunks:")
    for bp_num in range(1, 8):
        if bp_num in bp_found_all:
            print(f"  [OK] BP{bp_num}: Found {len(bp_found_all[bp_num])} times")
            for score, page in bp_found_all[bp_num][:2]:  # Show first 2 occurrences
                print(f"      - Page {page}, Score: {score:.4f}")
        else:
            print(f"  [X] BP{bp_num}: NOT FOUND")
    
    # Check chunk size settings
    print("\n" + "="*80)
    print("6. RAG Configuration:")
    print("-"*80)
    print(f"  Chunk size: {rag.chunk_size}")
    print(f"  Chunk overlap: {rag.chunk_overlap}")
    print(f"  Data directory: {rag.data_dir}")
    
    print("\n" + "="*80)

if __name__ == "__main__":
    test_rag_retrieval()
