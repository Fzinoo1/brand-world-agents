"""MCP server exposing the knowledge base and skills as tools over stdio.

Run with `brandworld mcp` or `python -m brandworld.mcp_server`."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from .agents.brand_check import check_text
from .knowledge import load_knowledge
from .skills import load_skills

server = FastMCP("brandworld")


@server.tool()
def search_knowledge(query: str, k: int = 5) -> list[dict]:
    """Hybrid search (BM25 + character trigrams) over the Fernlow knowledge base.
    Returns chunks with their source file and section, for citation."""
    kb = load_knowledge()
    return [
        {"source": c.source, "section": c.section, "score": score, "text": c.text}
        for c, score in kb.search(query, k=max(1, min(k, 20)))
    ]


@server.tool()
def get_knowledge_file(path: str) -> str:
    """Return the raw text of one knowledge file, e.g. knowledge/brand/world.yaml."""
    kb = load_knowledge()
    if not kb.exists(path):
        raise ValueError(f"Unknown knowledge file: {path}. Known: {sorted(kb.docs)}")
    return (kb.root / path).read_text(encoding="utf-8")


@server.tool()
def list_skills() -> list[dict]:
    """List the skills in the skills library with their inputs and outputs."""
    return [
        {
            "name": s.name,
            "description": s.description,
            "inputs": list(s.inputs),
            "outputs": list(s.outputs),
        }
        for s in load_skills().values()
    ]


@server.tool()
def get_skill(name: str) -> str:
    """Return the full SKILL.md for one skill."""
    skills = load_skills()
    if name not in skills:
        raise ValueError(f"Unknown skill: {name}. Known: {list(skills)}")
    return (load_knowledge().root / skills[name].path).read_text(encoding="utf-8")


@server.tool()
def brand_check(text: str) -> dict:
    """Check copy against Fernlow's brand rules. Returns passed and any violations."""
    result = check_text([("text", text)], load_knowledge())
    return result.model_dump()


def main() -> None:
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
