from datetime import date
import json
import os
from pathlib import Path
from typing import Any, Dict, List

from mcp_server.tools import Tool, ToolRegistry

VALID_PRIORITIES = ("low", "med", "high")


def _resolve_db(db_path: Path | None = None) -> Path:
    if db_path is not None:
        return db_path
    env_path = os.environ.get("TASKCLI_DB")
    if env_path:
        return Path(env_path).expanduser()
    return Path.home() / ".taskcli" / "tasks.json"


def _load_tasks(path: Path) -> List[Dict[str, Any]]:
    if not path.is_file():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def _save_tasks(path: Path, tasks: List[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(tasks, indent=2), encoding="utf-8")


def register_task_tools(registry: ToolRegistry, db_path: Path | None = None) -> None:
    def list_tasks(args: Dict[str, Any]) -> str:
        path = _resolve_db(db_path)
        tasks = _load_tasks(path)
        if args.get("pending_only"):
            tasks = [t for t in tasks if not t.get("done", False)]
        priority = args.get("priority")
        if priority:
            tasks = [t for t in tasks if t.get("priority", "med") == priority]
        if not tasks:
            return "No tasks found."
        return json.dumps(tasks, indent=2)

    def add_task(args: Dict[str, Any]) -> str:
        title = str(args.get("title", "")).strip()
        if not title:
            raise ValueError("Task title cannot be empty.")
        priority = str(args.get("priority", "med"))
        if priority not in VALID_PRIORITIES:
            raise ValueError(f"Invalid priority '{priority}'. Choose from: {', '.join(VALID_PRIORITIES)}.")
        due = args.get("due")
        if due is not None:
            date.fromisoformat(str(due))

        path = _resolve_db(db_path)
        tasks = _load_tasks(path)
        next_id = max((int(t["id"]) for t in tasks), default=0) + 1
        task = {
            "id": next_id,
            "title": title,
            "done": False,
            "priority": priority,
            "due": str(due) if due is not None else None,
        }
        tasks.append(task)
        _save_tasks(path, tasks)
        return json.dumps(task, indent=2)

    def complete_task(args: Dict[str, Any]) -> str:
        if "id" not in args:
            raise ValueError("Missing required argument: id")
        task_id = int(args["id"])
        path = _resolve_db(db_path)
        tasks = _load_tasks(path)
        for task in tasks:
            if int(task["id"]) == task_id:
                task["done"] = True
                _save_tasks(path, tasks)
                return json.dumps(task, indent=2)
        raise ValueError(f"Task {task_id} not found.")

    registry.register(
        Tool(
            name="list_tasks",
            description="List tasks from the taskcli JSON store.",
            input_schema={
                "type": "object",
                "properties": {
                    "pending_only": {
                        "type": "boolean",
                        "description": "If true, return only incomplete tasks.",
                    },
                    "priority": {
                        "type": "string",
                        "enum": list(VALID_PRIORITIES),
                        "description": "Optional priority filter.",
                    },
                },
            },
            handler=list_tasks,
        )
    )
    registry.register(
        Tool(
            name="add_task",
            description="Add a new task to the taskcli JSON store.",
            input_schema={
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Task description."},
                    "priority": {
                        "type": "string",
                        "enum": list(VALID_PRIORITIES),
                        "description": "Task priority (default: med).",
                    },
                    "due": {
                        "type": "string",
                        "description": "Optional due date in YYYY-MM-DD format.",
                    },
                },
                "required": ["title"],
            },
            handler=add_task,
        )
    )
    registry.register(
        Tool(
            name="complete_task",
            description="Mark a taskcli task as completed by its ID.",
            input_schema={
                "type": "object",
                "properties": {
                    "id": {"type": "integer", "description": "Task ID to complete."},
                },
                "required": ["id"],
            },
            handler=complete_task,
        )
    )
