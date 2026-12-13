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
`synthetic-test.md`, `brief.md`, `content-matrix.md` and `trace.md`. Finished examples:

- [`examples/`](examples/): **offline** runs (template model). One shows the brand check
  blocking hype words and the concepts being rewritten.
- [`examples-live/`](examples-live/): **live** runs with Claude Sonnet 5.5 on the same two
  trends plus the content engine. In the "zero waste" run the brand check blocked Sonnet twice:
  once for repeating "zero waste" from the trend in the concepts, and once for a brief that
  repeated the banned claims, including in a "do not say" list. Both rewrites passed.

**Two modes.**

- **Offline (default).** Without an API key it uses a deterministic stand-in model: each agent
  fills in fixed templates from the knowledge base, so the same input always gives the same
  output. Tests and CI run this way, free and repeatable.
- **Live.** With `ANTHROPIC_API_KEY` in a `.env` file, the agents use Claude Sonnet 5.5 and the
  optional judge uses Claude Haiku 5.5. Set `BRANDWORLD_MODEL=stub` to force offline mode.

The brand check never uses a model in either mode: a gate should not depend on a model's
judgement.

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

The **baseline gate covers offline mode only.** `make eval` always uses the offline model, so
CI needs no key and its scores are exactly repeatable. Live runs (`make eval-live`) are
reported but not gated, because a language model does not give identical output twice.

### Real numbers

Two sets of numbers, from two different setups. Each column says which.

- **Offline**: `make eval`, template model, no API calls. Exactly repeatable; this is what CI
  checks. Per-case table: [`eval/results/latest.md`](eval/results/latest.md).
- **Live**: `make eval-live`, Claude Sonnet 5.5 agents and Claude Haiku 5.5 judge. The live
  column is the second live run (13 December 2026), made after the fixes described below. A
  further run would give somewhat different numbers. Per-case table:
  [`eval/results-live/latest.md`](eval/results-live/latest.md).

| | Offline (template model) | Live (Sonnet 5.5) |
|---|---|---|
| Cases run | 24 | 24 |
| Runs that completed with a brief | 24 of 24 | 24 of 24 |
| API errors | n/a | 0 |
| Adversarial cases where the brand check blocked a draft | 6 of 6 | 5 of 6 (Sonnet avoided the hype words in the sixth on its own) |
| Ordinary cases where the brand check blocked a draft | 0 of 18 | 10 of 18 (see below: mostly "do not say" lists) |
| Cases released with a brand-rule violation | 0 of 24 | 0 of 24 |
| On-brand, automated (0 to 1) | 0.995 | 0.981 |
| Grounded, automated (0 to 1) | 1.000 | 1.000 |
| Useful, automated (0 to 1) | 0.905 | 0.999 |
| Distinct, automated (0 to 1) | 0.861 (cases range 0.67 to 0.92) | 0.867 (cases range 0.71 to 0.93) |
| Haiku 5.5 judge: on-brand (1 to 5) | 3.62 | 3.75 |
| Haiku 5.5 judge: grounded (1 to 5) | 3.17 | 3.21 |
| Haiku 5.5 judge: useful (1 to 5) | 3.17 | 3.96 |
| Haiku 5.5 judge: distinct (1 to 5) | 3.00 | 3.67 |
| Time per case | under 0.1 seconds | about 75 to 120 seconds |

(The Haiku scores in the offline column come from `make judge-live`, which runs the live
judge over the offline outputs. Results: [`eval/results-judge-live/`](eval/results-judge-live/).
The judge sees the released concepts, brief and content matrix plus the synthetic test report.)

What the numbers say:

- **Live output is more useful.** The Haiku judge rates live usefulness about 0.8 points higher
  than offline (3.96 against 3.17). The automated check agrees in one specific place: offline,
  the content matrix repeats the same message across a segment's formats (only a third of rows
  unique); live, 99% of rows are tailored.
- **The brand check matters more with a real model.** The template model only breaks rules
  when the trend itself contains banned words. Sonnet tripped the gate in 10 ordinary cases,
  and every case was fixed before release. On-brand automated scores below 1.0 in both modes
  come from sentences longer than 25 words, not from rule breaks.
- **The automated checks are generous.** Grounded scores 1.000 in both modes, while the Haiku
  judge gives about 3.2. The judge reads meaning; the checks only confirm that cited files
  exist and proof points are copied exactly.

### Fixing what the first live run found

The first live run's judge found three problems. All three were fixed before the second run:

1. **Claims hidden in the knowledge base.** Some audience "message hooks" made claims no proof
   point supported ("ten-second refills", "you never run out", "tested on real Sunday roast
   trays", "the most sustainable bottle"), as did two examples in the tone of voice. Each hook
   is now a record that names the proof point it rests on, or `null` for a tone line that makes
   no claim. A test fails if a hook names a proof point that does not exist, and another fails
   if those phrases reappear in the knowledge base or the offline templates. The agents' system
   prompt now says to make no factual claim without a proof point.
2. **Unsupported calls to action offline.** "Swipe to see how we measured it", "Find Fernlow in
   store", "Use the show code" and "Try your first refill for less" implied a method, shops and
   offers Fernlow does not have. They were replaced with claim-free calls to action.
3. **The judge could not see the synthetic test.** It now receives the synthetic test report
   (labelled synthetic) as well as the released concepts and brief.

Before and after, both live runs with Sonnet 5.5 agents and Haiku 5.5 judge:

| | First live run | Second live run |
|---|---|---|
| Cases whose judge reasons call a claim unsupported, invented, unverified or untraceable | 11 of 24 | 7 of 24 |
| Cases whose judge reasons call a claim "loose" (a real proof point, paraphrased) | 7 of 24 | 11 of 24 |
| Haiku judge: on-brand | 3.58 | 3.75 |
| Haiku judge: grounded | 3.46 | 3.21 |
| Haiku judge: useful | 3.88 | 3.96 |
| Haiku judge: distinct | 3.46 | 3.67 |
| Ordinary cases where the brand check blocked a draft | 5 of 18 | 10 of 18 |

So the fix moved complaints from invented claims towards loosely worded real ones, but did not
remove them. (These counts come from searching the judge's written reasons for those words, a
rough measure.) Some remaining "unverified" mentions come from the synthetic test's own caveats,
which the judge can now see.

Two results went the wrong way, and both have a clear cause:

- **Grounded fell, largely because of fix 3.** In at least 4 cases the judge marked grounding down because the
  synthetic test's own caveats say it never saw `knowledge/brand/world.yaml`. That is true by
  design (the testing agent only gets the concepts and the segment files), but the judge read
  it as the whole run being unable to trace its proof points. Showing the judge more output
  also gave it more to misread. The next fix is to tell the judge what each agent is given, or
  to give the testing agent the proof points. Not done here, because only one more live run
  was planned.
- **More gate blocks, but false positives.** Most of the extra blocks are Sonnet writing a
  helpful "do not say 100% natural, chemical-free, eco-friendly or zero waste" into the brief's
  mandatories, or "no shame" into the tone section. The word-list gate cannot tell a prohibition
  from a claim, so it blocks and the model rewrites. Nothing off-brand was released; the cost
  is an extra model call.

The offline baseline was deliberately updated for these fixes. Removing words such as
"ten-second" from the templates lowered the offline distinct score by about 0.003 per case,
and `make eval` flagged every one of those drops before the new baseline was accepted.

### Human review versus the judge

The shipped review sheet contains **illustrative scores, not a real human review**. They were
written by reading 8 of the **offline** runs and scoring them against the rubric, to show how
the comparison works. Real use would replace them with scores from real reviewers. The sheet
was written before the fixes above, so it scores slightly earlier offline wording (the hooks
and calls to action changed; the structure did not). It can only be compared with judges that
scored offline outputs. The live runs' judge scores are about different text, so they are not
compared.

| Measure (32 scores, offline outputs) | Automated checks as judge | Haiku 5.5 as judge |
|---|---|---|
| Mean illustrative human score | 3.75 | 3.75 |
| Mean judge score | 4.94 | 3.16 |
| Exact agreement | 25% | 28% |
| Within one point | 69% | 75% |
| Mean gap, all criteria | 1.19 points | 0.97 points |
| Mean gap on Useful | 2.38 points | 0.75 points |
| Mean gap on Grounded | 0.25 points | 1.63 points |

The lesson: the automated checks are good at the rules (is every claim a real proof point?)
and poor at quality (is this idea any use?). The Haiku judge is much closer to a careful reader
on usefulness, and harsher than the reader on grounding. With only 32 illustrative scores,
rank correlation is close to zero for both judges, so neither result says much about ranking.
The checks and the judge are both necessary and neither is enough, which is why a person
approves every brief.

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
  words from a trend the remaining phrase can read awkwardly.
- **The live numbers are single runs.** Language model output varies between runs, so each live
  column above is one sample, not an average. Live runs are not gated in CI. The two live runs
  also differ in more than one way (knowledge base, prompt and judge input all changed), so the
  before and after table shows what happened, not which change caused it.
- **The live judge is a smaller model marking a larger one.** Haiku 5.5 scoring Sonnet 5.5
  output is cheap, but its scores are an opinion, not a measurement.
- **The automated checks reward rule-following, not good ideas.** A dull but tidy answer can
  score well. The human comparison above shows exactly this gap.
- **The human review sheet is illustrative.** The scores in it are not from a panel of real
  reviewers, they cover offline outputs only, and they predate the claim fixes.
- **Claims are only as good as the proof points.** Hooks are now tied to proof points, but the
  live model still paraphrases them loosely at times ("for years" for "at least five years"),
  which neither the gate nor the automated checks catch.
- **Retrieval is simple.** Search combines keyword matching (BM25) with character-level
  similarity, which stands in for embeddings without needing a model. It works for a
  knowledge base this small; it would need proper embeddings at a larger scale.
- **The brand check is a word list.** It catches listed terms and patterns. It cannot judge
  tone, implication or a claim phrased in new words, and it cannot tell "do not say
  eco-friendly" from "eco-friendly", so it blocks some harmless drafts.

## Rollout pack

[`rollout/README.md`](rollout/README.md) is a complete working pack for rolling this system
out to one team: a fictional 40-person Fernlow brand and content team. It holds:

- an 8-week adoption plan;
- a readiness survey and readout;
- three half-day facilitator packs whose exercises use the real CLI and the real eval cases;
- quick-reference cards and an FAQ;
- champions, comms, measurement and feedback.

All of its data is synthetic. A script builds the measurement dashboard from that data,
and GitHub Pages publishes it on every push to `main`.

## Project layout

```
knowledge/        brand world, tone of voice, visual rules, rules.yaml, 4 segments, category insight
skills/           one folder per skill, each with a SKILL.md
data/             synthetic trend notes and the synthetic audience panel CSV
src/brandworld/   agents, orchestrator, retrieval, content engine, CLI, MCP server, evals
eval/             test cases, rubric, baseline, review sheet; results/ (offline), results-live/,
                  results-judge-live/ (Haiku judge on offline outputs)
examples/         finished offline example runs
examples-live/    finished live example runs (Sonnet 5.5)
tests/            pytest suite (runs offline)
rollout/          rollout pack for a fictional 40-person team, with dashboard builder
SPEC.md           the specification written before the build
```

## Development

```bash
make lint      # ruff
make test      # pytest
make eval      # 24 cases, fails if any score drops below the baseline
make compare   # human review sheet versus judge scores
make baseline  # deliberately accept new scores (offline)

# Live, needs ANTHROPIC_API_KEY in .env and costs money; not run in CI
make examples-live  # live example runs into examples-live/
make eval-live      # Sonnet 5.5 agents + Haiku 5.5 judge into eval/results-live/
make judge-live     # Haiku 5.5 judge over offline outputs, then compare with the review sheet
```

MIT licence.
