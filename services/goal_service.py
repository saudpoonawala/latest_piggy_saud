# services/goal_service.py - Savings goals management

import json
from pathlib import Path
from typing import List, Dict, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

GOALS_FILE = Path("user_data/goals.json")


def _ensure_file():
    """Ensure the goals file and directory exist"""
    GOALS_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not GOALS_FILE.exists():
        GOALS_FILE.write_text("{}", encoding="utf-8")
        logger.info("Created goals.json file")


def load_goals(user_id: str) -> List[Dict]:
    """
    Load all goals for a specific user
    
    Args:
        user_id: User identifier (email)
        
    Returns:
        List of goal dictionaries
    """
    _ensure_file()
    try:
        with open(GOALS_FILE, 'r', encoding='utf-8') as f:
            all_data = json.load(f)
        goals = all_data.get(user_id, [])
        logger.info(f"Loaded {len(goals)} goals for user {user_id}")
        return goals
    except (json.JSONDecodeError, IOError) as e:
        logger.error(f"Error loading goals: {e}")
        return []


def save_goals(user_id: str, goals: List[Dict]):
    """
    Save goals for a specific user
    
    Args:
        user_id: User identifier (email)
        goals: List of goal dictionaries to save
    """
    _ensure_file()
    try:
        # Load all users' goals
        with open(GOALS_FILE, 'r', encoding='utf-8') as f:
            all_data = json.load(f)
    except (json.JSONDecodeError, IOError):
        all_data = {}
    
    # Update this user's goals
    all_data[user_id] = goals
    
    # Save back to file
    try:
        with open(GOALS_FILE, 'w', encoding='utf-8') as f:
            json.dump(all_data, f, indent=2)
        logger.info(f"Saved {len(goals)} goals for user {user_id}")
    except IOError as e:
        logger.error(f"Error saving goals: {e}")
        raise Exception(f"Failed to save goals: {e}")


def update_goal_progress(user_id: str, goal_name: str, amount: float):
    """
    Update the progress of a specific goal
    
    Args:
        user_id: User identifier
        goal_name: Name of the goal to update
        amount: Amount to add to current progress
    """
    goals = load_goals(user_id)
    
    updated = False
    for goal in goals:
        if goal["name"] == goal_name:
            goal["current"] = max(0.0, goal.get("current", 0.0) + amount)
            updated = True
            logger.info(f"Updated goal '{goal_name}' by ${amount:.2f}")
            break
    
    if updated:
        save_goals(user_id, goals)
    else:
        logger.warning(f"Goal '{goal_name}' not found for user {user_id}")


def set_goal_progress(user_id: str, goal_name: str, amount: float):
    """
    Set the progress of a specific goal to an exact amount
    
    Args:
        user_id: User identifier
        goal_name: Name of the goal to update
        amount: New amount for current progress
    """
    goals = load_goals(user_id)
    
    updated = False
    for goal in goals:
        if goal["name"] == goal_name:
            goal["current"] = max(0.0, amount)
            updated = True
            logger.info(f"Set goal '{goal_name}' to ${amount:.2f}")
            break
    
    if updated:
        save_goals(user_id, goals)
    else:
        logger.warning(f"Goal '{goal_name}' not found for user {user_id}")


def delete_goal(user_id: str, goal_name: str) -> bool:
    """
    Delete a specific goal
    
    Args:
        user_id: User identifier
        goal_name: Name of the goal to delete
        
    Returns:
        True if goal was deleted, False if not found
    """
    goals = load_goals(user_id)
    initial_length = len(goals)
    
    goals = [g for g in goals if g["name"] != goal_name]
    
    if len(goals) < initial_length:
        save_goals(user_id, goals)
        logger.info(f"Deleted goal '{goal_name}' for user {user_id}")
        return True
    else:
        logger.warning(f"Goal '{goal_name}' not found for user {user_id}")
        return False


def get_goal_by_name(user_id: str, goal_name: str) -> Optional[Dict]:
    """
    Get a specific goal by name
    
    Args:
        user_id: User identifier
        goal_name: Name of the goal
        
    Returns:
        Goal dictionary or None if not found
    """
    goals = load_goals(user_id)
    
    for goal in goals:
        if goal["name"] == goal_name:
            return goal
    
    return None


def piggy_progress(current: float, target: float) -> float:
    """
    Calculate progress as a percentage (0.0 to 1.0)
    
    Args:
        current: Current amount saved
        target: Target amount
        
    Returns:
        Progress as a float between 0.0 and 1.0
    """
    if target <= 0:
        return 0.0
    
    progress = current / target
    return min(progress, 1.0)  # Cap at 100%


def get_goal_statistics(user_id: str) -> Dict:
    """
    Get statistics about all goals for a user
    
    Args:
        user_id: User identifier
        
    Returns:
        Dictionary with statistics
    """
    goals = load_goals(user_id)
    
    if not goals:
        return {
            "total_goals": 0,
            "completed_goals": 0,
            "in_progress_goals": 0,
            "total_target": 0.0,
            "total_current": 0.0,
            "overall_progress": 0.0,
            "average_progress": 0.0
        }
    
    total_target = sum(g.get("target", 0) for g in goals)
    total_current = sum(g.get("current", 0) for g in goals)
    
    completed = sum(
        1 for g in goals 
        if g.get("current", 0) >= g.get("target", 1)
    )
    
    in_progress = len(goals) - completed
    
    overall_progress = piggy_progress(total_current, total_target)
    
    # Calculate average progress
    progress_values = [
        piggy_progress(g.get("current", 0), g.get("target", 1))
        for g in goals
    ]
    average_progress = sum(progress_values) / len(progress_values)
    
    return {
        "total_goals": len(goals),
        "completed_goals": completed,
        "in_progress_goals": in_progress,
        "total_target": total_target,
        "total_current": total_current,
        "overall_progress": overall_progress,
        "average_progress": average_progress
    }


def suggest_monthly_contribution(user_id: str, goal_name: str, months: int = 12) -> float:
    """
    Suggest a monthly contribution to reach a goal within a timeframe
    
    Args:
        user_id: User identifier
        goal_name: Name of the goal
        months: Number of months to reach the goal
        
    Returns:
        Suggested monthly contribution amount
    """
    goal = get_goal_by_name(user_id, goal_name)
    
    if not goal:
        return 0.0
    
    current = goal.get("current", 0)
    target = goal.get("target", 0)
    
    remaining = target - current
    
    if remaining <= 0 or months <= 0:
        return 0.0
    
    monthly_contribution = remaining / months
    return round(monthly_contribution, 2)


def check_goal_milestones(user_id: str) -> List[Dict]:
    """
    Check which goals have reached important milestones
    
    Args:
        user_id: User identifier
        
    Returns:
        List of milestone notifications
    """
    goals = load_goals(user_id)
    milestones = []
    
    for goal in goals:
        progress = piggy_progress(
            goal.get("current", 0),
            goal.get("target", 1)
        )
        
        # Check for milestone achievements
        if progress >= 1.0:
            milestones.append({
                "goal": goal["name"],
                "milestone": "completed",
                "message": f"🎉 Congratulations! You've reached your goal: {goal['name']}!"
            })
        elif progress >= 0.75:
            milestones.append({
                "goal": goal["name"],
                "milestone": "75%",
                "message": f"🔥 You're 75% of the way to: {goal['name']}!"
            })
        elif progress >= 0.50:
            milestones.append({
                "goal": goal["name"],
                "milestone": "50%",
                "message": f"💪 Halfway there on: {goal['name']}!"
            })
        elif progress >= 0.25:
            milestones.append({
                "goal": goal["name"],
                "milestone": "25%",
                "message": f"🌱 Great start on: {goal['name']}!"
            })
    
    return milestones