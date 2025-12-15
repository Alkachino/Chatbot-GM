#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script to rebuild the FAISS index with all PDFs in the data directory.
Run this whenever you add new PDF files to myapp/data/
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mysite.settings')
django.setup()

from myapp.utils.rag_service import RAGService

def rebuild_index():
    print("="*80)
    print("REBUILDING FAISS INDEX")
    print("="*80)
    
    # Initialize RAG service
    print("\n1. Initializing RAG service...")
    rag = RAGService()
    
    # Force rebuild the vector store
    print("\n2. Rebuilding FAISS index (this may take a moment)...")
    rag.initialize_vector_store(force_rebuild=True)
    
    print("\n" + "="*80)
    print("SUCCESS: FAISS index rebuilt successfully!")
    print("="*80)
    print("\nThe chatbot will now be able to answer questions about all PDFs in:")
    print(f"  {rag.data_dir}")
    print("\nRestart the Django server to use the new index.")
    print("="*80)

if __name__ == "__main__":
    rebuild_index()
