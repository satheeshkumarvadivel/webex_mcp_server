from typing import Dict, Any, Union, List
from fastmcp import FastMCP
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()

from mcp_resources.messages import send_message as send_message_impl
from mcp_resources.messages import add_reminder as add_reminder_impl
from mcp_resources.meetings import (
    schedule_meeting as schedule_meeting_impl,
    update_meeting as update_meeting_impl,
    cancel_meeting as cancel_meeting_impl
)
from mcp_resources.todos import get_user_todo_list as get_user_todo_list_impl
from mcp_resources.todos import update_user_todo_list as update_user_todo_list_impl

mcp = FastMCP(name="Webex MCP Server")

@mcp.tool
def send_message(message: Union[str, Dict[str, Any]]):
    """Send a message to a user or room.
    
    Args:
        message: Either a simple string message or a dictionary with message details
                including room_id, person_id, or person_email, and message content.
    """
    return send_message_impl(message)

@mcp.tool
def schedule_meeting(meeting_details: Dict[str, Any]):
    """Schedule a new Webex meeting.
    
    Args:
        meeting_details: Dictionary containing meeting details including title, start time, etc.
                        Required fields: title, start (format=2025-09-15T09:00:00), end (format=2025-09-15T10:00:00)
                        Optional fields: password, timezone, agenda, invitees, host_email
    """
    return schedule_meeting_impl(meeting_details)

@mcp.tool
def update_meeting(meeting_id: str, meeting_details: Dict[str, Any]):
    """Update an existing Webex meeting by ID.
    
    Args:
        meeting_id: ID of the meeting to update
        meeting_details: Dictionary containing updated meeting details
                        Required fields: title, start (format=2025-09-15T09:00:00), end (format=2025-09-15T10:00:00)
                        Optional fields: password, timezone, agenda, invitees
    """
    return update_meeting_impl(meeting_id, meeting_details)

@mcp.tool
def cancel_meeting(meeting_id: str):
    """Cancel a Webex meeting by ID.
    
    Args:
        meeting_id: ID of the meeting to cancel
    """
    return cancel_meeting_impl(meeting_id)

@mcp.tool
def add_reminder(message_id: str):
    """Add a reminder to a message using Webex SDK.
    
    Args:
        message_id: ID of the message to add a reminder to
    """
    return add_reminder_impl(message_id)

@mcp.tool
def get_user_todo_list(person_id: str):
    """Get the todo list of the user.
    
    Args:
        person_id: ID of the person to get todos for
    """
    return get_user_todo_list_impl(person_id)

@mcp.tool
def update_user_todo_list(message_id: str, status: str):
    """Update the status of a todo item.
    
    Args:
        message_id: The message ID of the todo item to update
        status: The new status to set (e.g., 'OPEN', 'CLOSED')
    """
    return update_user_todo_list_impl(message_id, status)

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Webex MCP Server")
    parser.add_argument("--port", type=int, default=8080, help="Port to run the server on")
    args = parser.parse_args()
    
    mcp.run(transport="http", host="127.0.0.1", port=args.port)
