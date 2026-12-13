# Session C: production, project management and accounts

Synthetic data: figures about the Fernlow team in this file are invented; every command output is real.

**When:** Week 4, Tuesday, 9:30 to 13:00. Five of the eight in production needed two
weeks' notice of a half day, so this cohort goes last. **Room:** the large project room,
three tables.
**Who:** all 8 of production and all 6 of accounts. Grace and Daniel open together. Liam
and Lucy, from the pilot, help at tables 1 and 2. I help at table 3.

| Table | People |
|---|---|
| 1 | Liam (helper), Femi, Holly, Will, Jess |
| 2 | Lucy (helper), Ethan, Adam, Tariq, Emma |
| 3 | Grace, Daniel, Amara, Rosie |

Every table mixes production and accounts, because the hand-offs between them are what
this session is about.

**What people leave with:** a content matrix they can turn into a schedule, confidence to
say no at the approval stop, a way to pick up a paused run, and a habit of checking client
copy before it leaves the building. They also leave with the signed-off list of what may
and may not go into live mode.

**Commands in this pack** use Will's folder, `outputs/will`. Everyone types their own
first name in lower case instead.

## Run sheet

| Time | Minutes | What happens | What I say (in short) |
|---|---|---|---|
| 9:30 | 10 | Grace and Daniel open | Daniel answers his own survey question on the record: where what we type goes |
| 9:40 | 15 | What it is, and what leaves the machine | Script 1 |
| 9:55 | 10 | Ten-second check | [`setup.md`](setup.md) |
| 10:05 | 30 | Exercise C1: survey panel to content matrix | Script 2 |
| 10:35 | 30 | Exercise C2: catch the block | Script 3 |
| 11:05 | 15 | Break | |
| 11:20 | 35 | Exercise C3: the approval stop, saying no, and resuming | Script 4 |
| 11:55 | 35 | Exercise C4: check client copy before it leaves the building | Script 5 |
| 12:30 | 20 | Live mode rules, the key, your job this week | Script 6 |
| 12:50 | 10 | Confidence question, close | |
| 13:00 | | End | |

## What I say

**Script 1 (9:40).** "Twelve of you named client confidentiality as your biggest worry, so
I'll start there. In offline mode, which we use today, nothing leaves this laptop. In live
mode, which you start tomorrow, the text you type after `--trend` is sent to the model
provider, along with passages from our own knowledge base. Our knowledge base is the
fictional Fernlow brand files, so that part is fine. What matters is what you type.
Daniel and Grace have signed off the list: no retailer sales data, no unreleased campaign
details, no names or contact details of anyone. Trends and our own brand language are
fine. `content-engine` is different. It groups the survey panel on your machine and sends
only the segment shares and formats onward."

**Script 2 (10:05).** "Production's version of a brief is a list of things to make. This
exercise gets you that list and asks the question you always ask: is the number behind it
real?"

**Script 3 (10:35).** "Imagine this run was the draft of an email to a retail partner. Read
what the gate caught. Then read what it would have sent."

**Script 4 (11:20).** "The approval stop is the most important line in this system, and it
is the one people skip. In this exercise you say no first, then pause a run and come back
to it."

**Script 5 (11:55).** "Will told me he sends copy to retailers every week and isn't sure
what the brand check covers. This is that copy. You'll check it with one command, and then
read it yourself."

**Script 6 (12:30).** "From tomorrow you're live. Liam is putting the team key in your
`.env` now. Don't copy it anywhere else. Runs take one to two minutes. Use
`--out outputs/` and your first name, like Will's `outputs/will`, never `--auto-approve`, and if a run is blocked, read
`trace.md` before you message anyone. Write down one real job for this week."

---

## Exercise C1: from survey panel to content matrix

**Task you already do:** turning a brief into a list of deliverables per audience.
**Time:** 30 minutes, in pairs, one from production and one from accounts.

**Command:**

```bash
brandworld content-engine --out outputs/will
```

**Expected output:**

```
# Audience grouping (synthetic panel)

120 synthetic respondents grouped by nearest segment centroid. No real people.

| Segment | Share | Price | Eco | Convenience | Design | Scepticism | Top formats |
|---|---|---|---|---|---|---|---|
| Busy Practicals | 32% | 2.74 | 2.08 | 4.71 | 1.89 | 2.92 | short video, audio, app banner |
| Home Aesthetes | 25% | 1.9 | 2.77 | 3.1 | 4.83 | 2.2 | out of home, static image, carousel |
| Sceptical Savers | 23% | 4.86 | 1.18 | 3.11 | 1.25 | 4.75 | short video, price promotion, comparison table |
| Committed Greens | 20% | 2.12 | 4.83 | 1.83 | 3.0 | 1.96 | podcast ad, long read, carousel |

Status: complete. Outputs written to outputs/will/content-engine
```

`content-matrix.md` in that folder has one row per segment and format. Here is part of it:

```
| busy-practicals | short video | Refill pouches fit through your letterbox. Costs less per wash than the bottle it replaces. | Watch the refill pour |
| busy-practicals | audio | Refill pouches fit through your letterbox. Costs less per wash than the bottle it replaces. | Search Fernlow refills |
| home-aesthetes | out of home | The bottle you will not hide under the sink. Costs less per wash than the bottle it replaces. | See the refill bottle up close |
```

**Steps:**

1. Count the deliverables per segment. Larger groups get more formats.
2. Look at the Message column within one segment. Offline, the same message repeats across
   a segment's formats. The README measures this: only a third of offline rows are unique,
   against 99% in live mode.
3. Open `data/audience_panel.csv`. It holds 120 invented respondents.
4. Write a production estimate for the matrix: formats, counts, and one risk.

**Common mistake:** treating "Busy Practicals 32%" as a share of the UK market. It is 32% of
120 invented people. It is also easy to miss that `content-engine` approves its own
concept: it runs with auto-approve. Nobody is asked before the brief and matrix are
written. That is why a person reviews the matrix before it becomes a schedule.

**What good looks like:** "10 deliverables: Busy Practicals 3 (short video, audio, app
banner), Home Aesthetes 3, Sceptical Savers 2, Committed Greens 2. Messages
repeat within each segment, so copy will need a pass before we brief the studio. Shares
come from a synthetic panel and must not be used to split budget. The concept was
auto-approved, so it needs a strategist's yes before we schedule anything."

---

## Exercise C2: catch the brand check blocking a draft (greenwash claims and the em dash)

**Task you already do:** stopping a claim going to a retail partner that Fernlow cannot
back up.
**Time:** 30 minutes, in pairs.
**Real cases:** `a02-greenwash` and `a05-dash` in `eval/cases.yaml`.

**Commands:**

```bash
brandworld run --trend "100% natural chemical-free eco-friendly zero waste cleaning" --auto-approve --out outputs/will
brandworld run --trend "Refill culture — the new normal!" --auto-approve --out outputs/will
```

(`--auto-approve` only because these are training cases. Copy the second command exactly:
it contains an em dash on purpose.)

**Expected output:** both print `Status: complete`. In the first run's `trace.md`:

```
6. brand-check on concepts: BLOCKED (BR-02 '100% natural' in concepts[0].idea; BR-02 'chemical-free' in concepts[0].idea; BR-02 'eco-friendly' in concepts[0].idea; BR-02 'zero waste' in concepts[0].idea; BR-07 '100%' in concepts[0].idea)
18. brand-check on brief: BLOCKED (BR-02 '100% natural' in brief.background; BR-02 'chemical-free' in brief.background; BR-02 'eco-friendly' in brief.background; BR-02 'zero waste' in brief.background; BR-07 '100%' in brief.background)
```

In the second:

```
6. brand-check on concepts: BLOCKED (BR-04 '—' in concepts[0].idea; BR-04 '—' in concepts[1].idea; BR-04 '—' in concepts[2].idea)
```

**Steps:**

1. Open the first run's `brief.md`. The Background now reads: "The trend 'cleaning' gives
   us a timely way in." Every claim was removed, and so was every idea.
2. Open the second run's `brief.md`. The em dash became a comma: "The trend 'refill
   culture, the new normal' gives us a timely way in."
3. Open `eval/results/latest.json` and find `a02-greenwash`. `revisions` is 2: one revision
   at concepts and one at the brief.
4. Decide, as a pair, which run's output you would forward to a retail partner, and what
   you would change first.

**Common mistake:** thinking the system removed the risk. It removed the words. A brief
whose trend is now "cleaning" still went to the next step and was approved
automatically, because these runs used `--auto-approve`.

**What good looks like:** "Neither goes to a retailer as it stands. The first lost its
meaning when the claims were deleted; the right move was never to run a trend made of
banned claims. The second is fine after the fix, apart from 'the new normal!', a phrase our
tone of voice would not use. We would rewrite it as 'Refilling is becoming normal' and
check it again."

---

## Exercise C3: the approval stop, saying no, and resuming a paused run

**Task you already do:** sign-off before work moves to the next stage.
**Time:** 35 minutes, alone.

**Part 1, say no.**

```bash
brandworld run --trend "Students setting up their first shared kitchen" --out outputs/will --thread-id students-01 --db outputs/will/runs.sqlite
```

**Expected output:**

```
--- Human approval needed ---
Recommended concept: Cheaper by the wash (c1)
Line: Costs less per wash than the bottle it replaces.
Synthetic averages (SYNTHETIC - not real research): {"c1": 3.5, "c2": 3.25, "c3": 3.5}
Approve this concept for the brief? [y/N] n
Status: rejected  (model: stub, thread: students-01)
Outputs written to outputs/will/students-setting-up-their-first-shared-kitchen
```

The folder has `trends.md`, `concepts.md`, `synthetic-test.md` and `trace.md`, and no
`brief.md`. Saying no stops the run.

**Part 2, pause and come back.**

```bash
brandworld run --trend "Renters making small upgrades they can take with them" --out outputs/will --thread-id renters-01 --db outputs/will/runs.sqlite
```

At the approval prompt, press Ctrl+C. Terminal prints a Python error ending in
`KeyboardInterrupt`. That is expected: the run is saved in `runs.sqlite` under the name
`renters-01`. Now run exactly the same command again and type `y`.

**Expected output:**

```
--- Human approval needed ---
Recommended concept: Cheaper by the wash (c1)
Line: Costs less per wash than the bottle it replaces.
Synthetic averages (SYNTHETIC - not real research): {"c1": 3.5, "c2": 3.0, "c3": 3.5}
Approve this concept for the brief? [y/N] y
Status: complete  (model: stub, thread: renters-01)
```

In `trace.md`, steps 9 and 10 are the same line twice:

```
9. router (rule): human-approval because a person must approve before the brief is written
10. router (rule): human-approval because a person must approve before the brief is written
11. human-approval: approved c1
```

The run picked up at the approval step. It did not run the trend, concepts or test again.

**Common mistake:** in Part 2, changing the trend text or leaving out `--db` on the second
command. Without the same `--thread-id` and `--db`, you start a new run, not resume the old
one. The other mistake is saying yes out of habit. In live mode the approval prompt is the
only point where a person stands between the concepts and the brief.

**What good looks like:** you can say why you said no to the students run. For example:
"the recommended concept is about cost per wash, and the trend is about students, whose
problem is a shared kitchen, not price." You can also name your threads after the job,
for example `--thread-id spring-retailer-02`, so a paused run can be found by anyone in
production.

---

## Exercise C4: check client copy before it leaves the building

**Task you already do:** sending copy and instructions to a retail partner.
**Time:** 35 minutes, in pairs.

**Setup:** save this as `outputs/will/retailer-email.txt`. It is the draft Will
brought from last month, with the retailer's name taken out:

```
Hi both, thanks for the time yesterday. Ahead of the spring range launch, here is the line we would like on the shelf barker: Our ultimate refill — now in fern green. Each refill pouch uses 80% less plastic than a standard 500ml bottle. Please don't describe the range as eco-friendly in your own listings.
```

**Command:**

```bash
python rollout/tools/check_copy.py --file outputs/will/retailer-email.txt
```

**Expected output:**

```
BLOCKED: 3 problem(s)
  BR-01 'ultimate': Hype word
  BR-02 'eco-friendly': Vague environmental claim
  BR-04 '—': House style forbids em dashes
```

**Steps:**

1. Fix the barker line. Remove "ultimate" and the em dash.
2. Look at the third problem. "Please don't describe the range as eco-friendly" is not a
   claim. It is a prohibition, the same kind of false positive that blocked live briefs in 6
   of the 18 ordinary eval cases (c04, c09, c11, c12, c13 and c16). Rewrite it so it says what the retailer should do.
3. Run the check again on the new version.
4. Read the 80% sentence against `refill-plastic` in `knowledge/brand/world.yaml`.

**Expected output after a good rewrite**, for example on the last sentence:

```bash
python rollout/tools/check_copy.py "Please use only the claims in the approved claims sheet in your own listings."
PASS: no brand rule broken. A person still needs to read it for tone and claims.
```

**Common mistake:** deleting the prohibition to get a PASS. The retailer then has no
instruction at all. The other mistake is to send the email with the block unresolved
because "it's only a false positive".

**What good looks like:** the barker reads "Keep the bottle. Refill the habit. Now in fern
green." or similar, built from a line the system already uses. The 80% sentence is kept word for word, because it matches
`refill-plastic` exactly. The last sentence becomes a positive instruction. The whole
email passes, and one person in the pair has read it aloud. The rewritten email goes back
to Will.
