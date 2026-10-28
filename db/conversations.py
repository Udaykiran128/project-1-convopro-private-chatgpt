import uuid
from datetime import datetime, timezone
from typing import Optional, Dict, Any

from pymongo import DESCENDING
from db.mongo import get_collection

conversations = get_collection("conversations")
conversations.create_index([("last_interacted", DESCENDING)])


# ----- Helpers -----

def now_utc():
    return datetime.now(timezone.utc)


def create_new_conversation_id() -> str:
    return str(uuid.uuid4())


# ----- Core Services -----

def create_new_conversation(
    title: Optional[str] = None,
    role: Optional[str] = None,
    content: Optional[str] = None,
) -> str:
    conv_id = create_new_conversation_id()
    ts = now_utc()

    # Explicitly define messages as a list
    messages: list[dict[str, Any]] = []

    doc: Dict[str, Any] = {
        "_id": conv_id,
        "title": title or "Untitled Conversation",
        "messages": messages,
        "last_interacted": ts,
    }

    if role and content:
        messages.append({
            "role": role,
            "content": content,
            "ts": ts,
        })

    conversations.insert_one(doc)
    return conv_id

def add_message(conv_id: str, role: str, content: str) -> bool:
    ts = now_utc()

    result = conversations.update_one(
        {"_id": conv_id},
        {
            "$push": {
                "messages": {
                    "role": role,
                    "content": content,
                    "ts": ts,
                }
            },
            "$set": {"last_interacted": ts},
        },
    )

    return result.matched_count > 0


def get_conversation(conv_id: str):
    return conversations.find_one({"_id": conv_id})


def get_all_conversations():
    return list(
        conversations.find().sort("last_interacted", DESCENDING)
    )