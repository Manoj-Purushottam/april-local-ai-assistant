from abc import ABC, abstractmethod
from pydantic import BaseModel


class ToolResult(BaseModel):
    success: bool
    output: str
    error: str | None = None


class Tool(ABC):
    name: str
    description: str

    @abstractmethod
    def run(self, **kwargs) -> ToolResult:
        """Execute the tool and return a ToolResult. Never raises — catches
        its own errors and reports them in ToolResult.error instead."""
        ...