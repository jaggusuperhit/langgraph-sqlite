#!/usr/bin/env python3
"""
Test script to verify conversation title generation functionality
"""

from langgraph_database_backend import (
    generate_conversation_title,
    save_conversation_title,
    get_conversation_title,
    get_all_conversations_with_titles
)
import uuid

def test_title_generation():
    """Test the conversation title generation"""
    print("Testing conversation title generation...")
    
    test_messages = [
        "How do I bake a chocolate cake?",
        "What's the weather like today?",
        "Help me write a Python function to sort a list",
        "Can you explain quantum physics?",
        "I need help with my resume",
        "What are the best restaurants in New York?",
        "How to fix a leaky faucet?",
        "Tell me a joke",
        "What is machine learning?",
        "Help me plan a vacation to Japan"
    ]
    
    print("\nGenerated titles:")
    print("-" * 60)
    
    for message in test_messages:
        title = generate_conversation_title(message)
        print(f"Message: {message[:40]}...")
        print(f"Title:   {title}")
        print()

def test_database_operations():
    """Test saving and retrieving conversation titles"""
    print("Testing database operations...")
    
    # Create test thread IDs
    thread_ids = [str(uuid.uuid4()) for _ in range(3)]
    test_titles = [
        "Chocolate Cake Recipe",
        "Weather Information",
        "Python Programming Help"
    ]
    
    # Save titles
    for thread_id, title in zip(thread_ids, test_titles):
        save_conversation_title(thread_id, title)
        print(f"Saved: {thread_id} -> {title}")
    
    # Retrieve titles
    print("\nRetrieved titles:")
    for thread_id in thread_ids:
        retrieved_title = get_conversation_title(thread_id)
        print(f"Retrieved: {thread_id} -> {retrieved_title}")
    
    # Get all conversations
    print("\nAll conversations:")
    all_conversations = get_all_conversations_with_titles()
    for conv in all_conversations:
        print(f"  {conv['title']} ({conv['thread_id']})")

if __name__ == "__main__":
    print("=" * 60)
    print("CONVERSATION TITLES TEST")
    print("=" * 60)
    
    test_title_generation()
    print("\n" + "=" * 60)
    test_database_operations()
    print("\n" + "=" * 60)
    print("Test completed!")
