"""Model layer.

Offline by default: StubModel runs a deterministic function supplied by each agent.
If ANTHROPIC_API_KEY is set (in the environment or .env), AnthropicModel is used instead:
claude-sonnet-5-5 for agents and claude-haiku-5-5 for the judge. Temperature is never set.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Protocol, TypeVar

from pydantic import BaseModel

from . import config

T = TypeVar("T", bound=BaseModel)

SYSTEM_PROMPT = (
    "You are part of a strategy team for Fernlow, a fictional British refillable home-care "
    "brand. Use only the knowledge provided. Write in British English. Never use em dashes. "
    "Never use hype words. Make no factual claim about Fernlow or its products unless it matches "
    "a proof point in knowledge/brand/world.yaml; message hooks with proof_point null are tone "
    "lines, not claims. Cite knowledge files by their exact path in the citations field."
)


class Model(Protocol):
    name: str

    def structured(self, task: str, prompt: str, schema: type[T], stub: Callable[[], T]) -> T: ...


class StubModel:
    """Deterministic offline model: returns the agent's own template output."""

    name = "stub"

    def __init__(self) -> None:
        self.calls: list[str] = []

    def structured(self, task: str, prompt: str, schema: type[T], stub: Callable[[], T]) -> T:
        self.calls.append(task)
        result = stub()
        return schema.model_validate(
            result.model_dump() if isinstance(result, BaseModel) else result
        )


class ModelRefusal(RuntimeError):
    pass


class AnthropicModel:
    """Live model using the Anthropic SDK's structured output parsing."""

    def __init__(self, model: str) -> None:
        import anthropic

        self.name = model
        self.client = anthropic.Anthropic()
        self.calls: list[str] = []

    def structured(self, task: str, prompt: str, schema: type[T], stub: Callable[[], T]) -> T:
        self.calls.append(task)
        response = self.client.messages.parse(
            model=self.name,
            max_tokens=16000,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": prompt}],
            output_format=schema,
        )
        if response.stop_reason == "refusal":
            raise ModelRefusal(f"{task}: model declined the request")
        parsed = response.parsed_output
        if parsed is None:
            raise RuntimeError(f"{task}: no structured output returned")
        return parsed


def get_model(role: str = "agent") -> Model:
    if not config.use_live_model():
        return StubModel()
    return AnthropicModel(config.JUDGE_MODEL if role == "judge" else config.AGENT_MODEL)
