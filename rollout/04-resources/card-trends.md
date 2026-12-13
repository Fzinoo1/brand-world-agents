# Card: trends agent

**Skill:** `skills/trend-scan/SKILL.md`. **Reads:** the 8 notes in `data/trend_notes/`, plus
`knowledge/brand/world.yaml` and `knowledge/category/insights.md`.

## Use it for

Ranking a pile of trend notes at the start of a job, or again when new notes arrive.
Do not use it to judge a creative idea.

## Commands

```bash
brandworld trends                                    # rank the 8 notes
brandworld trends --trend "Dads sharing weeknight cleaning routines"   # add your own trend
brandworld trends --notes data/trend_notes           # the default folder; point it at a new one when notes arrive
```

Your own trend is scored as an extra note with momentum 3.

## What comes back

A table of Rank, Trend, Fit, Reach, Momentum and Total, then one section per trend with an
implication for Fernlow and a Sources line. Offline, the top of the table is always
"Worktop display, 0.90".

## How the scores work

| Score | Weight | What it actually measures |
|---|---|---|
| Fit | 0.45 | Share of the note's title and tag words found in world.yaml or insights.md |
| Reach | 0.30 | Share of the 4 segments whose profile shares any word with the note |
| Momentum | 0.25 | The `momentum:` number in the note's front matter, divided by 5. A person typed it |

## Check before you use it

- Open the note's file and read it. Every note says `note: Synthetic trend note`.
- If a trend you believe in scores 0.00 on fit, check its tags. "Neighbourhood swaps"
  scores 0.00 because "community", "local" and "sharing" never appear in our brand files.
- The ranking is a sorting aid, not a forecast.

## Common mistake

Quoting Total in a deck as if it measured the trend. It measures word overlap with our
own files, plus a number someone typed.
