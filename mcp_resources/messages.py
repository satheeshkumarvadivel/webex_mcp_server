import os
from typing import Union, Dict, Any

from webexteamssdk import WebexTeamsAPI
from pydantic import ValidationError

from models.response import Response
from models.error import Error
from models.message import MessageRequest


def send_message(message_data: Union[str, Dict[str, Any]]) -> Response:
    """Send a message to a user or room using Webex API.
    
    Args:
        message_data: Either a simple string message or a dictionary with message details
                     including room_id, person_id, or person_email, and message content.
    
    Returns:
        Response object with success status and data or error information.
    """
    try:
        # Initialize Webex API client
        access_token = os.environ.get("WEBEX_ACCESS_TOKEN")
        if not access_token:
            return Response(
                success=False,
                error=Error(code=401, message="Webex access token not found in environment variables"),
                status_code=401
            )
        
        api = WebexTeamsAPI(access_token=access_token)
        
        # Handle simple string message (requires room_id to be set in environment)
        if isinstance(message_data, str):
            room_id = os.environ.get("WEBEX_DEFAULT_ROOM_ID")
            if not room_id:
                return Response(
                    success=False,
                    error=Error(code=400, message="Default room ID not found in environment variables"),
                    status_code=400
                )
            
            message = api.messages.create(roomId=room_id, text=message_data)
            return Response(data={
                "message_id": message.id,
                "created": message.created,
                "text": message_data
            })
        
        # Handle detailed message request
        try:
            message_request = MessageRequest(**message_data)
        except ValidationError as e:
            return Response(
                success=False,
                error=Error(code=400, message=f"Invalid message request: {str(e)}"),
                status_code=400
            )
        
        # Validate that at least one destination is specified
        if not any([message_request.room_id, message_request.to_person_id, message_request.to_person_email]):
            return Response(
                success=False,
                error=Error(code=400, message="Message must specify either room_id, to_person_id, or to_person_email"),
                status_code=400
            )
        
        # Validate that at least one message content is specified
        if not any([message_request.text, message_request.markdown]):
            return Response(
                success=False,
                error=Error(code=400, message="Message must contain either text or markdown content"),
                status_code=400
            )
        
        # Create message parameters
        message_params = {}
        if message_request.room_id:
            message_params["roomId"] = message_request.room_id
        if message_request.to_person_id:
            message_params["toPersonId"] = message_request.to_person_id
        if message_request.to_person_email:
            message_params["toPersonEmail"] = message_request.to_person_email
        if message_request.text:
            message_params["text"] = message_request.text
        if message_request.markdown:
            message_params["markdown"] = message_request.markdown
        if message_request.files:
            message_params["files"] = message_request.files
        
        # Send message via Webex API
        try:
            message = api.messages.create(**message_params)
            return Response(data={
                "message_id": message.id,
                "created": message.created,
                "room_id": message.roomId if hasattr(message, "roomId") else None,
                "person_id": message.personId
            })
        except Exception as e:
            return Response(
                success=False,
                error=Error(code=500, message=f"Failed to send message: {str(e)}"),
                status_code=500
            )
            
    except Exception as e:
        return Response(
            success=False,
            error=Error(code=500, message=f"Unexpected error: {str(e)}"),
            status_code=500
        )


def add_reminder(message_id: str) -> Response:
    """Add a reminder to a message using Webex API.
    
    Args:
        message_id: The ID of the message to add a reminder to
    
    Returns:
        Response object with success status and data or error information.
    """
    try:
        # Initialize Webex API client
        access_token = os.environ.get("WEBEX_ACCESS_TOKEN")
        if not access_token:
            return Response(
                success=False,
                error=Error(code=401, message="Webex access token not found in environment variables"),
                status_code=401
            )
        
        api = WebexTeamsAPI(access_token=access_token)
        
        # Verify the message exists
        try:
            message = api.messages.get(message_id)
        except Exception as e:
            return Response(
                success=False,
                error=Error(code=404, message=f"Message not found: {str(e)}"),
                status_code=404
            )
        
        # Add reminder flag to the message
        # Note: This is a simplified implementation as the actual Webex API might not
        # directly support adding reminders to messages. In a real implementation,
        # you might need to use a different API endpoint or store reminders separately.
        try:
            # For demonstration purposes, we're using the update method which might not exist
            # in the actual Webex API for messages. In a real implementation, you would use
            # the appropriate API endpoint.
            reminder_result = api.messages.create(
                roomId=message.roomId,
                parentId=message_id,
                text=f"⏰ REMINDER: {message.text if hasattr(message, 'text') else 'Check this message'}"
            )
            
            return Response(data={
                "message_id": message_id,
                "reminder_id": reminder_result.id,
                "status": "reminder_added"
            })
        except Exception as e:
            return Response(
                success=False,
                error=Error(code=500, message=f"Failed to add reminder: {str(e)}"),
                status_code=500
            )
            
    except Exception as e:
        return Response(
            success=False,
            error=Error(code=500, message=f"Unexpected error: {str(e)}"),
            status_code=500
        )
