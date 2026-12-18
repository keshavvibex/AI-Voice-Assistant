import json
from typing import Any, Callable

from voicellm.tools.web_search import search_web

TOOL_REGISTRY: dict[str, Callable[..., str]] = {
    "search_web": search_web,
}


def run_tool(name: str, arguments: str | dict[str, Any]) -> str:
    """Execute a registered tool by name with JSON string or dict arguments."""
    func = TOOL_REGISTRY.get(name)
    if func is None:
        return f"Unknown tool: {name}"

    if isinstance(arguments, str):
        try:
            args = json.loads(arguments) if arguments.strip() else {}
        except json.JSONDecodeError as e:
            return f"Invalid JSON arguments for {name}: {e}"
    else:
        args = arguments

    try:
        return func(**args)
    except Exception as e:
        return f"Error running {name}: {e}"
