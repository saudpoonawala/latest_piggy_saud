# user_storage.py - User data storage and management

import json
from pathlib import Path
from typing import Dict, List, Any, Optional

DATA_DIR = Path("user_data")
USER_FILE = DATA_DIR / "users.json"


def _ensure_storage():
    """Ensure the storage directory and file exist"""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not USER_FILE.exists():
        USER_FILE.write_text("{}", encoding="utf-8")


def load_user_data(user_id: str) -> Dict[str, Any]:
    """
    Load the user's data from storage
    
    Args:
        user_id: User identifier (typically email)
        
    Returns:
        Dictionary containing user data, or empty dict if user doesn't exist
    """
    _ensure_storage()
    try:
        with open(USER_FILE, 'r', encoding='utf-8') as f:
            all_users = json.load(f)
    except (json.JSONDecodeError, IOError):
        all_users = {}
    
    return all_users.get(user_id, {})


def save_user_data(user_id: str, data: Dict[str, Any]):
    """
    Save user-specific data to storage
    
    Args:
        user_id: User identifier
        data: Dictionary of user data to save
    """
    _ensure_storage()
    try:
        with open(USER_FILE, 'r', encoding='utf-8') as f:
            all_users = json.load(f)
    except (json.JSONDecodeError, IOError):
        all_users = {}
    
    all_users[user_id] = data
    
    try:
        with open(USER_FILE, 'w', encoding='utf-8') as f:
            json.dump(all_users, f, indent=2)
    except IOError as e:
        raise Exception(f"Failed to save user data: {e}")


def update_user_data(user_id: str, key: str, value: Any):
    """
    Update a single field inside the user's data
    
    Args:
        user_id: User identifier
        key: Field name to update
        value: New value for the field
    """
    data = load_user_data(user_id)
    data[key] = value
    save_user_data(user_id, data)


def append_history_record(user_id: str, record: Dict[str, Any]):
    """
    Append a record to the user's history
    
    Args:
        user_id: User identifier
        record: Dictionary containing record data
    """
    data = load_user_data(user_id)
    history = data.get("history", [])
    history.append(record)
    data["history"] = history
    save_user_data(user_id, data)


def get_user_history(user_id: str) -> List[Dict[str, Any]]:
    """
    Get the user's transaction history
    
    Args:
        user_id: User identifier
        
    Returns:
        List of transaction records
    """
    data = load_user_data(user_id)
    return data.get("history", [])


def get_user_transactions(user_id: str) -> List[Dict[str, Any]]:
    """
    Get all transactions for a user
    
    Args:
        user_id: User identifier
        
    Returns:
        List of transaction dictionaries
    """
    data = load_user_data(user_id)
    return data.get("transactions", [])


def clear_user_transactions(user_id: str):
    """
    Clear all transactions for a user
    
    Args:
        user_id: User identifier
    """
    data = load_user_data(user_id)
    data["transactions"] = []
    save_user_data(user_id, data)


def delete_user_data(user_id: str) -> bool:
    """
    Delete all data for a specific user
    
    Args:
        user_id: User identifier
        
    Returns:
        True if successful, False otherwise
    """
    _ensure_storage()
    try:
        with open(USER_FILE, 'r', encoding='utf-8') as f:
            all_users = json.load(f)
    except (json.JSONDecodeError, IOError):
        return False
    
    if user_id in all_users:
        del all_users[user_id]
        
        try:
            with open(USER_FILE, 'w', encoding='utf-8') as f:
                json.dump(all_users, f, indent=2)
            return True
        except IOError:
            return False
    
    return False