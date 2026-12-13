import pytest

from brandworld import config
from brandworld.llm import AnthropicModel, ModelRefusal, StubModel, get_model
from brandworld.schemas import RouterDecision


def test_stub_forced_even_with_key(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
    monkeypatch.setenv("BRANDWORLD_MODEL", "stub")
    assert isinstance(get_model(), StubModel)


def test_live_model_chosen_with_key(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
    monkeypatch.delenv("BRANDWORLD_MODEL", raising=False)
    assert get_model("agent").name == config.AGENT_MODEL == "claude-sonnet-5-5"
    assert get_model("judge").name == config.JUDGE_MODEL == "claude-haiku-5-5"


def _fake(stop_reason, captured):
    class Response:
        parsed_output = RouterDecision(skill="trend-scan", reason="test")

    Response.stop_reason = stop_reason

    class Messages:
        def parse(self, **kwargs):
            captured.update(kwargs)
            return Response()

    model = AnthropicModel.__new__(AnthropicModel)
    model.name, model.calls = "claude-sonnet-5-5", []
    model.client = type("Client", (), {"messages": Messages()})()
    return model


def test_live_call_uses_structured_output_and_no_temperature():
    captured = {}
    result = _fake("end_turn", captured).structured("router", "pick", RouterDecision, lambda: None)
    assert result.skill == "trend-scan"
    assert captured["output_format"] is RouterDecision
    assert captured["model"] == "claude-sonnet-5-5"
    assert "temperature" not in captured


def test_live_refusal_raises():
    with pytest.raises(ModelRefusal):
        _fake("refusal", {}).structured("router", "pick", RouterDecision, lambda: None)
