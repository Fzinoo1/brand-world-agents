---
name: trend-scan
description: Turn a folder of trend notes into a ranked list of trends that fit the brand.
agent: trends
inputs: [trend_notes]
outputs: [trend_report]
---

# Trend scan

## When to use

At the start of a project, when there is a pile of trend notes and no agreed direction yet.
Use it again when new notes arrive. Do not use it to judge creative ideas.

## Inputs

- A folder of trend notes in Markdown with front matter (`id`, `title`, `momentum` 1 to 5,
  `signals`, `tags`).
- Optional seed trend text from the user, which is added as a note.
- The brand world and category insight from the knowledge base.

## Steps

1. Load every note. Treat the user's seed trend as an extra note with momentum 3.
2. For each note, retrieve the closest knowledge chunks with hybrid search.
3. Score brand fit (overlap with brand values and category insight), audience reach
   (how many segments the note's tags touch) and momentum.
4. Rank by a weighted total: 0.45 fit, 0.30 reach, 0.25 momentum.
5. Write a one-line implication for the brand for each trend.
6. Cite the knowledge files used for each trend.

## Output format

`TrendReport`: a ranked list of `Trend` objects, each with `id`, `title`, `summary`,
`implication`, `scores` (fit, reach, momentum, total) and `citations`.
