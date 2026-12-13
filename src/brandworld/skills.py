"""Skills library loader. Each skill is skills/<name>/SKILL.md with YAML front matter."""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import yaml

from . import config

REQUIRED_SECTIONS = ("When to use", "Inputs", "Steps", "Output format")


@dataclass(frozen=True)
class Skill:
    name: str
    description: str
    agent: str
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]
    body: str
    path: str

    def section(self, heading: str) -> str:
        match = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", self.body, re.M | re.S)
        return match.group(1).strip() if match else ""


def parse_skill(path: Path, root: Path) -> Skill:
    raw = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", raw, re.S)
    if not match:
        raise ValueError(f"{path} has no front matter")
    meta = yaml.safe_load(match.group(1))
    return Skill(
        name=meta["name"],
        description=meta["description"],
        agent=meta["agent"],
        inputs=tuple(meta.get("inputs", [])),
        outputs=tuple(meta.get("outputs", [])),
        body=raw[match.end() :],
        path=path.relative_to(root).as_posix(),
    )


# Order matters: the router walks the registry in this order.
SKILL_ORDER = (
    "trend-scan",
    "concept-development",
    "brand-check",
    "synthetic-audience-test",
    "brief-writer",
)


@lru_cache(maxsize=4)
def load_skills(root: str | None = None) -> dict[str, Skill]:
    base = Path(root) if root else config.ROOT
    found = {}
    for path in sorted((base / "skills").glob("*/SKILL.md")):
        skill = parse_skill(path, base)
        found[skill.name] = skill
    ordered = {name: found[name] for name in SKILL_ORDER if name in found}
    ordered.update({k: v for k, v in found.items() if k not in ordered})
    return ordered
