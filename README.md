# py-mcp

A lightweight, zero-dependency Python **Model Context Protocol (MCP)** server communicating via JSON-RPC 2.0 over `stdio`.

## Built-in Tools

* **`get_time`**: Returns the current UTC timestamp in ISO-8601 format.
* **`word_count`**: Counts words and characters in a given string.

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

## Quick Local Test (stdio)

```bash
echo '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | py-mcp
```

## Client Configuration

Replace `/ABSOLUTE/PATH/TO/py-mcp` with the output of `pwd` inside your `py-mcp` directory.

### Claude Desktop

Add this to `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) or `%APPDATA%\Claude\claude_desktop_config.json` (Windows), then restart Claude Desktop:

```json
{
  "mcpServers": {
    "py-mcp": {
      "command": "/ABSOLUTE/PATH/TO/py-mcp/.venv/bin/py-mcp",
      "args": []
    }
  }
}
```

### Cursor

Add this to `.cursor/mcp.json` in your workspace (or `~/.cursor/mcp.json` globally):

```json
{
  "mcpServers": {
    "py-mcp": {
      "command": "/ABSOLUTE/PATH/TO/py-mcp/.venv/bin/py-mcp",
      "args": []
    }
  }
}
```

## Running Tests

```bash
python -m pip install pytest
python -m pytest -v
```

## Project Structure

```text
py-mcp/
├── pyproject.toml           # Package metadata & `py-mcp` console script
├── mcp_server/
│   ├── __init__.py
│   ├── tools.py             # Tool registry, JSON Schemas & starter tools
│   ├── protocol.py          # MCP JSON-RPC 2.0 router (initialize, tools/list, tools/call)
│   └── server.py            # stdio transport loop
└── tests/
    └── test_server.py       # Unit tests for handshake, listing & tool execution
```
