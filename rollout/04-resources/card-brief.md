# Card: brief agent

**Skill:** `skills/brief-writer/SKILL.md`. **Reads:** the approved concept, the synthetic
test report, the four segments and the brand rules.

## Use it for

The first draft of a one-page creative brief and a content matrix, after a person has
approved a concept. The skill file says: "Not before: the brief commits the team."

## Commands

```bash
brandworld run --trend "Renters making small upgrades they can take with them" --out outputs/aisha   # stops for your yes
brandworld content-engine --out outputs/aisha              # brief from the survey panel (approves itself)
```

To pause and come back later, add `--thread-id renters-brief-01 --db outputs/aisha/runs.sqlite`.
Run the same command again to resume at the approval step.

## What comes back

`brief.md`, with Background, The problem, Who we are talking to, Insight, Single-minded
proposition (20 words or fewer), Reasons to believe, Tone, Mandatories, Deliverables, How
we will measure it, and Sources. `content-matrix.md` has one row per segment and format.

## Check before you use it (ten minutes, every time)

1. Each reason to believe matches a line under `proof_points` in world.yaml, word for word.
2. The insight exists in `knowledge/category/insights.md`, which is written for this project
   and is not market data.
3. Background and Problem read as sentences. If the brand check removed words, you will see
   gaps like "refills that cut plastic by".
4. Any mention of the synthetic test says "synthetic".
5. Offline, matrix messages repeat within a segment. Rewrite them before briefing the studio.

## When the brief was blocked

`trace.md` shows `brand-check on brief: BLOCKED (...)`, then a revision. In live mode this
usually means a "do not say" list in Mandatories, or "no shame" in Tone. The gate cannot
tell a prohibition from a claim. Read the revised Mandatories. Nothing went wrong.

## Common mistake

Using `--auto-approve` on real work. The approval stop is your review.
