from typing import Any, Dict

from mcp_server.tools import ToolRegistry

PROTOCOL_VERSION = "2024-11-05"


class MCPHandler:
    """Handles MCP JSON-RPC 2.0 requests and dispatches tool calls."""

    def __init__(
        self,
        registry: ToolRegistry,
        server_name: str = "py-mcp",
        server_version: str = "0.1.0",
    ) -> None:
        self.registry = registry
        self.server_name = server_name
        self.server_version = server_version

    def handle_message(self, msg: Dict[str, Any]) -> Dict[str, Any] | None:
        method = msg.get("method")
        req_id = msg.get("id")
        params = msg.get("params") or {}

        # Notifications have no `id` and expect no response
        if req_id is None:
            return None

        if method == "initialize":
            return self._ok(
                req_id,
                {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {"tools": {}},
                    "serverInfo": {
                        "name": self.server_name,
                        "version": self.server_version,
                    },
                },
            )

        if method == "ping":
            return self._ok(req_id, {})

        if method == "tools/list":
            return self._ok(req_id, {"tools": self.registry.list_tools()})

        if method == "tools/call":
            name = params.get("name", "")
            arguments = params.get("arguments") or {}
            result = self.registry.call_tool(name, arguments)
            return self._ok(req_id, result)

        return self._error(req_id, -32601, f"Method not found: {method}")

    @staticmethod
    def _ok(req_id: Any, result: Dict[str, Any]) -> Dict[str, Any]:
        return {"jsonrpc": "2.0", "id": req_id, "result": result}

    @staticmethod
    def _error(req_id: Any, code: int, message: str) -> Dict[str, Any]:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": code, "message": message},
        }
