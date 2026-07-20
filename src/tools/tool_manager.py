from tools.search_file import SearchFileTool
from tools.read_file import ReadFileTool
from tools.calculator import CalculatorTool
from tools.file_ops import RenameFileTool, MoveFileTool
from tools.base import ToolResult
from tools.confirmation import ConfirmFn, cli_confirm
from schemas import IntentResponse

TOOL_REGISTRY = {
    "search_file": SearchFileTool(),
    "read_file": ReadFileTool(),
    "calculate": CalculatorTool(),
    "rename_file": RenameFileTool(),
    "move_file": MoveFileTool(),
    # "summarize_pdf" intentionally not registered yet — built in the next step
}


def dispatch(
    intent_response: IntentResponse,
    execute: bool = False,
    confirm_fn: ConfirmFn = cli_confirm,
) -> ToolResult:
    tool = TOOL_REGISTRY.get(intent_response.intent)

    if tool is None:
        return ToolResult(success=True, output="", error=None)

    entities = intent_response.entities or {}

    if intent_response.intent in ("rename_file", "move_file"):
        return tool.run(execute=execute, confirm_fn=confirm_fn, **entities)

    return tool.run(**entities)