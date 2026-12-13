# Themes from the interviews and champion forms

Synthetic data: drawn from the invented interviews in [`interviews.md`](interviews.md) and
the champion feedback forms.

Five themes came up in at least three of the eight interviews, and again in the champion
forms. Each one is tied to something in the repo, and each leads to a change request.

## 1. "Blocked" is read as "broken", and "passed" is read as "approved"

**Raised by:** Aisha, Rhys, Will, Owen; all six champion forms.

People misread the gate in both directions:

- A block on a harmless "do not say" list looks like an error. This caused most of the
  week-5 noise.
- A PASS on "80% cheaper than supermarket brands" or "Lasts for years" looks like
  approval.

Both come from the same fact: the brand check is a word list
(`src/brandworld/agents/brand_check.py`, `check_text`). The repo README says it "cannot tell
'do not say eco-friendly' from 'eco-friendly'" and cannot judge "a claim phrased in new
words".

**Leads to:** change requests 2, 5 and 6.

## 2. The fix can be worse than the fault

**Raised by:** Rhys, Owen; exercises A3, B2 and C2 in every cohort.

When the gate blocks a trend's own words, the offline revise step deletes them and leaves
a broken sentence:

- "refills that cut plastic by"
- "cleaning that will your home"
- "The trend 'cleaning' gives us a timely way in."

This is `sanitise` in `brand_check.py`, used by `concepts.revise` and `brief.revise`.

**Leads to:** change request 6.

## 3. Nothing records who did what

**Raised by:** Daniel, Grace; my own measurement.

`trace.md` records status, model and thread id, and nothing about the person
(`render.py`, `write_outputs`). The `content-engine` path approves its own concept
(`content_engine.py`, `auto_approve=True`), so there is no human step to record anyway.
`check_copy.py` writes no trace at all, so creative's most common use is invisible in the
data.

**Leads to:** change requests 1, 3 and 4.

## 4. The synthetic test is labelled, but the label doesn't travel

**Raised by:** Aisha, Daniel; the week-6 incident.

The heading says "SYNTHETIC - not real research". The table rows don't. People copy rows.
The testing agent also never sees `knowledge/brand/world.yaml`, so it scores the appeal of
claims it cannot check. The README names giving it the proof points as the next fix.

**Leads to:** change requests 7 and 8.

## 5. The knowledge base is the ceiling

**Raised by:** Hannah, Owen, Ben.

- **The 80% has no method note.** The system cannot answer the "Proof, not promises"
  trend, which has the highest momentum of the eight notes.
- **Fit scores depend on vocabulary.** Neighbourhood swaps scores 0.00 because our brand
  files never use the word "community", and nobody can see that from the output.
- **Visual rules are text only.** The visual rules are text the agents quote; nothing can
  check a layout against them.

**Leads to:** change requests 9 and 10. The visual point is out of scope and noted as
such.

## What did not come up

Nobody asked for more agents or more output. Nobody said the live runs were too slow to
use. Several said the opposite: start a run and get on with something else. Nobody
reported a released brief that broke a brand rule.
