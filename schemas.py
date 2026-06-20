from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class MessageBase(BaseModel):
    text: str
    sender_type: str

class MessageCreate(MessageBase):
    user_id: str

class MessageResponse(MessageBase):
    id: int
    user_id: str
    created_at: datetime

    class Config:
        from_attributes = True

class UserBase(BaseModel):
    id: str
    username: Optional[str] = None
    reply_enabled: bool = True

class UserResponse(UserBase):
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True