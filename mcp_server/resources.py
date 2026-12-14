from dataclasses import dataclass
import json
from typing import Any, Callable, Dict, List


@dataclass(frozen=True)
class Resource:
    uri: str
    name: str
    description: str
    mime_type: str
    reader: Callable[[], str]

    def to_mcp_dict(self) -> Dict[str, Any]:
        return {
            "uri": self.uri,
            "name": self.name,
            "description": self.description,
            "mimeType": self.mime_type,
        }


class ResourceRegistry:
    def __init__(self) -> None:
        self._resources: Dict[str, Resource] = {}

    def register(self, resource: Resource) -> None:
        self._resources[resource.uri] = resource

    def list_resources(self) -> List[Dict[str, Any]]:
        return [r.to_mcp_dict() for r in self._resources.values()]

    def read_resource(self, uri: str) -> Dict[str, Any]:
        if uri not in self._resources:
            raise KeyError(f"Unknown resource URI: {uri}")
        res = self._resources[uri]
        return {
            "contents": [
                {
                    "uri": res.uri,
                    "mimeType": res.mime_type,
                    "text": res.reader(),
                }
            ]
        }


def default_resource_registry() -> ResourceRegistry:
    registry = ResourceRegistry()
    registry.register(
        Resource(
            uri="py-mcp://server/info",
            name="Server Info",
            description="Static metadata about this py-mcp server instance.",
            mime_type="application/json",
            reader=lambda: json.dumps(
                {"name": "py-mcp", "version": "0.2.0", "transport": "stdio"},
                indent=2,
            ),
        )
    )
    return registry
