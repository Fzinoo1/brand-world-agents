"""Knowledge base loader and hybrid retrieval.

Retrieval combines two rankers and merges them with reciprocal rank fusion (RRF):

* BM25 over word tokens (lexical match).
* Cosine similarity over character trigram counts. This is an offline stand-in for
  embeddings: it catches partial word matches ("refill" / "refilling") without a model.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import yaml

from . import config

STOPWORDS = frozenset(
    [
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "but",
        "by",
        "for",
        "from",
        "has",
        "have",
        "in",
        "into",
        "is",
        "it",
        "its",
        "of",
        "on",
        "or",
        "our",
        "so",
        "that",
        "the",
        "their",
        "them",
        "they",
        "this",
        "to",
        "was",
        "we",
        "were",
        "what",
        "when",
        "which",
        "who",
        "will",
        "with",
        "you",
        "your",
        "not",
        "no",
        "do",
        "does",
        "than",
        "then",
        "there",
        "these",
        "those",
        "very",
        "can",
        "just",
        "more",
        "most",
    ]
)

FRONT_MATTER = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)


def tokens(text: str) -> list[str]:
    """Lowercase word tokens, stopwords removed, with a light plural strip."""
    out = []
    for word in re.findall(r"[a-z0-9%]+", text.lower()):
        if word in STOPWORDS or len(word) < 2:
            continue
        if len(word) > 4 and word.endswith("s") and not word.endswith("ss"):
            word = word[:-1]
        out.append(word)
    return out


def trigrams(text: str) -> Counter[str]:
    grams: Counter[str] = Counter()
    for word in tokens(text):
        padded = f" {word} "
        for i in range(len(padded) - 2):
            grams[padded[i : i + 3]] += 1
    return grams


def cosine(a: Counter[str], b: Counter[str]) -> float:
    if not a or not b:
        return 0.0
    dot = sum(v * b.get(k, 0) for k, v in a.items())
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0


@dataclass(frozen=True)
class Chunk:
    source: str  # path relative to repo root, e.g. knowledge/brand/world.yaml
    section: str
    text: str
    doc_id: str
    tags: tuple[str, ...] = ()


@dataclass
class Doc:
    source: str
    doc_id: str
    title: str
    tags: list[str]
    data: object  # parsed YAML dict, or Markdown body string
    chunks: list[Chunk] = field(default_factory=list)


def _rel(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def _load_markdown(path: Path, root: Path) -> Doc:
    raw = path.read_text(encoding="utf-8")
    meta: dict = {}
    body = raw
    match = FRONT_MATTER.match(raw)
    if match:
        meta = yaml.safe_load(match.group(1)) or {}
        body = raw[match.end() :]
    source = _rel(path, root)
    doc = Doc(
        source, meta.get("id", path.stem), meta.get("title", path.stem), meta.get("tags", []), body
    )
    parts = re.split(r"^## +", body, flags=re.MULTILINE)
    for part in parts[1:]:
        heading, _, text = part.partition("\n")
        doc.chunks.append(
            Chunk(
                source,
                heading.strip(),
                f"{heading.strip()}. {text.strip()}",
                doc.doc_id,
                tuple(doc.tags),
            )
        )
    if not doc.chunks:
        doc.chunks.append(Chunk(source, doc.title, body.strip(), doc.doc_id, tuple(doc.tags)))
    return doc


def _flatten(value: object) -> str:
    if isinstance(value, dict):
        return " ".join(f"{k} {_flatten(v)}" for k, v in value.items())
    if isinstance(value, list):
        return " ".join(_flatten(v) for v in value)
    return str(value)


def _load_yaml(path: Path, root: Path) -> Doc:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    source = _rel(path, root)
    doc = Doc(
        source, data.get("id", path.stem), data.get("title", path.stem), data.get("tags", []), data
    )
    for key, value in data.items():
        if key in {"id", "tags", "centroid"}:
            continue
        text = f"{data.get('title', '')}. {key.replace('_', ' ')}: {_flatten(value)}"
        doc.chunks.append(Chunk(source, key, text, doc.doc_id, tuple(doc.tags)))
    return doc


class KnowledgeBase:
    """All knowledge files, chunked, with a hybrid search index."""

    def __init__(self, root: Path | None = None):
        self.root = Path(root or config.ROOT)
        kdir = self.root / "knowledge"
        self.docs: dict[str, Doc] = {}
        for path in sorted(kdir.rglob("*")):
            if path.suffix == ".md":
                doc = _load_markdown(path, self.root)
            elif path.suffix in {".yaml", ".yml"}:
                doc = _load_yaml(path, self.root)
            else:
                continue
            self.docs[doc.source] = doc
        self.chunks: list[Chunk] = [c for d in self.docs.values() for c in d.chunks]
        self._tok = [tokens(c.text) for c in self.chunks]
        self._tri = [trigrams(c.text) for c in self.chunks]
        self._df: Counter[str] = Counter()
        for toks in self._tok:
            self._df.update(set(toks))
        self._avgdl = sum(len(t) for t in self._tok) / max(len(self._tok), 1)

    # ---- typed accessors -------------------------------------------------
    def get(self, source: str) -> Doc:
        return self.docs[source]

    def exists(self, source: str) -> bool:
        return source in self.docs

    @property
    def world(self) -> dict:
        return self.docs["knowledge/brand/world.yaml"].data  # type: ignore[return-value]

    @property
    def rules(self) -> dict:
        return self.docs["knowledge/brand/rules.yaml"].data  # type: ignore[return-value]

    @property
    def proof_points(self) -> dict[str, str]:
        return {p["id"]: p["claim"] for p in self.world["proof_points"]}

    @property
    def segments(self) -> list[dict]:
        segs = [d.data for s, d in self.docs.items() if s.startswith("knowledge/audiences/")]
        return sorted(segs, key=lambda d: d["id"])  # type: ignore[index]

    @staticmethod
    def hook_texts(segment: dict) -> list[str]:
        """Message hook wording. Hooks are {text, proof_point} records."""
        return [h["text"] if isinstance(h, dict) else str(h) for h in segment["message_hooks"]]

    def segment_source(self, segment_id: str) -> str:
        return f"knowledge/audiences/{segment_id}.yaml"

    # ---- retrieval -------------------------------------------------------
    def _bm25(self, query_tokens: list[str], idx: int, k1: float = 1.5, b: float = 0.75) -> float:
        toks = self._tok[idx]
        if not toks:
            return 0.0
        tf = Counter(toks)
        n = len(self.chunks)
        score = 0.0
        for q in set(query_tokens):
            if q not in tf:
                continue
            idf = math.log(1 + (n - self._df[q] + 0.5) / (self._df[q] + 0.5))
            freq = tf[q]
            score += idf * freq * (k1 + 1) / (freq + k1 * (1 - b + b * len(toks) / self._avgdl))
        return score

    def search(
        self, query: str, k: int = 5, prefix: str | None = None, rrf_k: int = 60
    ) -> list[tuple[Chunk, float]]:
        """Hybrid search. Returns (chunk, fused score) sorted best first."""
        candidates = [
            i for i, c in enumerate(self.chunks) if prefix is None or c.source.startswith(prefix)
        ]
        if not candidates:
            return []
        q_tok = tokens(query)
        q_tri = trigrams(query)
        lexical = sorted(candidates, key=lambda i: (-self._bm25(q_tok, i), i))
        dense = sorted(candidates, key=lambda i: (-cosine(q_tri, self._tri[i]), i))
        fused: dict[int, float] = {}
        for ranking in (lexical, dense):
            for rank, i in enumerate(ranking):
                fused[i] = fused.get(i, 0.0) + 1.0 / (rrf_k + rank + 1)
        best = sorted(fused, key=lambda i: (-fused[i], i))[:k]
        return [(self.chunks[i], round(fused[i], 6)) for i in best]


@lru_cache(maxsize=4)
def load_knowledge(root: str | None = None) -> KnowledgeBase:
    return KnowledgeBase(Path(root) if root else None)
