import streamlit as st
import requests
import json
import sqlite3
import uuid
from datetime import datetime

# --- CONFIGURATION ---
ST_PAGE_TITLE = "🤖 My Local AI Workspace"
OLLAMA_BASE_URL = "http://host.docker.internal:11434"
DB_FILE = "chat_history.db"

# --- DATABASE MANAGEMENT ---
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS sessions
                 (id TEXT PRIMARY KEY, title TEXT, created_at TIMESTAMP)''')
    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT, role TEXT, content TEXT, created_at TIMESTAMP)''')
    conn.commit()
    conn.close()

# CHANGED: Just adds to DB, doesn't generate ID
def add_session_to_db(session_id, title="New Chat"):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    # Use IGNORE so we don't crash if we try to add it twice
    c.execute("INSERT OR IGNORE INTO sessions (id, title, created_at) VALUES (?, ?, ?)", 
              (session_id, title, datetime.now()))
    conn.commit()
    conn.close()

def get_sessions():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT id, title FROM sessions ORDER BY created_at DESC")
    sessions = c.fetchall()
    conn.close()
    return sessions

def get_messages(session_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT role, content FROM messages WHERE session_id = ? ORDER BY id ASC", (session_id,))
    data = c.fetchall()
    conn.close()
    return [{"role": role, "content": content} for role, content in data]

def save_message(session_id, role, content):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO messages (session_id, role, content, created_at) VALUES (?, ?, ?, ?)", 
              (session_id, role, content, datetime.now()))
    conn.commit()
    conn.close()

def update_session_title(session_id, new_title):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE sessions SET title = ? WHERE id = ?", (new_title, session_id))
    conn.commit()
    conn.close()

# Initialize DB
init_db()

# --- APP SETUP ---
st.set_page_config(page_title=ST_PAGE_TITLE, layout="wide")
st.title(ST_PAGE_TITLE)

# --- SESSION STATE INITIALIZATION ---
if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = str(uuid.uuid4())

# --- SIDEBAR: CHAT HISTORY ---
with st.sidebar:
    st.header("Chat History")
    
    # "New Chat" Button
    # FIX: Just generate a new ID in memory. Do not save to DB yet.
    if st.button("➕ New Chat", use_container_width=True):
        st.session_state.current_session_id = str(uuid.uuid4())
        st.rerun()

    st.divider()

    # List Previous Chats
    sessions = get_sessions()
    for s_id, s_title in sessions:
        button_type = "primary" if s_id == st.session_state.current_session_id else "secondary"
        if st.button(s_title, key=s_id, type=button_type, use_container_width=True):
            st.session_state.current_session_id = s_id
            st.rerun()

    # Model Selector
    st.divider()
    try:
        models_resp = requests.get(f"{OLLAMA_BASE_URL}/api/tags")
        available_models = [m["name"] for m in models_resp.json()["models"]] if models_resp.status_code == 200 else ["llama3.2:latest"]
    except:
        available_models = ["llama3.2:latest"]
    selected_model = st.selectbox("Model", available_models)

# --- MAIN CHAT LOGIC ---

# Load messages (If it's a new ID not in DB, this returns empty list)
current_messages = get_messages(st.session_state.current_session_id)

# Display Chat
for message in current_messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Handle User Input
if prompt := st.chat_input("Ask anything..."):
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # --- CRITICAL FIX: LAZY SAVE ---
    # If this session has no messages yet, it means it's not in the DB.
    # We must create the session entry NOW, before saving the message.
    if len(current_messages) == 0:
        # Generate a title from the first few words
        short_title = prompt[:30] + "..." if len(prompt) > 30 else prompt
        add_session_to_db(st.session_state.current_session_id, short_title)
        
        # Force a rerun to update sidebar immediately after this interaction
        should_rerun = True
    else:
        should_rerun = False

    # Now we can safely save the message
    save_message(st.session_state.current_session_id, "user", prompt)

    # Generate Assistant Response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        payload = {"model": selected_model, "prompt": prompt, "stream": True}
        
        try:
            with requests.post(f"{OLLAMA_BASE_URL}/api/generate", json=payload, stream=True) as response:
                if response.status_code == 200:
                    for line in response.iter_lines():
                        if line:
                            body = json.loads(line)
                            if "response" in body:
                                chunk = body["response"]
                                full_response += chunk
                                message_placeholder.markdown(full_response + "▌")
                            if body.get("done", False):
                                message_placeholder.markdown(full_response)
        except Exception as e:
            st.error(f"Error: {e}")

    # Save Assistant Response
    save_message(st.session_state.current_session_id, "assistant", full_response)

    # If this was a new chat, refresh to show the new title in sidebar
    if should_rerun:
        st.rerun()