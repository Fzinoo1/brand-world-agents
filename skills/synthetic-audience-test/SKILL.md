---
name: synthetic-audience-test
description: Score each concept against each synthetic audience segment, with reasons.
agent: synthetic_testing
inputs: [concepts]
outputs: [test_report]
---

# Synthetic audience test

## When to use

To get a fast, cheap first read on which concept might suit which audience, before spending
money on real research. The result is synthetic. It is not research and must never be
presented as what real people think.

## Inputs

- Three concepts.
- The four audience segment files.

## Steps

1. For each concept and segment pair, compare the concept's words with the segment's needs,
   motivations, barriers and message hooks.
2. Score appeal from 1 to 5. Name the strongest match and the biggest risk as reasons.
3. Average across segments and pick a recommended concept.
4. Label every output "SYNTHETIC - not real research".

## Output format

`SyntheticTestReport`: `label`, a list of `SegmentScore` (concept id, segment id, score,
reasons), per-concept averages, `recommended_concept_id`, `caveats`, `citations`.
