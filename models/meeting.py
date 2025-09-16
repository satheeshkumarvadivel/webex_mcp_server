from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field

class MeetingRequest(BaseModel):
    """Pydantic model for meeting requests."""
    title: str = Field(..., description="Title of the meeting")
    start: datetime = Field(..., description="Start time of the meeting in ISO format")
    end: datetime = Field(None, description="End time of the meeting in ISO format")
    password: Optional[str] = Field(None, description="Password for the meeting")
    timezone: Optional[str] = Field("IST", description="Timezone for the meeting")
    agenda: Optional[str] = Field(None, description="Agenda for the meeting")
    invitees: Optional[List[str]] = Field(None, description="List of email addresses of invitees")
    host_email: Optional[str] = Field(None, description="Email of the meeting host")
    
    class Config:
        schema_extra = {
            "example": {
                "title": "Project Status Meeting",
                "start": "2025-09-03T10:00:00Z",
                "end": "2025-09-03T11:00:00Z",
                "timezone": "IST",
                "agenda": "Discuss project status and next steps",
                "invitees": ["person1@example.com", "person2@example.com"]
            }
        }
