# services/bank_service.py - Bank connection management

import json
from pathlib import Path
from typing import Optional, Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BANK_FILE = Path("user_data/bank_connection.json")


def _ensure_file():
    """Ensure the bank connection file and directory exist"""
    BANK_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not BANK_FILE.exists():
        BANK_FILE.write_text("{}", encoding="utf-8")
        logger.info("Created bank_connection.json file")


def connect_bank(user_id: str, bank_name: Optional[str]):
    """
    Connect or disconnect a bank for a user
    
    Args:
        user_id: User identifier (email)
        bank_name: Name of the bank to connect, or None to disconnect
    """
    _ensure_file()
    
    try:
        with open(BANK_FILE, 'r', encoding='utf-8') as f:
            all_data = json.load(f)
    except (json.JSONDecodeError, IOError):
        all_data = {}
    
    if bank_name is None:
        # Disconnect
        all_data[user_id] = {
            "connected": False,
            "bank_name": None,
            "connection_date": None
        }
        logger.info(f"Disconnected bank for user {user_id}")
    else:
        # Connect
        from datetime import datetime
        all_data[user_id] = {
            "connected": True,
            "bank_name": bank_name,
            "connection_date": datetime.now().isoformat()
        }
        logger.info(f"Connected {bank_name} for user {user_id}")
    
    try:
        with open(BANK_FILE, 'w', encoding='utf-8') as f:
            json.dump(all_data, f, indent=2)
    except IOError as e:
        logger.error(f"Error saving bank connection: {e}")
        raise Exception(f"Failed to save bank connection: {e}")


def get_bank_status(user_id: str) -> Dict:
    """
    Get the bank connection status for a user
    
    Args:
        user_id: User identifier (email)
        
    Returns:
        Dictionary with connection status and bank name
    """
    _ensure_file()
    
    try:
        with open(BANK_FILE, 'r', encoding='utf-8') as f:
            all_data = json.load(f)
    except (json.JSONDecodeError, IOError):
        return {
            "connected": False,
            "bank_name": None,
            "connection_date": None
        }
    
    return all_data.get(user_id, {
        "connected": False,
        "bank_name": None,
        "connection_date": None
    })


def is_bank_connected(user_id: str) -> bool:
    """
    Check if user has a bank connected
    
    Args:
        user_id: User identifier
        
    Returns:
        True if bank is connected, False otherwise
    """
    status = get_bank_status(user_id)
    return status.get("connected", False)


def get_connected_bank_name(user_id: str) -> Optional[str]:
    """
    Get the name of the connected bank
    
    Args:
        user_id: User identifier
        
    Returns:
        Bank name if connected, None otherwise
    """
    status = get_bank_status(user_id)
    return status.get("bank_name")


def update_bank_settings(user_id: str, settings: Dict):
    """
    Update bank connection settings (for future use)
    
    Args:
        user_id: User identifier
        settings: Dictionary of settings to update
    """
    _ensure_file()
    
    try:
        with open(BANK_FILE, 'r', encoding='utf-8') as f:
            all_data = json.load(f)
    except (json.JSONDecodeError, IOError):
        all_data = {}
    
    if user_id not in all_data:
        all_data[user_id] = {
            "connected": False,
            "bank_name": None
        }
    
    # Update with new settings
    all_data[user_id].update(settings)
    
    try:
        with open(BANK_FILE, 'w', encoding='utf-8') as f:
            json.dump(all_data, f, indent=2)
        logger.info(f"Updated bank settings for user {user_id}")
    except IOError as e:
        logger.error(f"Error updating bank settings: {e}")
        raise Exception(f"Failed to update bank settings: {e}")


def get_supported_banks() -> list:
    """
    Get list of supported banks
    
    Returns:
        List of supported bank names
    """
    return [
        "CIBC",
        "TD Bank",
        "RBC (Royal Bank)",
        "BMO (Bank of Montreal)",
        "Scotiabank",
        "Tangerine",
        "Simplii Financial",
        "EQ Bank",
        "National Bank",
        "HSBC Canada",
        "Desjardins",
        "Laurentian Bank",
        "Other"
    ]


def validate_bank_credentials(bank_name: str, username: str, password: str) -> bool:
    """
    Validate bank credentials (placeholder for future implementation)
    
    Args:
        bank_name: Name of the bank
        username: Bank username
        password: Bank password
        
    Returns:
        True if credentials are valid (currently always returns True)
    """
    # This is a placeholder for future bank API integration
    # In production, this would verify credentials with the bank's API
    logger.info(f"Validating credentials for {bank_name} (placeholder)")
    return True


def sync_transactions(user_id: str) -> Dict:
    """
    Sync transactions from connected bank (placeholder for future implementation)
    
    Args:
        user_id: User identifier
        
    Returns:
        Dictionary with sync status and results
    """
    # This is a placeholder for future bank API integration
    # In production, this would fetch transactions from the bank's API
    
    bank_status = get_bank_status(user_id)
    
    if not bank_status.get("connected"):
        return {
            "success": False,
            "message": "No bank connected",
            "transactions": []
        }
    
    logger.info(f"Syncing transactions for {user_id} (placeholder)")
    
    return {
        "success": True,
        "message": "Bank sync coming soon! For now, please upload PDF statements.",
        "transactions": []
    }


def disconnect_all_banks(user_id: str):
    """
    Disconnect all banks for a user
    
    Args:
        user_id: User identifier
    """
    connect_bank(user_id, None)
    logger.info(f"Disconnected all banks for user {user_id}")