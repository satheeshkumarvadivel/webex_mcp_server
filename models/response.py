from typing import Optional
from pydantic import BaseModel
from models.error import Error

class Response(BaseModel):
    success: bool = True
    data: Optional[dict] = None
    error: Optional[Error] = None
    status_code: int = 200