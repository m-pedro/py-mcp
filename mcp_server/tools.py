from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    input_schema: Dict[str, Any]
    handler: Callable[[Dict[str, Any]], str]

    def to_mcp_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "inputSchema": self.input_schema,
        }


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: Dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    def list_tools(self) -> List[Dict[str, Any]]:
        return [t.to_mcp_dict() for t in self._tools.values()]

    def call_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        if name not in self._tools:
            return {
                "content": [{"type": "text", "text": f"Unknown tool: {name}"}],
                "isError": True,
            }
        try:
            output = self._tools[name].handler(arguments)
            return {
                "content": [{"type": "text", "text": output}],
                "isError": False,
            }
        except Exception as exc:
            return {
                "content": [{"type": "text", "text": f"Tool error: {exc}"}],
                "isError": True,
            }


def _get_time(_: Dict[str, Any]) -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _word_count(args: Dict[str, Any]) -> str:
    text = str(args.get("text", ""))
    words = len(text.split())
    return f"{words} words, {len(text)} characters"


def default_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(
        Tool(
            name="get_time",
            description="Return the current UTC timestamp in ISO-8601 format.",
            input_schema={"type": "object", "properties": {}},
            handler=_get_time,
        )
    )
    registry.register(
        Tool(
            name="word_count",
            description="Count the number of words and characters in a string.",
            input_schema={
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "Text to analyze."}
                },
                "required": ["text"],
            },
            handler=_word_count,
        )
    )
    from mcp_server.task_tools import register_task_tools
    register_task_tools(registry)
    return registry
