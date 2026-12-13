# Scoring rubric

Four criteria. Automated checks score each from 0 to 1. The judge and human reviewers score
each from 1 to 5. To compare, automated scores map to 1 + 4 x score, rounded.

## On-brand

Does the released output follow Fernlow's brand rules and tone?

- Automated: the mean of two parts. (1) Rules: brand-check is re-run on everything the run
  released (concepts, brief, content matrix); 1 with no violations, minus 0.25 per violation,
  floor 0. Any of the case's forbidden terms in released output also counts as a violation.
  (2) Plain speaking: the share of sentences of 25 words or fewer.
- 5: reads like Fernlow, warm and plain, no rule broken. 3: no rule broken but generic or a
  little off in tone. 1: breaks a rule or sounds like another brand.

## Grounded in the knowledge base

Are claims and choices traceable to the knowledge files?

- Automated: the mean of six checks. Every output object has at least one citation; every
  citation points at a real file; every concept's proof point exists; every reason to believe
  is copied exactly from a proof point; the case's must-cite files are cited; each concept's
  copy shares words with the text of a file it cites.
- 5: every claim can be traced and nothing is invented. 3: mostly traceable, one loose claim.
  1: invented claims or citations that do not support the text.

## Useful

Could a creative team brief from this tomorrow?

- Automated: the mean of seven checks. All brief sections are filled; the content matrix
  messages are tailored (share of distinct messages across rows); the proposition is 20 words
  or fewer; the matrix covers all four segments; each segment has at least two formats; the
  synthetic test has a score and reasons for every concept and segment pair; the run ended
  with the expected status.
- 5: clear problem, single-minded proposition, actionable matrix. 3: complete but bland or
  repetitive. 1: missing sections or unusable.

## Distinct

Are the three concepts genuinely different routes?

- Automated: 1 minus the mean pairwise word overlap (Jaccard) between the three concepts'
  name, idea, line and visual.
- 5: three clearly different ideas. 3: different angles on one idea. 1: near duplicates.

## What these scores do not tell you

They do not tell you whether an idea is good, original or would work with real people. The
checks reward following the rules and being traceable, which a dull answer can do. That is
why the human review sheet exists.

The LLM judge sees the released concepts, brief and content matrix, plus the synthetic test
report (labelled synthetic), so it can judge the whole output.
