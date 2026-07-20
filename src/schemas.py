from pydantic import BaseModel, Field
from typing import Optional
from intents import IntentLiteral


class IntentResponse(BaseModel):
    intent: IntentLiteral
    action: str = Field(..., description="Short description of what to do")
    confidence: float = Field(..., ge=0.0, le=1.0)
    entities: Optional[dict] = Field(default_factory=dict)