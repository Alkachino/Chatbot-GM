#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Test script to verify that the new PDF is indexed and can be retrieved.
"""
import os
import sys
import io
import django

# Set UTF-8 encoding for stdout
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from myapp.utils.rag_service import RAGService

def test_new_pdf():
    print("="*80)
    print("TESTING NEW PDF RETRIEVAL")
    print("="*80)
    
    # Initialize RAG service
    print("\n1. Initializing RAG service...")
    rag = RAGService()
    rag.initialize_vector_store()
    print("   [OK] RAG service initialized")
    
    # Test queries for the new PDF
    test_queries = [
        "dragons",
        "que hay en el documento de dragons",
        "test doc dragons",
        "dragon"
    ]
    
    for query in test_queries:
        print(f"\n{'='*80}")
        print(f"QUERY: '{query}'")
        print(f"{'='*80}\n")
        
        # Get relevant context with scores
        context, docs_with_scores = rag.get_relevant_context_with_scores(query, k=8)
        
        print(f"Retrieved {len(docs_with_scores)} chunks:\n")
        
        # Check which documents are being retrieved
        dragons_found = False
        gm_bp_found = False
        
        for i, (doc, score) in enumerate(docs_with_scores):
            source = doc.metadata.get('source', 'Unknown')
            page = doc.metadata.get('page', 'Unknown')
            
            if 'dragons' in source.lower():
                dragons_found = True
                print(f"[DRAGONS] Chunk {i+1}:")
            elif 'gm-bp' in source.lower():
                gm_bp_found = True
                print(f"[GM-BP] Chunk {i+1}:")
            else:
                print(f"Chunk {i+1}:")
            
            print(f"  Score: {score:.4f}")
            print(f"  Source: {os.path.basename(source)}")
            print(f"  Page: {page}")
            print(f"  Preview: {doc.page_content[:150]}...")
            print()
        
        print(f"Summary for query '{query}':")
        print(f"  Dragons PDF found: {dragons_found}")
        print(f"  GM-BP PDF found: {gm_bp_found}")
    
    # Now let's see ALL chunks in the index
    print("\n" + "="*80)
    print("ANALYZING ALL CHUNKS IN INDEX")
    print("="*80 + "\n")
    
    # Get a very generic query to see all documents
    context, docs = rag.get_relevant_context_with_scores("document", k=20)
    
    dragons_chunks = []
    gm_chunks = []
    
    for doc, score in docs:
        source = doc.metadata.get('source', 'Unknown')
        if 'dragons' in source.lower():
            dragons_chunks.append((doc, score))
        elif 'gm-bp' in source.lower():
            gm_chunks.append((doc, score))
    
    print(f"Total chunks retrieved: {len(docs)}")
    print(f"Dragons PDF chunks: {len(dragons_chunks)}")
    print(f"GM-BP PDF chunks: {len(gm_chunks)}")
    
    if dragons_chunks:
        print(f"\nDragons PDF content preview:")
        for i, (doc, score) in enumerate(dragons_chunks[:2]):
            print(f"\n  Chunk {i+1} (score: {score:.4f}):")
            print(f"  {doc.page_content[:300]}...")
    else:
        print("\n[WARNING] No Dragons PDF chunks found in index!")
    
    print("\n" + "="*80)

if __name__ == "__main__":
    test_new_pdf()
