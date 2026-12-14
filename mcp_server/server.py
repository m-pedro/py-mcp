import json
import sys
from typing import TextIO

from mcp_server.prompts import default_prompt_registry
from mcp_server.protocol import MCPHandler
from mcp_server.resources import default_resource_registry
from mcp_server.tools import default_registry


def run_stdio(
    handler: MCPHandler | None = None,
    stdin: TextIO = sys.stdin,
    stdout: TextIO = sys.stdout,
) -> int:
    active_handler = handler or MCPHandler(
        default_registry(),
        resources=default_resource_registry(),
        prompts=default_prompt_registry(),
    )

    for raw_line in stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError as exc:
            resp = MCPHandler._error(None, -32700, f"Parse error: {exc}")
        else:
            resp = active_handler.handle_message(msg)

        if resp is not None:
            stdout.write(json.dumps(resp) + "\n")
            stdout.flush()

    return 0


def main() -> int:
    return run_stdio()


if __name__ == "__main__":
    sys.exit(main())
