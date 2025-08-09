import streamlit as st
from langgraph_database_backend import (
    chatbot,
    retrieve_all_threads,
    get_all_conversations_with_titles,
    generate_conversation_title,
    save_conversation_title,
    get_conversation_title,
)
from langchain_core.messages import HumanMessage
import uuid

# **************************************** utility functions *************************


def generate_thread_id():
    thread_id = uuid.uuid4()
    return thread_id


def reset_chat():
    thread_id = generate_thread_id()
    st.session_state["thread_id"] = thread_id
    add_thread(st.session_state["thread_id"])
    st.session_state["message_history"] = []


def add_thread(thread_id):
    # Check if thread_id already exists in the list of conversations
    existing_thread_ids = [
        conv["thread_id"] for conv in st.session_state["chat_threads"]
    ]
    if thread_id not in existing_thread_ids:
        # Add new conversation with default title (will be updated when first message is sent)
        title = get_conversation_title(thread_id)
        st.session_state["chat_threads"].append(
            {"thread_id": thread_id, "title": title}
        )


def load_conversation(thread_id):
    return chatbot.get_state(config={"configurable": {"thread_id": thread_id}}).values[
        "messages"
    ]


# **************************************** Session Setup ******************************
if "message_history" not in st.session_state:
    st.session_state["message_history"] = []

if "thread_id" not in st.session_state:
    st.session_state["thread_id"] = generate_thread_id()

if "chat_threads" not in st.session_state:
    st.session_state["chat_threads"] = get_all_conversations_with_titles()

add_thread(st.session_state["thread_id"])


# **************************************** Sidebar UI *********************************

st.sidebar.title("LangGraph Chatbot")

if st.sidebar.button("New Chat"):
    reset_chat()

st.sidebar.header("My Conversations")

for conversation in st.session_state["chat_threads"][::-1]:
    thread_id = conversation["thread_id"]
    title = conversation["title"]
    if st.sidebar.button(title, key=f"conv_{thread_id}"):
        st.session_state["thread_id"] = thread_id
        messages = load_conversation(thread_id)

        temp_messages = []

        for msg in messages:
            if isinstance(msg, HumanMessage):
                role = "user"
            else:
                role = "assistant"
            temp_messages.append({"role": role, "content": msg.content})

        st.session_state["message_history"] = temp_messages


# **************************************** Main UI ************************************

# loading the conversation history
for message in st.session_state["message_history"]:
    with st.chat_message(message["role"]):
        st.text(message["content"])

user_input = st.chat_input("Type here")

if user_input:
    # Check if this is the first message in the conversation
    is_first_message = len(st.session_state["message_history"]) == 0

    # If it's the first message, generate and save a conversation title
    if is_first_message:
        title = generate_conversation_title(user_input)
        save_conversation_title(st.session_state["thread_id"], title)

        # Update the conversation title in session state
        for conv in st.session_state["chat_threads"]:
            if conv["thread_id"] == st.session_state["thread_id"]:
                conv["title"] = title
                break

    # first add the message to message_history
    st.session_state["message_history"].append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.text(user_input)

    CONFIG = {"configurable": {"thread_id": st.session_state["thread_id"]}}

    # first add the message to message_history
    with st.chat_message("assistant"):

        ai_message = st.write_stream(
            message_chunk.content
            for message_chunk, metadata in chatbot.stream(
                {"messages": [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode="messages",
            )
        )

    st.session_state["message_history"].append(
        {"role": "assistant", "content": ai_message}
    )
