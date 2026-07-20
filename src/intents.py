from typing import Literal

# The ONLY place intents and their expected entity keys are defined.
# schemas.py, tool_manager.py, and intent_parser.py all import from here —
# so adding a tool means updating ONE dict, not three separate files.
INTENT_SCHEMA = {
    "search_file": {"filename": "name or partial name of the file to search for"},
    "read_file": {"filepath": "full path to the file to read"},
    "calculate": {"expression": "arithmetic expression, e.g. '12 + 8'"},
    "rename_file": {"source": "current full file path", "destination": "new full file path"},
    "move_file": {"source": "full path of the file to move", "destination_dir": "target directory path"},
    "summarize_pdf": {"filepath": "full path to the PDF file"},
    "chat": {},
}

IntentLiteral = Literal[
    "search_file", "read_file", "calculate",
    "rename_file", "move_file", "summarize_pdf", "chat"
]