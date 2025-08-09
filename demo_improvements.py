#!/usr/bin/env python3
"""
Demo script showing the conversation title improvements
"""

import streamlit as st
from langgraph_database_backend import (
    chatbot,
    generate_conversation_title,
    save_conversation_title,
    get_all_conversations_with_titles
)
from langchain_core.messages import HumanMessage
import uuid

def demo_title_generation():
    """Demo the improved title generation"""
    print("🚀 CONVERSATION TITLE IMPROVEMENTS DEMO")
    print("=" * 50)
    
    sample_conversations = [
        "How do I make a perfect pizza at home?",
        "What are the best practices for Python programming?",
        "Can you help me understand machine learning algorithms?",
        "I need advice on starting a small business",
        "What's the difference between React and Vue.js?",
        "How can I improve my public speaking skills?",
        "What are some healthy meal prep ideas?",
        "Help me debug this JavaScript code",
        "What should I know about investing in stocks?",
        "How do I train for a marathon?"
    ]
    
    print("\n📝 BEFORE (Old System):")
    print("Conversations were displayed as:")
    for i, msg in enumerate(sample_conversations[:3]):
        thread_id = str(uuid.uuid4())
        print(f"  • {thread_id}")
    
    print("\n✨ AFTER (New System):")
    print("Conversations now have meaningful titles:")
    for msg in sample_conversations:
        title = generate_conversation_title(msg)
        print(f"  • {title}")
        print(f"    (from: \"{msg[:40]}...\")")
        print()

def demo_features():
    """Demo the new features"""
    print("\n🎯 NEW FEATURES:")
    print("-" * 30)
    
    features = [
        "🤖 AI-Generated Titles: Uses ChatGPT to create meaningful conversation names",
        "💾 Persistent Storage: Titles are saved in SQLite database",
        "🔄 Auto-Generation: Titles created automatically from first user message",
        "✏️ Rename Capability: Users can rename conversations manually",
        "🗂️ Better Organization: Easy to find and manage past conversations",
        "🎨 Enhanced UI: Clean, modern interface with conversation management",
        "⚡ Fallback System: Simple title generation if AI fails",
        "🔍 Smart Truncation: Long titles are intelligently shortened"
    ]
    
    for feature in features:
        print(f"  {feature}")
    
    print("\n📊 COMPARISON:")
    print("-" * 30)
    print("OLD: 'a1b2c3d4-e5f6-7890-abcd-ef1234567890'")
    print("NEW: 'Pizza Making Tips and Techniques'")
    print()
    print("OLD: 'f9e8d7c6-b5a4-3210-9876-543210fedcba'")
    print("NEW: 'Python Best Practices Guide'")

if __name__ == "__main__":
    demo_title_generation()
    demo_features()
    
    print("\n" + "=" * 50)
    print("🎉 Ready to use! Run the enhanced Streamlit app:")
    print("   streamlit run streamlit_frontend_enhanced.py")
    print("=" * 50)
