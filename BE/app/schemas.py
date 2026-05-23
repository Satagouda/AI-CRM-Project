from typing import Dict, Any, List, Optional
from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str


class ChatRequest(BaseModel):
    session_id: str
    message: str
    current_form_data: Optional[Dict[str, Any]] = None

class ChatResponse(BaseModel):
    success: bool
    response: str
    extracted_data: Dict[str, Any] = {}
    form_updates: Dict[str, Any] = {}
    tool_results: Dict[str, Any] = {}
    next_best_action: str = ""
    compliance_status: Dict[str, Any] = {}


class InteractionCreateRequest(BaseModel):
    hcp_id: str
    interaction_date: str
    topics_discussed: str
    products_discussed: List[str] = []
    sentiment: str = "neutral"
    follow_up_actions: List[str] = []


class InteractionCreateResponse(BaseModel):
    success: bool
    interaction_id: str
    message: str


class InteractionUpdateResponse(BaseModel):
    success: bool
    interaction_id: str
    message: str