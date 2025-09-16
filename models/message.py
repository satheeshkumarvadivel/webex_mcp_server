from typing import Optional, List
from pydantic import BaseModel, Field

class MessageRequest(BaseModel):
    """Pydantic model for message requests."""
    room_id: Optional[str] = Field(None, description="The ID of the room where the message will be posted")
    to_person_id: Optional[str] = Field(None, description="The ID of the person the message will be sent to")
    to_person_email: Optional[str] = Field(None, description="The email of the person the message will be sent to")
    text: Optional[str] = Field(None, description="The message text, may contain markdown")
    markdown: Optional[str] = Field(None, description="The message in markdown format")
    files: Optional[List[str]] = Field(None, description="List of file URLs to be included in the message")
    
    class Config:
        schema_extra = {
            "example": {
                "room_id": "Y2lzY29zcGFyazovL3VzL1JPT00vYmJjZWIxYWQtNDNmMS0zYjU4LTkxNDctZjE0YmIwYzRkMTU0",
                "text": "Hello World",
            }
        }
