from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional
from core.models import TicketStatus

class ScanRequest(BaseModel):
    token: str
    device_info: Optional[str] = None

class ScanResponse(BaseModel):
    status: str
    message: str
    user: Optional[str] = None
    ticket_id: Optional[int] = None
    used_at: Optional[datetime] = None

class ConcertSchema(BaseModel):
    id: int
    title: str
    description: Optional[str]
    date: datetime
    model_config = ConfigDict(from_attributes=True)
