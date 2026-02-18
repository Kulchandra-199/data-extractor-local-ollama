#!/usr/bin/env python3
"""
Test script for True Graph RAG system
This demonstrates the difference between rule-based and true Graph RAG
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_true_graph_rag():
    """Test the true Graph RAG system"""
    print("🧠 Testing True Graph RAG System")
    print("=" * 50)
    
    # Wait for server to be ready
    print("Waiting for server to be ready...")
    time.sleep(3)
    
    # Test health
    print("\n1. Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Health: {response.status_code} - {response.json()}")
    except Exception as e:
        print(f"Health check failed: {e}")
        return
    
    # Test embeddings status
    print("\n2. Checking embeddings status...")
    try:
        response = requests.get(f"{BASE_URL}/embeddings/status")
        print(f"Embeddings: {response.status_code} - {response.json()}")
    except Exception as e:
        print(f"Embeddings status failed: {e}")
    
    # Test chat with semantic understanding
    print("\n3. Testing True Graph RAG chat...")
    
    test_queries = [
        "Find candidates with Python skills",
        "Who has experience with machine learning?",
        "What companies are in the technology sector?",
        "Show me senior level positions",
        "Find developers with React experience"
    ]
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        try:
            response = requests.post(f"{BASE_URL}/chat", json={"message": query})
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Answer: {result['answer']}")
                print(f"   Confidence: {result['confidence']:.3f}")
                print(f"   Sources: {len(result['sources'])} nodes")
            else:
                print(f"❌ Failed: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("\n" + "=" * 50)
    print("🎯 True Graph RAG Features Demonstrated:")
    print("   • Vector embeddings for semantic search")
    print("   • Cosine similarity matching")
    print("   • Intelligent graph traversal")
    print("   • Context-aware responses")
    print("   • Confidence scoring based on similarity")

if __name__ == "__main__":
    test_true_graph_rag()
