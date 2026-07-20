import os
from tools.base import Tool, ToolResult
from tools.safety import ALLOWED_DIRS


class SearchFileTool(Tool):
    name = "search_file"
    description = "Search for a file by name across allowed directories"

    def run(self, filename: str, **kwargs) -> ToolResult:
        try:
            matches = []
            for base_dir in ALLOWED_DIRS:
                if not os.path.exists(base_dir):
                    continue
                for root, _, files in os.walk(base_dir):
                    for f in files:
                        if filename.lower() in f.lower():
                            matches.append(os.path.join(root, f))

            if not matches:
                return ToolResult(success=False, output="", error=f"No file matching '{filename}' found")

            return ToolResult(success=True, output="\n".join(matches[:10]))

        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))