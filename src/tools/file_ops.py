import os
import shutil
from tools.base import Tool, ToolResult
from tools.safety import is_path_allowed
from tools.confirmation import ConfirmFn, cli_confirm


class RenameFileTool(Tool):
    name = "rename_file"
    description = "Rename a file (dry-run by default, requires confirmation to execute)"

    def run(
        self,
        source: str,
        destination: str,
        execute: bool = False,
        confirm_fn: ConfirmFn = cli_confirm,
        **kwargs,
    ) -> ToolResult:
        try:
            if not is_path_allowed(source) or not is_path_allowed(destination):
                return ToolResult(success=False, output="", error="Path outside allowed directories")

            if not os.path.exists(source):
                return ToolResult(success=False, output="", error=f"Source file not found: {source}")

            preview = f"Rename {os.path.basename(source)} -> {os.path.basename(destination)}"

            if not execute:
                return ToolResult(success=True, output=f"[DRY RUN] {preview} (no changes made)")

            if not confirm_fn(f"About to {preview.lower()}. Proceed?"):
                return ToolResult(success=False, output="", error="Cancelled by user")

            os.rename(source, destination)
            return ToolResult(success=True, output=f"Done: {preview}")

        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))


class MoveFileTool(Tool):
    name = "move_file"
    description = "Move a file to a different directory (dry-run by default, requires confirmation to execute)"

    def run(
        self,
        source: str,
        destination_dir: str,
        execute: bool = False,
        confirm_fn: ConfirmFn = cli_confirm,
        **kwargs,
    ) -> ToolResult:
        try:
            if not is_path_allowed(source) or not is_path_allowed(destination_dir):
                return ToolResult(success=False, output="", error="Path outside allowed directories")

            if not os.path.exists(source):
                return ToolResult(success=False, output="", error=f"Source file not found: {source}")

            preview = f"Move {os.path.basename(source)} to {destination_dir}"

            if not execute:
                return ToolResult(success=True, output=f"[DRY RUN] {preview} (no changes made)")

            if not confirm_fn(f"About to {preview.lower()}. Proceed?"):
                return ToolResult(success=False, output="", error="Cancelled by user")

            shutil.move(source, destination_dir)
            return ToolResult(success=True, output=f"Done: {preview}")

        except Exception as e:
            return ToolResult(success=False, output="", error=str(e))