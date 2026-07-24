import os
import json
from datetime import datetime
from typing import List, Dict


CHAT_HISTORY_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "chat_history")
CHAT_HISTORY_FILE = os.path.join(CHAT_HISTORY_DIR, "history.json")


def _ensure_dir():
    if not os.path.exists(CHAT_HISTORY_DIR):
        os.makedirs(CHAT_HISTORY_DIR)


def load_chat_history() -> List[Dict]:
    _ensure_dir()
    if os.path.exists(CHAT_HISTORY_FILE):
        try:
            with open(CHAT_HISTORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
                return []
        except (json.JSONDecodeError, IOError):
            return []
    return []


def save_chat_history(messages: List[Dict]):
    _ensure_dir()
    try:
        with open(CHAT_HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(messages, f, ensure_ascii=False, indent=2)
    except IOError:
        pass


def clear_chat_history():
    _ensure_dir()
    try:
        if os.path.exists(CHAT_HISTORY_FILE):
            os.remove(CHAT_HISTORY_FILE)
    except IOError:
        pass