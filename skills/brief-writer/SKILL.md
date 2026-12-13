---
name: brief-writer
description: Write a one-page creative brief and a content matrix for the chosen concept.
agent: brief
inputs: [concepts, test_report, approval]
outputs: [brief, content_matrix]
---

# Brief writer

## When to use

After a human has approved the recommended concept. Not before: the brief commits the team.

## Inputs

- The approved concept.
- The synthetic test report.
- Audience segments and brand rules.

## Steps

1. State the business problem and the audience insight in plain words.
2. Write one single-minded proposition of no more than 20 words.
3. List reasons to believe, using only proof points from the brand world.
4. Set tone and mandatories from the tone of voice and visual rules.
5. Build a content matrix: one row per segment and preferred format, with the message
   tailored to that segment's hook.
6. Cite the knowledge files used.

## Output format

`CreativeBrief`: `title`, `background`, `problem`, `audience`, `insight`, `proposition`,
`reasons_to_believe`, `tone`, `mandatories`, `deliverables`, `measures`, `citations`.
`ContentMatrix`: a list of rows with `segment_id`, `format`, `message`, `cta`.
