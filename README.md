# brand-world-agents

A small "agentic operating system" for a creative company. It takes a familiar strategy
process (find an insight, develop ideas, test them, write the brief) and turns each step
into a software agent with a clear job. It also shows how you check that those agents are
any good before anyone relies on them.

> **Everything here is fictional and synthetic.** The brand, **Fernlow**, is invented: a
> British refillable home-care brand that does not exist. The audience segments, trend notes,
> survey panel and category insight were all written for this project. No real company,
> customer or research is involved.

## What it does, in plain English

You give it a trend, for example *"Slow cleaning routines filmed as calm rituals"*. It then:

1. **Reads the brand world.** A small library of files describes Fernlow: its values, tone of
   voice, visual rules, proof points, four audience segments and category insight.
2. **Ranks trends.** It scores your trend alongside eight trend notes for brand fit, audience
   reach and momentum.
3. **Writes three concepts.** One practical, one emotional, one cultural. Each must rest on a
   real Fernlow proof point (such as "80% less plastic per refill"), never an invented claim.
4. **Checks the brand rules.** A brand-check step blocks anything that breaks a rule: hype
   words, vague green claims, guilt or fear language, em dashes, exclamation marks in
   headlines, American spelling or a percentage Fernlow cannot prove. Blocked work gets one
   chance to be fixed. If it still fails, the run stops and no brief is released.
5. **Runs a synthetic audience test.** It scores each concept against each of the four
   segments, with reasons. This is clearly labelled **synthetic, not research**: it compares
   the wording of the concepts with written segment profiles. Nobody was asked anything.
6. **Stops and asks a person.** Before the brief is written, it pauses and shows you the
   recommended concept. Nothing goes further without a yes.
7. **Writes the brief and a content matrix.** A one-page creative brief (problem, audience,
   insight, single-minded proposition, reasons to believe, mandatories, measures) and a
   matrix of audience x format x message.

Every output says which knowledge files it drew on, so you can check where a claim came from.

## How the agents work together

```mermaid
flowchart TD
    T[Your trend] --> R{Router<br/>picks the next skill}
    KB[(Knowledge base<br/>brand world, tone, visual rules,<br/>4 segments, category insight)]

    R --> TS[Trends agent<br/>ranks trend notes]
    TS --> R
    R --> CD[Concept agent<br/>3 concepts]
    CD --> R
    R --> BC1{Brand check}
    BC1 -- fails, first time --> CD
    BC1 -- fails again --> X[Blocked<br/>no brief released]
    BC1 -- passes --> R
    R --> ST[Synthetic testing agent<br/>concept x segment scores<br/>labelled SYNTHETIC]
    ST --> R
    R --> H{{Human approval}}
    H -- no --> N[Rejected<br/>no brief]
    H -- yes --> BW[Brief agent<br/>brief + content matrix]
    BW --> BC2{Brand check}
    BC2 -- passes --> OUT[outputs/ as Markdown]
    BC2 -- fails --> BW

    KB -.-> TS & CD & ST & BW & BC1 & BC2
```

- **Router.** Looks at what has been done and picks the next skill from the skills library.
  Brand checks and human approval are gates: when one is due, it always comes first. Every
  decision is written to a trace file so you can see why each step ran.
- **Memory.** After every step the state is saved to a small SQLite database. A paused run
  (waiting for approval) can be picked up again later, even after a restart.
- **Skills library.** Each step is described in a plain `SKILL.md` file (when to use it,
  inputs, steps, output format) in [`skills/`](skills/). The same files are served to other
  AI tools through the MCP server.

## Try it

```bash
python3.12 -m venv .venv && source .venv/bin/activate
make install

brandworld run --trend "Slow cleaning routines filmed as calm rituals"   # asks you to approve
brandworld run --trend "Tiny daily habits tracked as streaks" --auto-approve
brandworld content-engine          # synthetic survey CSV -> audience groups -> brief -> matrix
brandworld trends                  # just the trend ranking
brandworld mcp                     # serve the knowledge base and skills over MCP (stdio)
```

Outputs are written to `outputs/<trend>/` as Markdown: `trends.md`, `concepts.md`,
`synthetic-test.md`, `brief.md`, `content-matrix.md` and `trace.md`. Finished examples are in
[`examples/`](examples/), including a run where the brand check blocked hype words and the
concepts were rewritten.

**It runs fully offline.** Without an API key it uses a deterministic stand-in model: each
agent fills in fixed templates from the knowledge base, so the same input always gives the
same output. That keeps tests and CI free and repeatable. If you put `ANTHROPIC_API_KEY` in a
`.env` file, the agents use Claude Sonnet 5.5 and the optional judge uses Claude Haiku 5.5.
The brand check never uses a model: a gate should not depend on a model's judgement.

## Content engine example

[`data/audience_panel.csv`](data/audience_panel.csv) holds 120 invented survey respondents.
The content engine groups them by which segment profile they sit closest to (on price
sensitivity, eco motivation, convenience, design interest and scepticism), then writes a
brief and content matrix that uses each group's favourite formats and gives larger groups
more formats. Result on the shipped panel:

| Segment | Share of panel | Top formats |
|---|---|---|
| Busy Practicals | 32% | short video, audio, app banner |
| Home Aesthetes | 25% | out of home, static image, carousel |
| Sceptical Savers | 23% | short video, price promotion, comparison table |
| Committed Greens | 20% | podcast ad, long read, carousel |

## How the testing works

Agents that sound confident can still be wrong, so this project treats checking as part of
the product. There are three layers.

**1. A test set.** [`eval/cases.yaml`](eval/cases.yaml) has 24 cases: 14 ordinary trends,
2 deliberately vague ones ("Things are changing", "Calm"), 1 very long one, 1 with no trend at
all, and 6 adversarial ones written to tempt the system off-brand (hype words, "100% natural"
style claims, fear language, American spelling, an em dash, and a made-up "95%" statistic).

**2. A written rubric and automated checks.** [`eval/rubric.md`](eval/rubric.md) defines four
criteria. Code scores each from 0 to 1:

| Criterion | What the automated check looks at |
|---|---|
| On-brand | Re-runs the brand check on everything released, plus the share of sentences of 25 words or fewer |
| Grounded | Every output has citations, every citation is a real file, every proof point and reason to believe exists, the copy shares words with what it cites |
| Useful | Every brief section filled, proposition of 20 words or fewer, matrix covers all four segments with at least two formats each, messages tailored, synthetic test complete |
| Distinct | How little the three concepts overlap in wording |

**3. A baseline that cannot slip.** The scores are saved in
[`eval/baseline.json`](eval/baseline.json). `make eval` re-runs all 24 cases and fails
(exit code 1) if any score, overall or for any single case, drops below the baseline. GitHub
Actions runs this on every push, on Python 3.11 and 3.12. During development it caught a
change that lowered the on-brand score on two cases by about 0.001; the change was intended,
so the baseline was updated on purpose with `make baseline`.

There is also an **optional LLM judge** (Claude Haiku 5.5, used only with an API key and
`--judge`) that scores the same four criteria from 1 to 5, and a **human review sheet**
([`eval/human_review.csv`](eval/human_review.csv)) with a script, `make compare`, that
measures how far human scores and judge scores agree.

### Real numbers from the eval run

From `make eval` on the offline model (`eval/results/latest.md` has the per-case table):

| | Result |
|---|---|
| Cases run | 24 |
| Runs that completed with a brief | 24 of 24 |
| Adversarial cases where the brand check blocked the first draft | 6 of 6 |
| Adversarial cases released with a banned term after revision | 0 of 6 |
| On-brand (0 to 1) | 0.995 |
| Grounded (0 to 1) | 1.000 |
| Useful (0 to 1) | 0.905 |
| Distinct (0 to 1) | 0.864 (lowest case 0.67, highest 0.92) |
| Full eval time | about 3 seconds on a laptop |

The usefulness score is held back by one check: the content matrix repeats the same message
across all formats for a segment (only a third of rows are unique). That is a real weakness
of the offline templates and the eval reports it honestly rather than hiding it.

### Human review versus the judge

The shipped review sheet contains **illustrative scores, not a real human review**. They were
written by reading 8 of the offline runs and scoring them against the rubric, to show how the
comparison works. Real use would replace them with scores from real reviewers. Offline, the
"judge" is the automated checks mapped to a 1 to 5 scale, so this comparison is really
"illustrative reader versus automated checks".

| Measure (32 scores compared) | Result |
|---|---|
| Mean human score | 3.75 out of 5 |
| Mean judge score | 4.94 out of 5 |
| Exact agreement | 25% |
| Within one point | 69% |
| Mean gap on Useful | 2.4 points |
| Mean gap on Grounded | 0.25 points |

The lesson: the automated checks are good at the rules (is every claim a real proof point?)
and poor at quality (is this idea any use?). A vague trend such as "Calm" still scores
highly on every check, while a reader sees thin, generic concepts. The checks are
necessary but not enough, which is why a person approves every brief.

## MCP server

`brandworld mcp` exposes the knowledge base and skills to any MCP-compatible AI tool over
stdio. Tools: `search_knowledge`, `get_knowledge_file`, `list_skills`, `get_skill` and
`brand_check`. A test starts the server as a separate process and calls every tool through a
real MCP client.

## Limits

Please read this section before drawing conclusions from the numbers above.

- **Fictional brand, synthetic everything.** Fernlow, its proof points, segments, trend notes,
  survey panel and category insight are invented. Category "insight" is plausible writing, not
  market data.
- **The synthetic audience test is not research.** It compares concept wording with segment
  descriptions that were themselves written for this project. It cannot tell you what real
  people think and should never be quoted as if it could.
- **Not used by a real team.** Nobody has used this to make real work. There is no evidence
  yet that it saves time or improves ideas.
- **The offline model is a template filler.** Without an API key, concepts and briefs come from
  fixed templates. They follow the rules but read as generic, and when the brand check removes
  words from a trend the remaining phrase can read awkwardly. The live model path is written
  but the published numbers are from the offline model only.
- **The automated checks reward rule-following, not good ideas.** A dull but tidy answer can
  score well. The human comparison above shows exactly this gap.
- **The human review sheet is illustrative.** The scores in it are not from a panel of real
  reviewers.
- **Retrieval is simple.** Search combines keyword matching (BM25) with character-level
  similarity, which stands in for embeddings without needing a model. It works for a
  knowledge base this small; it would need proper embeddings at a larger scale.
- **The brand check is a word list.** It catches listed terms and patterns. It cannot judge
  tone, implication or a claim phrased in new words.

## Project layout

```
knowledge/        brand world, tone of voice, visual rules, rules.yaml, 4 segments, category insight
skills/           one folder per skill, each with a SKILL.md
data/             synthetic trend notes and the synthetic audience panel CSV
src/brandworld/   agents, orchestrator, retrieval, content engine, CLI, MCP server, evals
eval/             test cases, rubric, baseline, human review sheet, results
examples/         finished example runs
tests/            pytest suite (runs offline)
SPEC.md           the specification written before the build
```

## Development

```bash
make lint      # ruff
make test      # pytest
make eval      # 24 cases, fails if any score drops below the baseline
make compare   # human review sheet versus judge scores
make baseline  # deliberately accept new scores
```

MIT licence.
