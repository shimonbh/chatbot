from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class InteractiveOption(BaseModel):
    id: str
    text: str
    value: str

class ChatMessage(BaseModel):
    message: str
    session_id: Optional[str] = None
    selected_option: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class BotResponse(BaseModel):
    text: str
    images: Optional[List[str]] = None
    options: Optional[List[InteractiveOption]] = None
    dropdown_options: Optional[List[InteractiveOption]] = None
    session_id: str
    timestamp: datetime
    message_type: str = "text"  # text, options, dropdown

class ChatSession(BaseModel):
    session_id: str
    messages: List[Dict[str, Any]]
    created_at: datetime
    last_activity: datetime
