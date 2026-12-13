---
name: brand-check
description: Check any text against Fernlow's brand rules and block output that breaks them.
agent: brand_check
inputs: [text]
outputs: [brand_check_result]
---

# Brand check

## When to use

Every time an agent produces text that could leave the building: concepts, briefs and
content matrices. It is a gate, not a suggestion.

## Inputs

- The text to check, with field names so violations can be located.
- `knowledge/brand/rules.yaml`.

## Steps

1. Look for banned terms (hype words, unprovable claims, guilt or fear framing).
2. Look for em dashes.
3. Look for exclamation marks in headlines and campaign lines.
4. Look for American spellings from the known list.
5. Check every percentage against the allowed proof point figures.
6. Return pass only if there are no violations.

## Output format

`BrandCheckResult`: `passed`, a list of `Violation` (rule id, field, found text, reason),
and `citations` pointing at the rules file.
