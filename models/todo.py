"""Todo model for the Webex MCP Server."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

class TodoItem(BaseModel):
    """Model representing a todo item from the action_item table."""
    person_id: str
    original_message: str
    message_id: str
    status: str
    priority: str
    
class TodoListRequest(BaseModel):
    """Request model for getting a user's todo list."""
    person_id: str = Field(..., description="ID of the person to get todos for")

class TodoListResponse(BaseModel):
    """Response model for a list of todo items."""
    todos: list[TodoItem]
    count: int
