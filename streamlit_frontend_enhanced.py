import streamlit as st
from langgraph_database_backend import (
    chatbot,
    retrieve_all_threads,
    get_all_conversations_with_titles,
    generate_conversation_title,
    save_conversation_title,
    get_conversation_title,
    update_conversation_title,
    delete_conversation
)
from langchain_core.messages import HumanMessage
import uuid

# **************************************** utility functions *************************

def generate_thread_id():
    thread_id = uuid.uuid4()
    return thread_id

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []

def add_thread(thread_id):
    # Check if thread_id already exists in the list of conversations
    existing_thread_ids = [conv['thread_id'] for conv in st.session_state["chat_threads"]]
    if thread_id not in existing_thread_ids:
        # Add new conversation with default title (will be updated when first message is sent)
        title = get_conversation_title(thread_id)
        st.session_state["chat_threads"].append({
            'thread_id': thread_id,
            'title': title
        })

def load_conversation(thread_id):
    return chatbot.get_state(config={"configurable": {"thread_id": thread_id}}).values[
        "messages"
    ]

def refresh_conversations():
    """Refresh the conversation list from database"""
    st.session_state["chat_threads"] = get_all_conversations_with_titles()

# **************************************** Session Setup ******************************
if "message_history" not in st.session_state:
    st.session_state["message_history"] = []

if "thread_id" not in st.session_state:
    st.session_state["thread_id"] = generate_thread_id()

if "chat_threads" not in st.session_state:
    st.session_state["chat_threads"] = get_all_conversations_with_titles()

if "show_rename_dialog" not in st.session_state:
    st.session_state["show_rename_dialog"] = False

if "rename_thread_id" not in st.session_state:
    st.session_state["rename_thread_id"] = None

add_thread(st.session_state["thread_id"])

# **************************************** Sidebar UI *********************************

st.sidebar.title("🤖 LangGraph Chatbot")

col1, col2 = st.sidebar.columns(2)
with col1:
    if st.button("New Chat", use_container_width=True):
        reset_chat()

with col2:
    if st.button("Refresh", use_container_width=True):
        refresh_conversations()

st.sidebar.header("💬 My Conversations")

# Show rename dialog if needed
if st.session_state["show_rename_dialog"] and st.session_state["rename_thread_id"]:
    with st.sidebar.container():
        st.write("**Rename Conversation**")
        current_title = get_conversation_title(st.session_state["rename_thread_id"])
        new_title = st.text_input("New title:", value=current_title, key="rename_input")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Save", key="save_rename"):
                if new_title.strip():
                    update_conversation_title(st.session_state["rename_thread_id"], new_title.strip())
                    # Update in session state
                    for conv in st.session_state["chat_threads"]:
                        if conv["thread_id"] == st.session_state["rename_thread_id"]:
                            conv["title"] = new_title.strip()
                            break
                st.session_state["show_rename_dialog"] = False
                st.session_state["rename_thread_id"] = None
                st.rerun()
        
        with col2:
            if st.button("Cancel", key="cancel_rename"):
                st.session_state["show_rename_dialog"] = False
                st.session_state["rename_thread_id"] = None
                st.rerun()

# Display conversations
for i, conversation in enumerate(st.session_state["chat_threads"][::-1]):
    thread_id = conversation['thread_id']
    title = conversation['title']
    
    # Create columns for conversation button and options
    col1, col2 = st.sidebar.columns([4, 1])
    
    with col1:
        if st.button(title, key=f"conv_{thread_id}", use_container_width=True):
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
            st.rerun()
    
    with col2:
        if st.button("⋯", key=f"options_{thread_id}", help="Options"):
            # Show options menu
            st.session_state["show_rename_dialog"] = True
            st.session_state["rename_thread_id"] = thread_id
            st.rerun()

# **************************************** Main UI ************************************

st.title("🤖 LangGraph Chatbot")

# Show current conversation title
if st.session_state["thread_id"]:
    current_title = get_conversation_title(st.session_state["thread_id"])
    if current_title != str(st.session_state["thread_id"]):
        st.caption(f"💬 {current_title}")

# loading the conversation history
for message in st.session_state["message_history"]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

user_input = st.chat_input("Type your message here...")

if user_input:
    # Check if this is the first message in the conversation
    is_first_message = len(st.session_state["message_history"]) == 0
    
    # If it's the first message, generate and save a conversation title
    if is_first_message:
        with st.spinner("Generating conversation title..."):
            title = generate_conversation_title(user_input)
            save_conversation_title(st.session_state["thread_id"], title)
            
            # Update the conversation title in session state
            for conv in st.session_state["chat_threads"]:
                if conv["thread_id"] == st.session_state["thread_id"]:
                    conv["title"] = title
                    break

    # Add user message to history
    st.session_state["message_history"].append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    CONFIG = {"configurable": {"thread_id": st.session_state["thread_id"]}}

    # Generate AI response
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

# **************************************** Footer ************************************
st.sidebar.markdown("---")
st.sidebar.caption("💡 Tip: Click the ⋯ button next to any conversation to rename it!")
