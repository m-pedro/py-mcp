from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List


@dataclass(frozen=True)
class PromptArgument:
    name: str
    description: str
    required: bool = False

    def to_mcp_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "required": self.required,
        }


@dataclass(frozen=True)
class Prompt:
    name: str
    description: str
    builder: Callable[[Dict[str, str]], List[Dict[str, Any]]]
    arguments: List[PromptArgument] = field(default_factory=list)

    def to_mcp_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "arguments": [a.to_mcp_dict() for a in self.arguments],
        }


class PromptRegistry:
    def __init__(self) -> None:
        self._prompts: Dict[str, Prompt] = {}

    def register(self, prompt: Prompt) -> None:
        self._prompts[prompt.name] = prompt

    def list_prompts(self) -> List[Dict[str, Any]]:
        return [p.to_mcp_dict() for p in self._prompts.values()]

    def get_prompt(self, name: str, arguments: Dict[str, str]) -> Dict[str, Any]:
        if name not in self._prompts:
            raise KeyError(f"Unknown prompt: {name}")
        prompt = self._prompts[name]
        for arg in prompt.arguments:
            if arg.required and not arguments.get(arg.name):
                raise ValueError(f"Missing required argument: {arg.name}")
        return {
            "description": prompt.description,
            "messages": prompt.builder(arguments),
        }


def _build_summarize(args: Dict[str, str]) -> List[Dict[str, Any]]:
    style = args.get("style", "concise bullet points")
    return [
        {
            "role": "user",
            "content": {
                "type": "text",
                "text": f"Summarize the following text in {style}:\n\n{args['text']}",
            },
        }
    ]


def default_prompt_registry() -> PromptRegistry:
    registry = PromptRegistry()
    registry.register(
        Prompt(
            name="summarize",
            description="Generate a summary prompt for a block of text.",
            arguments=[
                PromptArgument("text", "Text to summarize.", required=True),
                PromptArgument("style", "Optional output style (e.g. 'one sentence').", required=False),
            ],
            builder=_build_summarize,
        )
    )
    return registry
