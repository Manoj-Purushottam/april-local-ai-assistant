import os
from tools.base import Tool, ToolResult
from tools.safety import is_path_allowed

MAX_CHARS = 5000  # cap so huge files don't blow up context / voice readback


class ReadFileTool(Tool):
    name = "read_file"
    description = "Read the contents of a text file"

    def run(self, filepath: str, **kwargs) -> ToolResult:
        try:
            if not is_path_allowed(filepath):
                return ToolResult(success=False, output="", error="Path is outside allowed directories")

            if not os.path.exists(filepath):
                return ToolResult(success=False, output="", error=f"File not found: {filepath}")

            with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                content = f.read(MAX_CHARS)

            return ToolResult(success=True, output=content)

        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))