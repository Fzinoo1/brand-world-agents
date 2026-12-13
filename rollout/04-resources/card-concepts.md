# Card: concept agent

**Skill:** `skills/concept-development/SKILL.md`. **Reads:** the chosen trend, world.yaml,
tone of voice, visual rules, category insight.

## Use it for

Getting three routes on the table quickly so the team has something to react to. The
skill file says it plainly: "Use it to widen thinking, not to pick a winner."

## Command

Concepts are written inside a full run:

```bash
brandworld run --trend "Satisfying refill sounds as audio content" --out outputs/aisha
```

Read `concepts.md` in the run folder. You can say no at the approval prompt if you only
want the concepts.

## What comes back

Exactly three concepts: functional, emotional and cultural. Each has a name, an idea in
two sentences, a line, a visual cue, one proof point id and a Sources line. Every concept
passes the brand check before you see it.

## Offline versus live

| | Offline (training) | Live (real work) |
|---|---|---|
| Names | Always Cheaper by the wash, The bottle you keep, A year of refills | Written for the trend, for example The Pour, Kept on the Shelf, Pour Slowly |
| Distinct score (automated, 0 to 1) | 0.861 | 0.867 |
| Haiku judge, distinct (1 to 5) | 3.00 | 3.67 |
| Time | under a second | 75 to 120 seconds for the whole run |

## Check before you use it

- The `Proof point:` id must be one of five: refill-plastic, bottle-life, plant-surfactants,
  refill-price, letterbox.
- Read the line against the proof point. Live mode sometimes paraphrases loosely, for
  example "for years" for "at least five years". The gate does not catch that.
- The gate does not check capital letters, rhythm, originality or whether a line is a
  cliché.

## Common mistake

Sending a concept line to the studio as finished copy. It is the first draft of a line.
