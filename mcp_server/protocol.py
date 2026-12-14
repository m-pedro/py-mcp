from typing import Any, Dict

from mcp_server.prompts import PromptRegistry
from mcp_server.resources import ResourceRegistry
from mcp_server.tools import ToolRegistry

PROTOCOL_VERSION = "2024-11-05"


class MCPHandler:
    """Handles MCP JSON-RPC 2.0 requests for tools, resources, and prompts."""

    def __init__(
        self,
        registry: ToolRegistry,
        resources: ResourceRegistry | None = None,
        prompts: PromptRegistry | None = None,
        server_name: str = "py-mcp",
        server_version: str = "0.2.0",
    ) -> None:
        self.registry = registry
        self.resources = resources
        self.prompts = prompts
        self.server_name = server_name
        self.server_version = server_version

    def handle_message(self, msg: Dict[str, Any]) -> Dict[str, Any] | None:
        method = msg.get("method")
        req_id = msg.get("id")
        params = msg.get("params") or {}

        if req_id is None:
            return None

        if method == "initialize":
            capabilities: Dict[str, Any] = {"tools": {}}
            if self.resources is not None:
                capabilities["resources"] = {}
            if self.prompts is not None:
                capabilities["prompts"] = {}
            return self._ok(
                req_id,
                {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": capabilities,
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
            return self._ok(req_id, self.registry.call_tool(name, arguments))

        if method == "resources/list":
            items = self.resources.list_resources() if self.resources else []
            return self._ok(req_id, {"resources": items})

        if method == "resources/read":
            if self.resources is None:
                return self._error(req_id, -32601, "Resources capability is not enabled.")
            uri = params.get("uri", "")
            try:
                return self._ok(req_id, self.resources.read_resource(uri))
            except KeyError as exc:
                return self._error(req_id, -32602, str(exc))

        if method == "prompts/list":
            items = self.prompts.list_prompts() if self.prompts else []
            return self._ok(req_id, {"prompts": items})

        if method == "prompts/get":
            if self.prompts is None:
                return self._error(req_id, -32601, "Prompts capability is not enabled.")
            name = params.get("name", "")
            arguments = params.get("arguments") or {}
            try:
                return self._ok(req_id, self.prompts.get_prompt(name, arguments))
            except (KeyError, ValueError) as exc:
                return self._error(req_id, -32602, str(exc))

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
