import streamlit as st
import os
import json
import hashlib
from datetime import datetime

DATA_DIR = "freelancer_chats"
os.makedirs(DATA_DIR, exist_ok=True)

def get_convo_id(platform, freelancer_name):
    key = f"{platform}_{freelancer_name}".lower()
    return hashlib.md5(key.encode()).hexdigest()

def load_conversation(convo_id):
    path = os.path.join(DATA_DIR, f"{convo_id}.json")
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def save_conversation(convo_id, messages):
    path = os.path.join(DATA_DIR, f"{convo_id}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(messages, f, ensure_ascii=False, indent=2)

def parse_pasted_text(text):
    lines = text.strip().split("\n")
    parsed = []
    for line in lines:
        if ":" in line:
            sender, message = line.split(":", 1)
            parsed.append({
                "timestamp": datetime.now().isoformat(),
                "sender": sender.strip(),
                "message": message.strip()
            })
    return parsed

def merge_conversations(old, new):
    seen = set((msg["sender"], msg["message"]) for msg in old)
    merged = old.copy()
    for msg in new:
        if (msg["sender"], msg["message"]) not in seen:
            merged.append(msg)
    return merged

st.title("Freelancer Chat Parser")

platform = st.selectbox("Select Platform", ["Freelancer.com", "Upwork", "Other"])
freelancer_name = st.text_input("Freelancer Name (Unique)")
pasted_text = st.text_area("Paste Conversation (e.g. John: Hello...)")

if st.button("Update Conversation"):
    if not freelancer_name.strip() or not pasted_text.strip():
        st.warning("Please enter freelancer name and paste conversation.")
    else:
        convo_id = get_convo_id(platform, freelancer_name)
        old_convo = load_conversation(convo_id)
        new_msgs = parse_pasted_text(pasted_text)
        updated_convo = merge_conversations(old_convo, new_msgs)
        save_conversation(convo_id, updated_convo)
        st.success(f"Conversation with {freelancer_name} updated and saved.")
        st.json(updated_convo)

if st.button("Load Existing Conversation"):
    if not freelancer_name.strip():
        st.warning("Please enter freelancer name.")
    else:
        convo_id = get_convo_id(platform, freelancer_name)
        existing = load_conversation(convo_id)
        if existing:
            st.json(existing)
        else:
            st.info("No previous conversation found.")
