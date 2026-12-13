# Card: synthetic testing agent

**Skill:** `skills/synthetic-audience-test/SKILL.md`. **Reads:** the three concepts and the
four files in `knowledge/audiences/`. It never sees world.yaml.

## Use it for

A fast first read on which concept might suit which segment. It helps you decide which
routes deserve real research. That is all it is for.

## Command

It runs inside every `brandworld run`. Read `synthetic-test.md` in the run folder. The
averages also appear at the approval prompt:

```
Synthetic averages (SYNTHETIC - not real research): {"c1": 3.5, "c2": 3.25, "c3": 3.5}
```

## What comes back

A 3 by 4 table of scores from 1 to 5, an average per concept, a recommended concept, one
reason line per pair ("Shared themes", "Route fit", "Biggest risk") and three caveats.
Every file is headed "SYNTHETIC - not real research".

## What it can tell you

- Which segment's written needs and hooks a concept's wording speaks to most.
- The biggest risk each segment profile lists, next to each concept.

## What it cannot tell you

- What any real person thinks. Nobody was asked. The four segments were written for this
  project.
- Whether an idea is good. Offline, the score counts shared words: "bottle" and "brand"
  appear in almost every reason line.
- Which of two tied concepts is better. Ties go to the lower concept id, so c1 wins.

## Words you can use

> "A synthetic check, comparing our concept wording with written profiles of our four
> segments, suggests Cheaper by the wash speaks most directly to Sceptical Savers. It is
> not research."

Change the concept and segment names to match your run, and keep the rest word for word.

## Words you must never use

"Sceptical Savers scored it 5 out of 5." "Our audience testing shows..." "Respondents
preferred..."

## Common mistake

Pasting the table into a client deck without its heading. If the word SYNTHETIC is not on
the slide, the table does not go on the slide.
