"""Guards against unsupported claims, the problem the live judge found in the first live run."""

from brandworld.agents import brief, concepts
from brandworld.evals.judge import judge_input

# Phrases that make a claim Fernlow has no proof point for.
UNSUPPORTED = [
    "ten-second",
    "ten seconds",
    "never run out",
    "tested on",
    "in store",
    "how we measured",
    "show code",
    "for less",
    "roast tray",
    "most sustainable",
]


def test_every_hook_names_a_real_proof_point_or_none(kb):
    for seg in kb.segments:
        for hook in seg["message_hooks"]:
            assert set(hook) == {"text", "proof_point"}, seg["id"]
            pp = hook["proof_point"]
            assert pp is None or pp in kb.proof_points, (seg["id"], pp)


def test_tone_lines_make_no_numeric_claim(kb):
    for seg in kb.segments:
        for hook in seg["message_hooks"]:
            if hook["proof_point"] is None:
                assert not any(ch.isdigit() for ch in hook["text"]), hook["text"]


def test_knowledge_and_templates_avoid_unsupported_claims(kb):
    texts = [h for seg in kb.segments for h in kb.hook_texts(seg)]
    texts += list(brief.CTAS.values()) + list(concepts.PROOF_LINES.values())
    texts += list(concepts.NAMES.values()) + list(concepts.VISUALS.values())
    texts += [c.text for c in kb.get("knowledge/brand/tone-of-voice.md").chunks if "Do:" in c.text]
    for text in texts:
        low = text.lower()
        found = [p for p in UNSUPPORTED if p in low and "do not claim" not in low]
        assert not found, (text, found)


def test_judge_sees_synthetic_test(full_run):
    seen = judge_input(full_run)
    assert seen["synthetic_test_report"]["label"].startswith("SYNTHETIC")
    assert "concepts" in seen and "brief_package" in seen
