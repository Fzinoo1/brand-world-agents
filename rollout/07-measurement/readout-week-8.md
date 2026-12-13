# Week-8 readout

Synthetic data: every figure here comes from the invented dataset in [`data/`](data/),
built by [`generate_data.py`](generate_data.py).

For Helen, Week 8, Friday. Copied to Priya, Tom, Grace and Daniel. The dashboard, rebuilt
from the same CSV files on every push, is on the repo's GitHub Pages site.

## In one paragraph

Thirty-one of 40 people ran the system in week 8, and 99 briefs were released through it
in weeks 5 to 8, each approved by a person at the prompt. Average confidence that "I could
use this on a live job without help" rose from 2.55 to 3.83 out of 5. Five of the seven
targets set in Week 0 were met. Two were missed:

- Creative ended at 58% weekly active, one person short of the 60% target.
- One synthetic test result left the team described as research.

Use dipped sharply in week 5, and about half of that dip is how I count. I recommend
carrying on with this team, with three changes, before anyone offers it to another team.

## Against the Week 0 targets

| Measure | Target | Result | |
|---|---|---|---|
| Attended a half-day session | 38 of 40 | 40 of 40 | Met |
| Weekly active in week 8 | 28 of 40 | 31 of 40 | Met |
| Every sub-team at 60% or more in week 8 | 60% each | Strategy 93% (13 of 14), production 88% (7 of 8), accounts 67% (4 of 6), creative 58% (7 of 12) | Missed in creative |
| Briefs released, weeks 5 to 8 | 80 | 99 | Met |
| Released briefs approved by a named person; no claim without a proof point in spot-checks | All | All 99 approved at the prompt. 20 spot-checked: none had a claim with no proof point, but 4 had a loose paraphrase that needed fixing | Met, with a caveat |
| Synthetic test quoted as research outside the team | None | 1 | Missed |
| Confidence 4 or 5 | 24 of 40 | 28 of 40 (8 in Week 0, 19 in Week 4) | Met |

The four loose paraphrases were "for years" (twice), "cheaper over time" and "plastic-light".
The repo README names exactly this limitation: neither the gate nor the automated checks
catch a real proof point reworded. Each was fixed by the person who ran it, after my note.

The synthetic test incident happened in week 6. A slide in an account deck to a retail
partner said a concept was "tested with Sceptical Savers". I found it in my spot-check
after it had been sent. Lucy and the account manager sent a correction the same day. It
is the reason for recommendation 3.

## The week-5 dip

| | Week 4 | Week 5 | Week 6 | Week 8 |
|---|---|---|---|---|
| People with at least one run | 31 | 18 | 30 | 31 |
| ...counting live work only, not session exercises | 19 | 18 | 30 | 31 |
| Live runs | 29 | 23 | 52 | 55 |
| Brand-check blocks per live run | 0.69 | 0.78 | 0.63 | 0.69 |

**About half of the dip is how I count.** Week 4 includes cohort C's session, where 12 people
each did four offline exercises. Count only live work, and week 5 (18 people) is level with
week 4 (19). The real problem is that week 5 should have been the first full week for all
40 people in live mode. It reached 18.

**The other half has three causes, and I knew about two of them in advance:**

1. **Spring campaign sign-off fell in week 5.** I told the team in the week-4 update not to
   put a sign-off brief through the system for the first time that week. They didn't. Of
   the 14 people in cohort C, trained the week before, only 7 ran anything in week 5.
2. **False-positive blocks were at their highest:** 18 blocks in 23 runs. Eleven messages
   in the champions channel that week said the system was broken. In each case, `trace.md`
   showed a brief blocked for a "do not say" list or "no shame" in Tone, then a rewrite
   that passed. Nothing was broken. But a block in the first week of real use looks like
   an error, and two people told me they gave up on the run.
3. **Session-week momentum ran out.** Expected after any training, and the reason the plan
   has check-ins in week 5.

**What I did:**

- **Week 5, Friday:** a half-page note, "A block is not a crash", to the whole team. It
  shows the real trace lines from that week and explains how to read them. It is now
  question 6 of the FAQ.
- **Week 6:** check-ins with all 22 people who had not run anything in week 5.

Week 6 recovered to 30 people and 52 live runs, and it has held since.

## The lagging sub-team: creative

Creative was the lowest sub-team in every week from week 4, as the readiness survey
predicted: 11 of 12 rated Terminal comfort 1 or 2, and 8 named authorship as their main
worry. Weekly active went 6, 4, 7, 7, 7 across weeks 4 to 8. Confidence moved least of
any sub-team: 2.08 in Week 0, 2.58 in Week 4, 2.92 in Week 8. Five of 12 now answer 4 or 5.

**What I did in week 6:**

- **Creative clinic, Week 6, Wednesday, 90 minutes.** Nine came: Tom, Rhys, Ben, Maya,
  Dev, Isla, Jordan, Sofia, Kieran. No full runs. We worked only on copy each person
  brought, with `check_copy.py` and the five proof points. Rhys presented his checklist
  of things the gate misses. He wrote it after session B, and it is now part of the brand
  check card.
- **Pairing.** Nadia paired with the designers and Chloe with the copywriters, one session
  each, using each person's own job.
- **Stopped pushing full runs.** For most of creative, the useful tool is the copy check,
  not the brief writer, and I said so.

**Did it work?** Partly. Six of the nine clinic attendees ran something in weeks 7 or 8,
and the sub-team held at 7 of 12 for three weeks. It did not reach 60%. There is also a
measurement problem I should have seen earlier: `check_copy.py` writes no trace, so the
data cannot see creative's most common use. Nadia and Chloe both think the real figure is
higher. I can't show that, so I'm not claiming it. Change request 1 fixes it.

## Three recommendations

1. **Keep going with this team for another eight weeks, measured the same way.** Keep the
   approval stop, the weekly spot-check of five briefs, and the "Checked by" line at the
   top of every brief. 99 briefs is enough to show people will use it. It is not yet
   evidence that it saves time or improves ideas. Next round, I will time ten briefs with
   and without the system, chosen by Priya, not by me.
2. **Ask the product owner for the changes in
   [`../08-feedback/change-requests.md`](../08-feedback/change-requests.md) before anyone
   offers it to another team.** The first three matter most:
   - a built-in copy check that is logged;
   - a way for the gate to tell a prohibition from a claim, which caused most of the
     week-5 noise;
   - recording who ran each job, so I can stop relying on a folder convention.

   None of the three needs a model.
3. **Make the synthetic test harder to misquote.** The one incident happened with the
   label on the page; people copy the number and leave the heading. The approval prompt
   already says "SYNTHETIC - not real research" next to the averages. The table in
   `synthetic-test.md` carries it only in the heading. I am asking for it in every table
   row, so a pasted table always carries the label. Until then, any client deck that mentions audience fit goes to a
   champion before it is sent.
