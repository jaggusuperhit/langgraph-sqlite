from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
from dotenv import load_dotenv
import sqlite3
import re

load_dotenv()

llm = ChatOpenAI()


class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


def chat_node(state: ChatState):
    messages = state["messages"]
    response = llm.invoke(messages)
    return {"messages": [response]}


conn = sqlite3.connect(database="chatbot.db", check_same_thread=False)


# Create conversation titles table
def create_conversation_titles_table():
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS conversation_titles (
            thread_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """
    )
    conn.commit()


create_conversation_titles_table()

# Checkpointer
checkpointer = SqliteSaver(conn=conn)

graph = StateGraph(ChatState)
graph.add_node("chat_node", chat_node)
graph.add_edge(START, "chat_node")
graph.add_edge("chat_node", END)

chatbot = graph.compile(checkpointer=checkpointer)


def generate_conversation_title(first_message: str) -> str:
    """Generate a meaningful title from the first user message"""
    try:
        # Use AI to generate a concise, meaningful title
        prompt = f"""Generate a short, descriptive title (max 50 characters) for a conversation that starts with this user message: "{first_message}"

The title should:
- Be concise and descriptive
- Capture the main topic or intent
- Be suitable for a conversation list
- Not include quotes or special characters
- Be in title case

Examples:
User: "How do I bake a chocolate cake?" → "Chocolate Cake Baking Guide"
User: "What's the weather like today?" → "Weather Inquiry"
User: "Help me write a Python function" → "Python Function Help"

Title:"""

        response = llm.invoke([HumanMessage(content=prompt)])
        ai_title = response.content.strip().strip('"').strip("'")

        # Clean and validate the AI-generated title
        cleaned_title = re.sub(r"[^\w\s\-]", "", ai_title).strip()

        if len(cleaned_title) > 50:
            cleaned_title = cleaned_title[:47] + "..."

        if len(cleaned_title.strip()) >= 3:
            return cleaned_title

    except Exception as e:
        print(f"Error generating AI title: {e}")

    # Fallback to simple title generation
    cleaned = re.sub(r"[^\w\s]", "", first_message).strip()

    # Take first 50 characters and add ellipsis if longer
    if len(cleaned) > 50:
        title = cleaned[:47] + "..."
    else:
        title = cleaned

    # If title is empty or too short, use a default
    if len(title.strip()) < 3:
        title = "New Conversation"

    return title


def save_conversation_title(thread_id, title: str):
    """Save conversation title to database"""
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT OR REPLACE INTO conversation_titles (thread_id, title)
        VALUES (?, ?)
    """,
        (str(thread_id), title),
    )
    conn.commit()


def get_conversation_title(thread_id) -> str:
    """Get conversation title from database"""
    cursor = conn.cursor()
    cursor.execute(
        "SELECT title FROM conversation_titles WHERE thread_id = ?", (str(thread_id),)
    )
    result = cursor.fetchone()
    return result[0] if result else str(thread_id)


def retrieve_all_threads():
    all_threads = set()
    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config["configurable"]["thread_id"])

    return list(all_threads)


def get_all_conversations_with_titles():
    """Get all conversations with their titles"""
    all_threads = retrieve_all_threads()
    conversations = []

    for thread_id in all_threads:
        title = get_conversation_title(thread_id)
        conversations.append({"thread_id": str(thread_id), "title": title})

    return conversations


def delete_conversation(thread_id):
    """Delete a conversation and its title"""
    cursor = conn.cursor()
    cursor.execute(
        "DELETE FROM conversation_titles WHERE thread_id = ?", (str(thread_id),)
    )
    conn.commit()


def update_conversation_title(thread_id, new_title: str):
    """Update an existing conversation title"""
    save_conversation_title(thread_id, new_title)
