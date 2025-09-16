"""Database operations for todo items."""
from typing import List, Dict, Any
from db.connection import get_db_cursor
from models.todo import TodoItem

def get_todos_by_person_id(person_id: str) -> List[Dict[str, Any]]:
    """Get todo items for a specific user by ID.
    
    Args:
        person_id: ID of the person to get todos for
        
    Returns:
        List of todo items as dictionaries with status OPEN, sorted by priority
    """
    query = """
    SELECT action_item_to, original_message, message_id, status, priority
    FROM action_item
    WHERE action_item_to = %s AND status = 'OPEN'
    ORDER BY priority ASC
    """
    
    with get_db_cursor() as cursor:
        cursor.execute(query, (person_id,))
        return cursor.fetchall()


def update_todo_status(message_id: str, status: str) -> bool:
    """Update the status of a todo item by its message_id.
    
    Args:
        message_id: The message ID of the todo item to update
        status: The new status to set (e.g., 'OPEN', 'CLOSED')
        
    Returns:
        True if the update was successful, False otherwise
    """
    query = """
    UPDATE action_item
    SET status = %s
    WHERE message_id = %s
    """
    
    try:
        with get_db_cursor() as cursor:
            cursor.execute(query, (status, message_id))
            return cursor.rowcount > 0
    except Exception as e:
        print(f"Error updating todo status: {e}")
        return False
