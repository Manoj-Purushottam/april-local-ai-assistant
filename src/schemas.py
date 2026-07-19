from pydantic import BaseModel, Field
from typing import Literal, Optional


class IntentResponse(BaseModel):
    intent: Literal["search_file", "read_file", "summarize_pdf", "calculate","edit_file","chat","send_email"]
    action: str = Field(..., description="Short description of what to do")
    confidence: float = Field(..., ge=0.0, le=1.0)
    entities: Optional[dict] = Field(default_factory=dict)