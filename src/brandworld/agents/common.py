"""Helpers shared by agents: retrieval context for prompts and citation hygiene."""

from __future__ import annotations

import re

from ..knowledge import Chunk, KnowledgeBase, tokens
from ..schemas import Citation


def context_block(hits: list[tuple[Chunk, float]]) -> str:
    """Format retrieved chunks for a prompt, each tagged with its source path."""
    return "\n\n".join(f"[source: {c.source} | section: {c.section}]\n{c.text}" for c, _ in hits)


def cite(hits: list[tuple[Chunk, float]], limit: int = 3) -> list[Citation]:
    seen: list[Citation] = []
    for chunk, _ in hits:
        citation = Citation(source=chunk.source, section=chunk.section)
        if citation not in seen:
            seen.append(citation)
        if len(seen) >= limit:
            break
    return seen


def clean_citations(
    citations: list[Citation], kb: KnowledgeBase, fallback: list[Citation]
) -> list[Citation]:
    """Keep only citations that point at real knowledge files. A live model can invent a
    path, so anything unknown is dropped and the retrieval citations fill the gap."""
    valid = [c for c in citations if kb.exists(c.source)]
    for c in fallback:
        if c not in valid and len(valid) < max(len(fallback), 1):
            valid.append(c)
    return valid or fallback


def keywords(text: str, limit: int = 3) -> list[str]:
    seen: list[str] = []
    for tok in tokens(text):
        if tok not in seen and not tok.isdigit():
            seen.append(tok)
    return seen[:limit]


def first_sentence(text: str) -> str:
    parts = re.split(r"(?<=[.])\s+", text.strip())
    return parts[0] if parts else text


def overlap(a: str, b: str) -> set[str]:
    return set(tokens(a)) & set(tokens(b))
