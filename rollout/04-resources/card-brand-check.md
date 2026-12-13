# Card: brand check

**Skill:** `skills/brand-check/SKILL.md`. **Rules:** `knowledge/brand/rules.yaml`. It never
uses a model, in either mode.

## The five things Fernlow can claim

| Proof point id | The claim, word for word |
|---|---|
| refill-plastic | Each refill pouch uses 80% less plastic than a standard 500ml bottle. |
| bottle-life | The aluminium bottle is tested to last at least five years of daily use. |
| plant-surfactants | Our surfactants are plant-derived. |
| refill-price | A refill costs less per wash than the bottle it replaces. |
| letterbox | Refill pouches fit through a standard UK letterbox. |

There is nothing else. No speed, no cleaning performance, no delivery, no shops, no offers.

## The seven rules it blocks

| Rule | Blocks |
|---|---|
| BR-01 | Hype words: "revolutionary", "game-changing", "ultimate", "unleash", "next-level" and others |
| BR-02 | "100% natural", "chemical-free", "eco-friendly", "zero waste", "planet-saving" |
| BR-03 | Guilt or fear: "toxic", "shame", "destroying the planet", "before it's too late" |
| BR-04 | Em dashes |
| BR-05 | Exclamation marks in headlines and campaign lines |
| BR-06 | American spelling from a list of 8 words ("color", "favorite", "organize" and others) |
| BR-07 | Any percentage other than 80% |

## Check your own copy

```bash
python rollout/tools/check_copy.py "Same clean, 80% less plastic per refill."
python rollout/tools/check_copy.py --headline "Keep the bottle. Refill the habit."
python rollout/tools/check_copy.py --file outputs/will/retailer-email.txt
```

PASS means no rule was broken. BLOCKED lists each rule. Add `--headline` for headlines,
because the exclamation mark rule only applies there.

## What it misses (all of these pass)

- "Lasts for years." A loose paraphrase of bottle-life.
- "Kinder to your skin." There is no proof point for it.
- "80% cheaper than supermarket brands." The number is allowed; the claim is not.
- "Nothing nasty, ever." This is "chemical-free" in other words.
- Lower-case proper nouns, broken sentences, clichés.

## What it blocks that is fine

"Do not say eco-friendly." and "No shame, no lectures." It cannot tell a prohibition from a
claim. Rewrite the line as a positive instruction, for example "Use only the five approved
claims."

## Common mistake

Reading PASS as "approved". It means "no mechanical fault found". A person still reads it.
