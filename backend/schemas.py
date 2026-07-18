from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional

class UrlCreate(BaseModel):
    url: str

class UrlResponse(BaseModel):
    id: int
    url: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class UrlWithStatus(UrlResponse):
    is_up: Optional[bool] = None
    response_time_ms: Optional[int] = None
    last_checked: Optional[datetime] = None

class PingResultResponse(BaseModel):
    id: int
    url_id: int
    status_code: int
    response_time_ms: int
    timestamp: datetime
    is_up: bool

    model_config = ConfigDict(from_attributes=True)
