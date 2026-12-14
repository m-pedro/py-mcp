# py-mcp

A lightweight, zero-dependency Python **Model Context Protocol (MCP)** server communicating via JSON-RPC 2.0 over `stdio`. Supports **Tools**, **Resources**, and **Prompts**, including built-in integration with `taskcli`.

## Capabilities

### Built-in Tools
* **`get_time`**: Returns the current UTC timestamp in ISO-8601 format.
* **`word_count`**: Counts words and characters in a given string.
* **`list_tasks`**: Lists tasks from your `taskcli` JSON store (supports `pending_only` and `priority` filters).
* **`add_task`**: Adds a new task with `title`, optional `priority` (`low` | `med` | `high`), and optional ISO `due` date (`YYYY-MM-DD`).
* **`complete_task`**: Marks a `taskcli` task as completed by its integer `id`.

### Built-in Resources
* **`py-mcp://server/info`**: Returns JSON metadata about the server instance (`resources/list`, `resources/read`).

### Built-in Prompts
* **`summarize`**: Generates a summary prompt for a block of `text` with an optional `style` argument (`prompts/list`, `prompts/get`).

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

## Quick Local Tests (stdio)

```bash
# List tools
echo '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | py-mcp

# List resources & prompts
echo '{"jsonrpc":"2.0","id":2,"method":"resources/list"}' | py-mcp
echo '{"jsonrpc":"2.0","id":3,"method":"prompts/list"}' | py-mcp
```

## Environment Variables

* **`TASKCLI_DB`** *(optional)*: Custom path to your `taskcli` JSON file. Defaults to `~/.taskcli/tasks.json`.

## Client Configuration

Replace `/ABSOLUTE/PATH/TO/py-mcp` with the output of `pwd` inside your `py-mcp` directory.

### Claude Desktop

Add this to `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) or `%APPDATA%\Claude\claude_desktop_config.json` (Windows), then restart Claude Desktop:

```json
{
  "mcpServers": {
    "py-mcp": {
      "command": "/ABSOLUTE/PATH/TO/py-mcp/.venv/bin/py-mcp",
      "args": [],
      "env": {
        "TASKCLI_DB": "/Users/YOUR_USER/.taskcli/tasks.json"
      }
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
      "args": [],
      "env": {
        "TASKCLI_DB": "/Users/YOUR_USER/.taskcli/tasks.json"
      }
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
│   ├── task_tools.py        # taskcli integration (list_tasks, add_task, complete_task)
│   ├── resources.py         # Resource registry (resources/list, resources/read)
│   ├── prompts.py           # Prompt registry (prompts/list, prompts/get)
│   ├── protocol.py          # MCP JSON-RPC 2.0 router
│   └── server.py            # stdio transport loop
└── tests/
    └── test_server.py       # Unit tests for tools, resources, prompts & stdio
```
