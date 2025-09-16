from typing import List, Dict, Any
from models.response import Response
from models.error import Error
from db.todos import get_todos_by_person_id, update_todo_status
from models.todo import TodoItem

def get_user_todo_list(person_id: str) -> Response:
    """Get the todo list for a user from the database.
    
    Args:
        person_id: ID of the person to get todos for
        
    Returns:
        Response object with success status and data containing the todo list.
    """
    try:
        # Get todos from the database
        todo_records = get_todos_by_person_id(person_id)
        
        # Convert database records to TodoItem objects
        todos = [TodoItem(
            person_id=record['action_item_to'],
            original_message=record['original_message'],
            message_id=record['message_id'],
            status=record['status'],
            priority=record['priority']
        ) for record in todo_records]

        print(todos)
        
        return Response(data={
            "todos": [todo.model_dump() for todo in todos],
            "count": len(todos)
        })
    except Exception as e:
        return Response(
            success=False,
            error=Error(message=f"Failed to retrieve todo list: {str(e)}"),
            status_code=500
        )


def update_user_todo_list(message_id: str, status: str) -> Response:
    """Update the status of a todo item.
    
    Args:
        message_id: The message ID of the todo item to update
        status: The new status to set (e.g., 'OPEN', 'CLOSED')
        
    Returns:
        Response object with success status and message.
    """
    try:
        # Update the todo status in the database
        success = update_todo_status(message_id, status)
        
        if success:
            return Response(data={
                "message": f"Todo item with message ID {message_id} updated to status {status}",
                "updated": True
            })
        else:
            return Response(
                success=False,
                error=Error(message=f"Failed to update todo item: No item found with message ID {message_id}"),
                status_code=404
            )
    except Exception as e:
        return Response(
            success=False,
            error=Error(message=f"Failed to update todo item: {str(e)}"),
            status_code=500
        )
