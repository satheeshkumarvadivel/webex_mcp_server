import os
from typing import Dict, Any, Optional
from datetime import datetime

from webexteamssdk import WebexTeamsAPI
from pydantic import ValidationError

from models.response import Response
from models.error import Error
from models.meeting import MeetingRequest


def _get_webex_api() -> Optional[WebexTeamsAPI]:
    """Get Webex API client using the access token from environment variables."""
    access_token = os.environ.get("WEBEX_ACCESS_TOKEN")
    if not access_token:
        return None
    return WebexTeamsAPI(access_token=access_token)


def _format_meeting_response(meeting) -> Dict[str, Any]:
    """Format meeting response data."""
    return {
        "meeting_id": meeting.id,
        "title": meeting.title,
        "start": meeting.start,
        "end": meeting.end if hasattr(meeting, "end") else None,
        "meeting_number": meeting.meetingNumber,
        "web_link": meeting.webLink,
        "sip_address": meeting.sipAddress if hasattr(meeting, "sipAddress") else None,
        "password": meeting.password if hasattr(meeting, "password") else None,
        "timezone": meeting.timezone if hasattr(meeting, "timezone") else "UTC"
    }


def schedule_meeting(meeting_details: Dict[str, Any]) -> Response:
    """Schedule a meeting using Webex API.
    
    Args:
        meeting_details: Dictionary containing meeting details including title, start time, etc.
    
    Returns:
        Response object with success status and data or error information.
    """
    try:
        # Get Webex API client
        api = _get_webex_api()
        if not api:
            return Response(
                success=False,
                error=Error(code=401, message="Webex access token not found in environment variables"),
                status_code=401
            )
        
        # Validate meeting details using Pydantic model
        try:
            meeting_request = MeetingRequest(**meeting_details)
        except ValidationError as e:
            return Response(
                success=False,
                error=Error(code=400, message=f"Invalid meeting request: {str(e)}"),
                status_code=400
            )
        
        # Prepare meeting parameters for Webex API
        meeting_params = {
            "title": meeting_request.title,
            "start": meeting_request.start.isoformat(),
            "timezone": 'Asia/Kolkata'
        }
        
        if meeting_request.end:
            meeting_params["end"] = meeting_request.end.isoformat()
        
        if meeting_request.password:
            meeting_params["password"] = meeting_request.password
            
        if meeting_request.agenda:
            meeting_params["agenda"] = meeting_request.agenda
            
        if meeting_request.invitees:
            meeting_params["invitees"] = [
                {"email": email} for email in meeting_request.invitees
            ]
            
        if meeting_request.host_email:
            meeting_params["hostEmail"] = meeting_request.host_email
        
        # Create meeting via Webex API
        try:
            print(meeting_params)
            meeting = api.meetings.create(**meeting_params)
            return Response(data=_format_meeting_response(meeting))
        except Exception as e:
            return Response(
                success=False,
                error=Error(code=500, message=f"Failed to schedule meeting: {str(e)}"),
                status_code=500
            )
            
    except Exception as e:
        return Response(
            success=False,
            error=Error(code=500, message=f"Unexpected error: {str(e)}"),
            status_code=500
        )


def update_meeting(meeting_id: str, meeting_details: Dict[str, Any]) -> Response:
    """Update a meeting by ID using Webex API.
    
    Args:
        meeting_id: ID of the meeting to update
        meeting_details: Dictionary containing updated meeting details
    
    Returns:
        Response object with success status and data or error information.
    """
    try:
        # Get Webex API client
        api = _get_webex_api()
        if not api:
            return Response(
                success=False,
                error=Error(code=401, message="Webex access token not found in environment variables"),
                status_code=401
            )
        
        # Validate meeting details using Pydantic model
        try:
            meeting_request = MeetingRequest(**meeting_details)
        except ValidationError as e:
            return Response(
                success=False,
                error=Error(code=400, message=f"Invalid meeting request: {str(e)}"),
                status_code=400
            )
        
        # Check if meeting exists
        try:
            existing_meeting = api.meetings.get(meeting_id)
        except Exception as e:
            return Response(
                success=False,
                error=Error(code=404, message=f"Meeting not found: {str(e)}"),
                status_code=404
            )
        
        # Prepare meeting parameters for Webex API
        meeting_params = {
            "meetingId": meeting_id,
            "title": meeting_request.title,
            "start": meeting_request.start.isoformat(),
            "timezone": meeting_request.timezone
        }
        
        if meeting_request.end:
            meeting_params["end"] = meeting_request.end.isoformat()
        
        if meeting_request.password:
            meeting_params["password"] = meeting_request.password
            
        if meeting_request.agenda:
            meeting_params["agenda"] = meeting_request.agenda
            
        if meeting_request.invitees:
            meeting_params["invitees"] = [
                {"email": email} for email in meeting_request.invitees
            ]
        
        # Update meeting via Webex API
        try:
            updated_meeting = api.meetings.update(**meeting_params)
            return Response(data=_format_meeting_response(updated_meeting))
        except Exception as e:
            return Response(
                success=False,
                error=Error(code=500, message=f"Failed to update meeting: {str(e)}"),
                status_code=500
            )
            
    except Exception as e:
        return Response(
            success=False,
            error=Error(code=500, message=f"Unexpected error: {str(e)}"),
            status_code=500
        )


def cancel_meeting(meeting_id: str) -> Response:
    """Cancel a meeting by ID using Webex API.
    
    Args:
        meeting_id: ID of the meeting to cancel
    
    Returns:
        Response object with success status and data or error information.
    """
    try:
        # Get Webex API client
        api = _get_webex_api()
        if not api:
            return Response(
                success=False,
                error=Error(code=401, message="Webex access token not found in environment variables"),
                status_code=401
            )
        
        # Check if meeting exists
        try:
            existing_meeting = api.meetings.get(meeting_id)
        except Exception as e:
            return Response(
                success=False,
                error=Error(code=404, message=f"Meeting not found: {str(e)}"),
                status_code=404
            )
        
        # Delete meeting via Webex API
        try:
            api.meetings.delete(meeting_id)
            return Response(data={
                "message": "Meeting cancelled successfully",
                "meeting_id": meeting_id
            })
        except Exception as e:
            return Response(
                success=False,
                error=Error(code=500, message=f"Failed to cancel meeting: {str(e)}"),
                status_code=500
            )
            
    except Exception as e:
        return Response(
            success=False,
            error=Error(code=500, message=f"Unexpected error: {str(e)}"),
            status_code=500
        )
