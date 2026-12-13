---
name: concept-development
description: Produce three distinct campaign concepts from one trend and the brand world.
agent: concepts
inputs: [trend_report]
outputs: [concepts]
---

# Concept development

## When to use

When a trend has been chosen and the team needs a small set of routes to test. Use it to
widen thinking, not to pick a winner.

## Inputs

- The top-ranked trend (or a trend chosen by the user).
- Brand world, tone of voice and visual rules.
- Category insight.

## Steps

1. Read the trend and retrieve the most relevant brand and category chunks.
2. Write three concepts that take different angles: a functional route, an emotional
   route, and a cultural route.
3. For each concept give a name, the core idea in two sentences, a campaign line, a visual
   cue that follows the visual rules, and why it fits the brand.
4. Make each concept rest on at least one proof point. Never invent a claim.
5. Cite the knowledge files used.

## Output format

`ConceptSet` with exactly three `Concept` objects: `id`, `name`, `route`, `idea`, `line`,
`visual`, `proof_point`, `why_it_fits`, `citations`.
