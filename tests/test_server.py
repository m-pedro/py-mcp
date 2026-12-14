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


def test_resources_list_and_read():
    from mcp_server import default_resource_registry

    handler = MCPHandler(default_registry(), resources=default_resource_registry())

    init_resp = handler.handle_message({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert "resources" in init_resp["result"]["capabilities"]

    list_resp = handler.handle_message({"jsonrpc": "2.0", "id": 2, "method": "resources/list"})
    uris = [r["uri"] for r in list_resp["result"]["resources"]]
    assert "py-mcp://server/info" in uris

    read_resp = handler.handle_message({
        "jsonrpc": "2.0",
        "id": 3,
        "method": "resources/read",
        "params": {"uri": "py-mcp://server/info"},
    })
    content = read_resp["result"]["contents"][0]
    assert content["mimeType"] == "application/json"
    assert '"name": "py-mcp"' in content["text"]

    missing = handler.handle_message({
        "jsonrpc": "2.0",
        "id": 4,
        "method": "resources/read",
        "params": {"uri": "py-mcp://missing"},
    })
    assert missing["error"]["code"] == -32602


def test_prompts_list_and_get():
    from mcp_server import default_prompt_registry

    handler = MCPHandler(default_registry(), prompts=default_prompt_registry())

    init_resp = handler.handle_message({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert "prompts" in init_resp["result"]["capabilities"]

    list_resp = handler.handle_message({"jsonrpc": "2.0", "id": 2, "method": "prompts/list"})
    names = [p["name"] for p in list_resp["result"]["prompts"]]
    assert "summarize" in names

    get_resp = handler.handle_message({
        "jsonrpc": "2.0",
        "id": 3,
        "method": "prompts/get",
        "params": {"name": "summarize", "arguments": {"text": "MCP is great.", "style": "one line"}},
    })
    msg_text = get_resp["result"]["messages"][0]["content"]["text"]
    assert "one line" in msg_text
    assert "MCP is great." in msg_text

    missing_arg = handler.handle_message({
        "jsonrpc": "2.0",
        "id": 4,
        "method": "prompts/get",
        "params": {"name": "summarize", "arguments": {}},
    })
    assert missing_arg["error"]["code"] == -32602


def test_taskcli_mcp_tools(tmp_path):
    from mcp_server.task_tools import register_task_tools
    from mcp_server.tools import ToolRegistry

    db_file = tmp_path / "tasks.json"
    registry = ToolRegistry()
    register_task_tools(registry, db_path=db_file)
    handler = MCPHandler(registry)

    # Add two tasks
    add1 = handler.handle_message({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": "add_task",
            "arguments": {"title": "Ship py-mcp", "priority": "high", "due": "2026-12-31"},
        },
    })
    assert add1["result"]["isError"] is False
    created = json.loads(add1["result"]["content"][0]["text"])
    assert created == {
        "id": 1,
        "title": "Ship py-mcp",
        "done": False,
        "priority": "high",
        "due": "2026-12-31",
    }

    handler.handle_message({
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {"name": "add_task", "arguments": {"title": "Buy coffee", "priority": "low"}},
    })

    # Complete task 1
    done = handler.handle_message({
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {"name": "complete_task", "arguments": {"id": 1}},
    })
    assert done["result"]["isError"] is False
    assert json.loads(done["result"]["content"][0]["text"])["done"] is True

    # List pending tasks only
    listed = handler.handle_message({
        "jsonrpc": "2.0",
        "id": 4,
        "method": "tools/call",
        "params": {"name": "list_tasks", "arguments": {"pending_only": True}},
    })
    pending = json.loads(listed["result"]["content"][0]["text"])
    assert len(pending) == 1
    assert pending[0]["title"] == "Buy coffee"

    # Missing task ID returns isError: True
    missing = handler.handle_message({
        "jsonrpc": "2.0",
        "id": 5,
        "method": "tools/call",
        "params": {"name": "complete_task", "arguments": {"id": 99}},
    })
    assert missing["result"]["isError"] is True
