# auth/auth_utils.py - Authentication utilities

import json
import hashlib
from pathlib import Path

AUTH_DIR = Path("user_data")
AUTH_FILE = AUTH_DIR / "accounts.json"


def _ensure_auth_file():
    """Ensure the auth directory and file exist"""
    AUTH_DIR.mkdir(parents=True, exist_ok=True)
    if not AUTH_FILE.exists():
        AUTH_FILE.write_text("{}", encoding="utf-8")


def hash_password(password: str) -> str:
    """Hash password using SHA-256 (consider upgrading to bcrypt in production)"""
    return hashlib.sha256(password.encode()).hexdigest()


def load_accounts() -> dict:
    """Load all accounts from storage"""
    _ensure_auth_file()
    try:
        with open(AUTH_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}


def save_accounts(data: dict):
    """Save accounts to storage"""
    _ensure_auth_file()
    try:
        with open(AUTH_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
    except IOError as e:
        raise Exception(f"Failed to save accounts: {e}")


def create_account(email: str, password: str) -> bool:
    """Create a new account. Returns True if successful, False if account exists"""
    accounts = load_accounts()
    
    # Check if account already exists
    if email in accounts:
        return False
    
    # Create new account
    accounts[email] = {
        "password": hash_password(password),
        "created_at": str(Path.ctime(AUTH_FILE)) if AUTH_FILE.exists() else "unknown"
    }
    
    save_accounts(accounts)
    return True


def validate_login(email: str, password: str) -> bool:
    """Validate login credentials"""
    accounts = load_accounts()
    
    if email not in accounts:
        return False
    
    hashed = hash_password(password)
    return accounts[email]["password"] == hashed


def delete_account(email: str) -> bool:
    """Delete an account. Returns True if successful"""
    accounts = load_accounts()
    
    if email not in accounts:
        return False
    
    del accounts[email]
    save_accounts(accounts)
    return True