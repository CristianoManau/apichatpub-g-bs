from pydantic import BaseModel
from typing import List, Dict, Any

class Message(BaseModel):
    message: str
    contact_id: str

class ConversationMessage(BaseModel):
    role: str
    content: str
    timestamp: float

class ChatResponse(BaseModel):
    response: str

class GrokAPIRequest(BaseModel):
    model: str
    messages: List[Dict[str, Any]]
    max_tokens: int