# SPEC: brand-world-agents

A small "agentic operating system" for a creative company. It turns a strategy
process (insight, ideas, testing, brief) into a system of agents, and shows how
to prove those agents are good before people rely on them.

Everything is fictional and synthetic. The brand, **Fernlow**, is invented: a
British refillable home-care brand (washing-up liquid, surface spray, laundry
liquid sold in aluminium bottles with paper refill pouches). It is not a real
company.

## 1. Goals and non-goals

Goals
- Show a strategy workflow as named, inspectable steps with typed outputs.
- Every agent output cites the knowledge files it drew on.
- A brand-check gate that can block output, not just warn.
- An evaluation harness with a baseline that CI enforces.
- Runs fully offline by default. No API key needed for tests or CI.

Non-goals
- Not a production system. No auth, no multi-user, no UI beyond a CLI.
- Synthetic testing is not research and is never presented as such.

## 2. Runtime and models

- Python 3.12 (CI also runs 3.11). Package `brandworld`, src layout, `pyproject.toml`.
- Dependencies: `langgraph`, `langgraph-checkpoint-sqlite`, `pydantic>=2`, `pyyaml`,
  `python-dotenv`, `anthropic`, `mcp`. Dev: `pytest`, `ruff`.
- `brandworld.llm` exposes one interface: `model.structured(task, prompt, schema, stub)`
  returning a validated Pydantic object.
  - **StubModel (default)**: deterministic. Each agent supplies a `stub` function that
    builds the output from the knowledge base with fixed templates and stable sorting.
    Same input, same output, every time.
  - **AnthropicModel**: used only if `ANTHROPIC_API_KEY` is set (loaded from `.env` with
    python-dotenv). Agents use `claude-sonnet-5-5`, the judge uses `claude-haiku-5-5`.
    Uses `client.messages.parse(output_format=Schema)`. No `temperature` is set.
  - `BRANDWORLD_MODEL=stub` forces the stub even when a key is present (used by CI).

## 3. Knowledge base (`knowledge/`)

```
knowledge/
  brand/world.yaml          # purpose, values, personality, proof points
  brand/tone-of-voice.md    # verbal rules with do / don't examples
  brand/visual-rules.md     # palette, type, photography, layout rules
  brand/rules.yaml          # machine-readable rules used by brand-check
  audiences/<segment>.yaml  # 4 segments: profile, needs, barriers, media, centroid
  category/insights.md      # category insight, sectioned with ids
```

- Each file has front matter or a top-level `id`, `title`, `tags`.
- `brandworld.knowledge.load_knowledge()` returns `Doc` objects split into
  chunks (Markdown by `##` heading, YAML by top-level key).
- `search(query, k)` is **hybrid retrieval**: BM25 over word tokens plus cosine
  similarity over character trigram vectors (an offline stand-in for embeddings,
  and described as such), merged with reciprocal rank fusion. Returns chunks with
  `source` (file path) and `section`.
- Every agent output model has `citations: list[Citation]` where each citation
  names a file under `knowledge/` (and section). Citations are validated to exist.

## 4. Skills library (`skills/`)

One folder per skill, each with a `SKILL.md`: front matter (`name`, `description`,
`inputs`, `outputs`, `agent`) then sections *When to use*, *Inputs*, *Steps*,
*Output format*.

Skills: `trend-scan`, `concept-development`, `synthetic-audience-test`,
`brief-writer`, `brand-check`.

`brandworld.skills.load_skills()` parses them into a registry. The orchestrator
routes by skill name, and the MCP server serves them.

## 5. Agents (LangGraph)

Pydantic output models in `brandworld.schemas`:

| Agent | Skill | Input | Output |
|---|---|---|---|
| Trends | trend-scan | folder of trend notes (`data/trend_notes/*.md`) and optional seed trend | `TrendReport` (ranked `Trend`s with score breakdown, citations) |
| Concept | concept-development | chosen trend + brand world | `ConceptSet` (exactly 3 `Concept`s: name, idea, line, why it fits, citations) |
| Synthetic testing | synthetic-audience-test | concepts + 4 segments | `SyntheticTestReport` (concept x segment scores 1-5 with reasons, `label="SYNTHETIC - not real research"`) |
| Brief | brief-writer | winning concept + test report | `CreativeBrief` (one page) + `ContentMatrix` (audience x format x message) |
| Brand check | brand-check | any text output | `BrandCheckResult` (pass/fail, violations with rule id) |

Brand check rules (from `rules.yaml`): banned words (hype and unprovable claims
such as "revolutionary", "100% natural", "chemical-free"), no em dashes, no
exclamation marks in headlines, no guilt or fear framing phrases, required
British spellings for a known list, claims must match a listed proof point.
A failed check **blocks**: the graph routes to a single revise step, re-checks,
and if it still fails the run ends with status `blocked` and no brief is written.

### Orchestrator

- `StateGraph` with nodes: `router`, `trend_scan`, `concept_development`,
  `brand_check_concepts`, `revise_concepts`, `synthetic_test`, `human_approval`,
  `brief_writer`, `brand_check_brief`, `finish`.
- `router` chooses the next skill from the registry: it lists skills whose inputs
  are present and whose outputs are missing. With a real model it asks the model to
  pick; the stub picks the first eligible in registry order. An invalid choice falls
  back to the deterministic pick. Every decision is logged in `state.trace`.
- Memory: `SqliteSaver` checkpoint (default `.brandworld/checkpoints.sqlite`),
  keyed by `thread_id`. A run can be resumed.
- Human approval: `interrupt()` before the brief, showing the winning concept and
  test summary. The CLI asks `Approve? [y/N]`; `--auto-approve` skips the prompt
  (used in eval and CI). Rejection ends the run with status `rejected`.

## 6. Content engine example

`data/audience_panel.csv`: 120 synthetic respondents (id, age band, region, household
size, shopping channel, price sensitivity, eco motivation, convenience need,
design interest, scepticism, preferred formats).

`brandworld.content_engine`:
1. Load CSV.
2. Group respondents by nearest centroid to the 4 segment profiles in
   `knowledge/audiences/` (deterministic, explainable, reports group share and
   mean attributes).
3. Build a brief from the grouped data and a given concept.
4. Produce a content matrix sized by group share and preferred formats.

CLI: `brandworld content-engine --csv data/audience_panel.csv`.

## 7. Evaluation (`eval/` for data, `src/brandworld/evals/` for code)

- `eval/cases.yaml`: 24 cases. Each has a trend prompt and expectations
  (e.g. `must_cite`, `forbidden_terms`, `expect_status`). Includes adversarial
  cases that tempt off-brand language.
- `eval/rubric.md`: four criteria, each scored 0 to 1 and mapped to 1 to 5 for humans:
  - **On-brand**: no brand-check violations in released output, and short sentences.
  - **Grounded**: share of outputs with valid citations, and cited text overlaps the claim.
  - **Useful**: brief completeness (all sections, single-minded proposition within
    length, matrix covers all 4 segments and at least 2 formats each, messages tailored).
  - **Distinct**: 1 minus mean pairwise similarity between the 3 concepts.
- `brandworld/evals/checks.py`: automated checks implementing the rubric.
- `brandworld/evals/judge.py`: optional LLM judge (Haiku 5.5) that scores the same four criteria
  1 to 5 with a reason. Offline it uses a stub judge derived from the checks, and
  labels results `judge_model=stub`.
- `eval/human_review.csv`: review sheet (case id, criterion, human score, notes).
  The shipped copy is filled with **illustrative synthetic scores**, clearly labelled.
  `brandworld/evals/compare.py` reports agreement between human and judge scores
  (mean absolute difference, exact and within-one agreement, Spearman rho).
- `eval/baseline.json`: per-criterion mean and per-case scores, keyed by model.
  `make eval` runs all cases and exits 1 if any aggregate or per-case score drops
  below baseline (tolerance 1e-6). `make baseline` rewrites it.
- Results written to `eval/results/latest.json` and `latest.md`.

## 8. MCP server

`brandworld.mcp_server` (FastMCP, stdio). Tools:
`search_knowledge(query, k)`, `get_knowledge_file(path)`, `list_skills()`,
`get_skill(name)`, `brand_check(text)`.
Test: spawn the server as a subprocess with the MCP stdio client, list tools,
call each one, assert results.

## 9. CLI

```
brandworld run --trend "..." [--auto-approve] [--out outputs/] [--thread-id ID]
brandworld trends [--notes data/trend_notes]
brandworld content-engine [--csv data/audience_panel.csv]
brandworld mcp
```

`run` writes to `outputs/<slug>/`: `trends.md`, `concepts.md`,
`synthetic-test.md`, `brief.md`, `content-matrix.md`, `trace.md`.

## 10. Quality bar

- pytest, 30+ tests, all offline.
- ruff clean (lint + format check).
- GitHub Actions: matrix Python 3.11 and 3.12; ruff, pytest, `make eval`.
- README for a non-technical creative director: what it does, a Mermaid diagram,
  how testing works, real numbers from the eval run, honest Limits.
- British English, no em dashes, no hype words (the repo's own brand-check
  word list is applied to the README in a test).
