"""Brand-check step. Rule-based and deterministic on purpose: a gate should not depend on
a model's mood. It reads knowledge/brand/rules.yaml and blocks output that breaks a rule."""

from __future__ import annotations

import re
from collections.abc import Iterable

from pydantic import BaseModel

from ..knowledge import KnowledgeBase
from ..schemas import BrandCheckResult, Citation, Violation

RULES_SOURCE = "knowledge/brand/rules.yaml"
EM_DASH = "—"
HEADLINE_FIELDS = ("name", "line", "title", "proposition")

# Replacements used by the offline revise step.
SUGGESTED = {
    "BR-01": "",
    "BR-02": "",
    "BR-03": "",
}


def flatten(obj: object, prefix: str = "") -> Iterable[tuple[str, str]]:
    """Yield (field path, text) for every string inside a model, dict or list.
    Citations are skipped: they are file paths, not copy."""
    if isinstance(obj, BaseModel):
        obj = obj.model_dump()
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key in {"citations", "id", "proof_point", "segment_id", "concept_id", "trend_id"}:
                continue
            yield from flatten(value, f"{prefix}.{key}" if prefix else key)
    elif isinstance(obj, list):
        for i, value in enumerate(obj):
            yield from flatten(value, f"{prefix}[{i}]")
    elif isinstance(obj, str):
        yield prefix, obj


def _term_pattern(term: str) -> re.Pattern[str]:
    return re.compile(rf"(?<![a-z]){re.escape(term.lower())}(?![a-z])")


def check_text(fields: Iterable[tuple[str, str]], kb: KnowledgeBase) -> BrandCheckResult:
    rules = kb.rules
    violations: list[Violation] = []
    allowed_pct = set(rules["percent_claims"]["allowed"])
    spelling = rules["british_spelling"]
    for field_name, text in fields:
        low = text.lower()
        for entry in rules["banned_terms"]:
            if _term_pattern(entry["term"]).search(low):
                violations.append(
                    Violation(
                        rule=entry["rule"],
                        field=field_name,
                        found=entry["term"],
                        reason=entry["reason"],
                    )
                )
        if EM_DASH in text:
            violations.append(
                Violation(
                    rule=rules["no_em_dash"]["rule"],
                    field=field_name,
                    found=EM_DASH,
                    reason=rules["no_em_dash"]["reason"],
                )
            )
        leaf = field_name.rsplit(".", 1)[-1].split("[")[0]
        if leaf in HEADLINE_FIELDS and "!" in text:
            rule = rules["headline_exclamation"]
            violations.append(
                Violation(rule=rule["rule"], field=field_name, found="!", reason=rule["reason"])
            )
        for us, uk in spelling["pairs"].items():
            if re.search(rf"\b{us}", low):
                violations.append(
                    Violation(
                        rule=spelling["rule"],
                        field=field_name,
                        found=us,
                        reason=f"{spelling['reason']}: {uk}",
                    )
                )
        for pct in re.findall(r"\d+(?:\.\d+)?%", text):
            if pct not in allowed_pct:
                rule = rules["percent_claims"]
                violations.append(
                    Violation(rule=rule["rule"], field=field_name, found=pct, reason=rule["reason"])
                )
    return BrandCheckResult(
        passed=not violations,
        violations=violations,
        citations=[
            Citation(source=RULES_SOURCE),
            Citation(source="knowledge/brand/tone-of-voice.md"),
        ],
    )


def brand_check(obj: object, kb: KnowledgeBase) -> BrandCheckResult:
    return check_text(flatten(obj), kb)


def sanitise(text: str, kb: KnowledgeBase) -> str:
    """Deterministic fix-up used by the offline revise step."""
    rules = kb.rules
    out = text.replace(f" {EM_DASH} ", ", ").replace(EM_DASH, ", ")
    for entry in rules["banned_terms"]:
        replacement = SUGGESTED.get(entry["rule"], "")
        out = re.sub(
            rf"(?<![A-Za-z]){re.escape(entry['term'])}(?![A-Za-z])", replacement, out, flags=re.I
        )
    for us, uk in rules["british_spelling"]["pairs"].items():
        out = re.sub(rf"\b{us}", uk, out, flags=re.I)
    allowed = set(rules["percent_claims"]["allowed"])
    out = re.sub(r"\d+(?:\.\d+)?%", lambda m: m.group(0) if m.group(0) in allowed else "", out)
    out = out.replace("!", ".")
    out = re.sub(r"\s{2,}", " ", out)
    out = re.sub(r"\s+([,.])", r"\1", out)
    out = re.sub(r",\s*,", ",", out)
    out = re.sub(r"\.{2,}", ".", out)
    # Tidy spaces left inside a quoted phrase after a term was removed: ' kitchens ' -> 'kitchens'
    out = re.sub(r"(^|\s)'\s*([^']*?)\s*'(?=[\s.,;:)]|$)", r"\1'\2'", out)
    out = out.strip(" ,")
    if text[:1].isupper() and out:
        out = out[0].upper() + out[1:]
    return out


def sanitise_obj(obj: object, kb: KnowledgeBase) -> object:
    if isinstance(obj, dict):
        return {
            k: (
                v
                if k
                in {
                    "citations",
                    "id",
                    "proof_point",
                    "segment_id",
                    "concept_id",
                    "trend_id",
                    "route",
                }
                else sanitise_obj(v, kb)
            )
            for k, v in obj.items()
        }
    if isinstance(obj, list):
        return [sanitise_obj(v, kb) for v in obj]
    if isinstance(obj, str):
        return sanitise(obj, kb)
    return obj
