# Adoption plan: 8 weeks, 40 people

Synthetic data: every figure about the Fernlow team in this file is invented.

Owner: me, adoption lead. Sponsor: Helen, Head of Brand. Last updated: Week 0, Friday,
after the readiness readout. The barrier changes in this plan come from
[`02-readiness/readout.md`](02-readiness/readout.md).

## What we are adopting, and what we are not claiming

The team will use brand-world-agents for four jobs they already do by hand:

- ranking trend notes;
- getting three concept routes on the table;
- writing the first draft of a creative brief and content matrix;
- checking copy against the brand rules.

The system cites the knowledge file behind every claim. It blocks anything that breaks
`knowledge/brand/rules.yaml`, and it stops for a person's approval before it writes a brief.

I am not claiming it saves time or improves ideas. The repo README says plainly that
nobody has used it on real work yet. Finding out is the point of these eight weeks. I am
also not claiming the synthetic audience test is research. It compares the wording of a
concept with four written segment profiles. Nobody is asked anything.

## Working rules for the whole rollout

1. **Training runs offline** (`BRANDWORLD_MODEL=stub`). Every result is the same on every
   machine, it is free, and a run takes under a second. People can compare screens and I
   can print the expected output in advance.
2. **Live mode for real work starts the day after your session.** Live mode means Claude
   Sonnet 5.5 agents, taking 75 to 120 seconds a run. The team API key sits in the shared
   vault entry Grace owns. Liam puts it into each person's `.env` during the session.
   Nobody else handles the key.
3. **One folder per person:** `--out outputs/` followed by your first name in lower case, as in `--out outputs/aisha`. The system does not record who
   ran a job, so this is how I count use. See
   [`07-measurement/count_traces.py`](07-measurement/count_traces.py).
4. **Never use `--auto-approve` on real work.** The approval stop is the human review we
   are training people to do.
5. **No client material in live mode** that the FAQ rules out: retailer data, unreleased
   plans, personal data. See [`04-resources/faq.md`](04-resources/faq.md), questions 2 and 3.

## Week by week

### Week 0: readiness

| Day | What | Who |
|---|---|---|
| Monday | Helen sends the launch email ([`06-comms/launch-email.md`](06-comms/launch-email.md)); survey opens | Helen, all 40 |
| Tuesday | My note to the four leads ([`06-comms/note-to-leads.md`](06-comms/note-to-leads.md)) | Priya, Tom, Grace, Daniel |
| Thursday | Survey closes (40 of 40 responded) | |
| Friday | Readiness readout to Helen and the leads; pilot invitations go out | me |

### Week 1: pilot with six people

The pilot is Sam and Aisha from strategy, Nadia and Lewis from creative, Liam from
production and Lucy from accounts.

All six scored 4 or 5 on readiness and use AI tools at least weekly. Together they cover
every sub-team, so each cohort session has someone at the tables who has done the
exercises before. Rhys was not invited to the pilot. I want his objection heard in front
of his own sub-team, not managed out of sight. He has the creative session draft to
review instead.

| Day | What |
|---|---|
| Monday | Half-day pilot session: all four exercises from session A, plus the block exercises from sessions B and C. I time every exercise |
| Tuesday to Thursday | Each person takes one real job through the system in live mode, with me on call. 15-minute stand-up at 9:30 |
| Thursday | Lewis finds that "Refills that cut plastic by 95%" comes out of the gate as "refills that cut plastic by". This becomes exercise A3 |
| Friday | Pilot retro (45 minutes): what to cut, what confused people, which exercises run long. First Friday report to Helen |

What the pilot changed:

- Exercise 2 in every session went from 25 to 35 minutes. Checking sources takes longer
  than running the command.
- I wrote [`03-sessions/setup.md`](03-sessions/setup.md). Two of the six lost 20 minutes
  to a Python version problem.
- Rhys's objection moved into the creative session properly.
- The pilot story is in [`05-champions/pilot-story.md`](05-champions/pilot-story.md).

### Weeks 2 to 4: three cohorts

| Cohort | When | Who | Why this grouping |
|---|---|---|---|
| A, strategy | Week 2, Tuesday, 9:30 to 13:00 | All 14 of strategy and planning, with Priya. Sam and Aisha are table helpers | Strategy produces the trend rankings and briefs, so they go first. By the time creative are trained, briefs from the system are already reaching them |
| B, creative | Week 3, Wednesday, 9:30 to 13:00 | All 12 of creative, with Tom and Rhys. Nadia and Lewis are table helpers | A separate room, because their questions are about authorship and tone, not process. They see briefs written by cohort A in their own exercises |
| C, production and accounts | Week 4, Tuesday, 9:30 to 13:00 | All 8 of production and all 6 of accounts, with Grace and Daniel. Liam and Lucy are table helpers | These two sub-teams hand work to each other every day: matrices become schedules and briefs become client emails. They share the same worries about confidentiality and what leaves the building |

Each session is 12 or 14 people at three tables of four or five, with a pilot member at
two of the tables. The run sheets are in [`03-sessions/`](03-sessions/). Each session ends
with everyone writing down one real job they will run through the system that week. I
follow up on that job by name in the next week.

The week-4 update goes to the whole team on Week 4, Friday
([`06-comms/week-4-update.md`](06-comms/week-4-update.md)).

### Weeks 5 to 8: embedding

| Week | What happens |
|---|---|
| 5 | Everyone is in live mode. Champions hold office hours (Tuesday and Thursday, 14:00 to 14:30). I check in for 15 minutes with anyone who has not run a job since their session |
| 6 | Creative clinic, Week 6, Wednesday, 90 minutes (see the week-8 readout for why). Champions pair with the creatives who have gone quiet. First champions' meeting |
| 7 | Second round of check-ins for anyone still inactive. I spot-check 5 released briefs against the knowledge files, as I do every week from week 5 |
| 8 | Confidence survey. Interviews with 8 people ([`08-feedback/`](08-feedback/)). Week-8 readout to Helen on Week 8, Friday ([`07-measurement/readout-week-8.md`](07-measurement/readout-week-8.md)) |

## Success measures and targets

I set these targets in Week 0, before seeing any usage, and I report against them as
they stand.

| Measure | How I get it | Target by week 8 |
|---|---|---|
| Attended a half-day session | Sign-in sheet | 38 of 40 |
| Weekly active: at least one run in the week | `count_traces.py` on `outputs/` | 28 of 40 in week 8 |
| Every sub-team weekly active | As above, by sub-team | 60% or more of each sub-team in week 8 |
| Briefs released through the system, weeks 5 to 8 | trace.md with status complete | 80 |
| Released briefs checked by a named person | Approval in the trace plus my weekly spot-check of 5 | Every brief approved by a person; no claim in a spot-checked brief without a proof point |
| Synthetic test quoted as research outside the team | Spot-check of decks going to clients | None |
| Confidence of 4 or 5 that "I could use the system on a live job without help" | Survey in weeks 0, 4 and 8 | 24 of 40 |

## Risks

| Risk | Where it comes from | What I do about it |
|---|---|---|
| People read the offline templates as the system's quality and write it off | Offline concepts carry the same three names for every trend ("Cheaper by the wash", "The bottle you keep", "A year of refills") | Say so in the first five minutes of every session and show the live examples next to them |
| People trust "passed" too much | The gate is a word list: "Lasts for years" and "Kinder to your skin" both pass | Each session has a block exercise and a "what the gate misses" exercise |
| False-positive blocks look like the system is broken | In the live eval, 10 of 18 ordinary cases were blocked, mostly for "do not say" lists | An FAQ entry, a card section, a change request, and champions primed to answer this |
| Client material goes into live mode | Anything typed into `--trend` is sent to the model provider | Written rules, exercise C4, Daniel signs off the list of what may go in |
| The synthetic test gets quoted as research | Its table looks like research results | Exercise A4, a card, an FAQ entry, a spot-check of client decks |
| The command line puts people off | Survey: creative and accounts rate Terminal comfort lowest | Setup done before the session, a pilot member at each table, `check_copy.py` |
| Live runs are slow | 75 to 120 seconds each | Training offline; card advice to start a run and get on with something else |
| The sceptic's view spreads unanswered | Rhys is respected in creative | A public, honest hearing in session B and a written reply |

## What I send Helen every Friday

The report is five lines in a message, plus a link to the dashboard. The format never
changes, so she can compare weeks:

1. **Active this week:** number of people with a run, by sub-team, and the change on last week.
2. **Released:** briefs released, and brand-check blocks with what they were for.
3. **Went wrong:** one thing that went wrong and what I did about it.
4. **Next week:** what happens and who is involved.
5. **Need from you:** one decision or nudge, or "nothing this week".

For example, on Week 5, Friday:

> 1. 18 people ran it, down from 31 (strategy 7, creative 4, production 4, accounts 3).
> 2. 11 briefs released. 18 blocks in 23 runs, most of them on "do not say" lists in brief mandatories.
> 3. 11 messages in the champions channel this week said it was broken. It was not: those were blocks followed by a rewrite. I sent the "a block is not a crash" note today.
> 4. Creative clinic, Week 6, Wednesday. Chloe and Nadia pair with Ben, Dev, Isla, Jordan and Sofia.
> 5. Please mention the clinic at Monday's team meeting, and say you would rather see a blocked run than a released mistake.
