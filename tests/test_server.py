import io
import json

from mcp_server import MCPHandler, default_registry
from mcp_server.server import run_stdio


def test_initialize_and_list_tools():
    handler = MCPHandler(default_registry())

    init_resp = handler.handle_message({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert init_resp["result"]["serverInfo"]["name"] == "py-mcp"
    assert "tools" in init_resp["result"]["capabilities"]

    list_resp = handler.handle_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    names = [t["name"] for t in list_resp["result"]["tools"]]
    assert "get_time" in names
    assert "word_count" in names


def test_call_tool_and_unknown_tool():
    handler = MCPHandler(default_registry())

    ok = handler.handle_message({
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {"name": "word_count", "arguments": {"text": "hello MCP world"}},
    })
    assert ok["result"]["isError"] is False
    assert ok["result"]["content"][0]["text"] == "3 words, 15 characters"

    bad = handler.handle_message({
        "jsonrpc": "2.0",
        "id": 4,
        "method": "tools/call",
        "params": {"name": "missing_tool", "arguments": {}},
    })
    assert bad["result"]["isError"] is True


def test_stdio_transport_roundtrip():
    incoming = io.StringIO(
        json.dumps({"jsonrpc": "2.0", "id": 1, "method": "ping"}) + "\n"
        + json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n"
    )
    outgoing = io.StringIO()

    assert run_stdio(stdin=incoming, stdout=outgoing) == 0
    lines = outgoing.getvalue().strip().splitlines()
    assert len(lines) == 1
    assert json.loads(lines[0]) == {"jsonrpc": "2.0", "id": 1, "result": {}}
