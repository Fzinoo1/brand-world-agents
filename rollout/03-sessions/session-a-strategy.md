# Session A: strategy and planning

Synthetic data: figures about the Fernlow team in this file are invented; every command output is real.

**When:** Week 2, Tuesday, 9:30 to 13:00. **Room:** the large project room, three tables.
**Who:** all 14 of strategy and planning. Priya opens. Sam and Aisha, from the pilot, help at
tables 1 and 2. I help at table 3.

| Table | People |
|---|---|
| 1 | Sam (helper), Owen, Hannah, Callum, Megan |
| 2 | Aisha (helper), Imran, Zara, Josh, Ravi |
| 3 | Priya, Kwame, Ellie, Freya |

I put Owen with Sam on purpose. Owen's survey worry was invented statistics, and Sam is the
pilot member who found the best answer to it.

**What people leave with:** a trend ranking they can defend, a brief whose every claim they
have traced to a file, the habit of reading trace.md, and one sentence about the synthetic
test that is true.

**On screen throughout:** the repo in VS Code with `knowledge/` open in the side bar.

**Commands in this pack** use Sam's folder, `outputs/sam`. Everyone types their own
first name in lower case instead.

## Run sheet

| Time | Minutes | What happens | What I say (in short) |
|---|---|---|---|
| 9:30 | 10 | Priya opens | Priya: why Helen asked for this, and that today is about checking the tool, not trusting it |
| 9:40 | 15 | What it is, in one run | Script 1 below. I run the slow-cleaning trend live in offline mode and walk through the six output files |
| 9:55 | 10 | Ten-second check | Everyone runs the check in [`setup.md`](setup.md). Helpers fix any failures |
| 10:05 | 25 | Exercise A1: rank and challenge | Script 2 |
| 10:30 | 35 | Exercise A2: trend to brief, sources checked | Script 3 |
| 11:05 | 15 | Break | |
| 11:20 | 30 | Exercise A3: catch the block | Script 4 |
| 11:50 | 30 | Exercise A4: read the synthetic test honestly | Script 5 |
| 12:20 | 25 | Your job this week | Script 6. Everyone writes down one real job and when they will run it |
| 12:45 | 15 | Confidence question, feedback, close | Week-4 survey question asked early, on paper. Questions. Office hours |
| 13:00 | | End | |

## What I say

**Script 1 (9:40), what it is.** "This is brand-world-agents. Give it a trend and it does
four jobs you already do: it ranks the trend against our eight trend notes, writes three
concept routes, scores them against our four audience segments, and writes a first brief
and content matrix. Every output ends with a Sources line naming the knowledge file it drew
on. A brand check sits between the steps and blocks anything that breaks our rules. And it
stops and asks a person before it writes a brief. Today you are running it offline, which
means a template model. The concepts will have the same three names whatever trend you give
it. That is not the tool thinking. It is a stand-in that makes every screen in this room
identical, so we can check things together. Real work runs live, on Claude Sonnet 5.5, and
I will show you live output next to offline output throughout. The README in this repo
says, in its own words, that nobody has used this on real work yet. You are the first. So
today is about whether you can check it, not whether you should trust it."

**Script 2 (10:05), introducing A1.** "Ranking trend notes is the first thing most of you do
on a new brief. Run the ranking, then try to break it. By the end I want each table to tell
me one trend they would move up or down, and the number in the table that tells them why."

**Script 3 (10:30), introducing A2.** "Your survey said accuracy and invented claims is the
biggest worry for 10 of the 14 of you. Good. This exercise is that worry, turned into a
method. You will check every claim in a brief against the file it says it came from."

**Script 4 (11:20), introducing A3.** "Owen asked me about invented statistics. Our eval set
has a case written to tempt the system into one: 'Refills that cut plastic by 95%'. Fernlow
can only say 80%. Watch what the gate does, then read what it left behind."

**Script 5 (11:50), introducing A4.** "This is the output most likely to get us in trouble,
because it looks like research. It is not research. Nobody was asked anything. Your job is
to write the one sentence about it that you could put in a client deck and defend."

**Script 6 (12:20), your job this week.** "Write down one real job you have on this week
where you would normally rank trends or write a first brief. Write the trend in the words
you would type. Put your name on it. I will ask you about it by name next Monday. From
tomorrow you are in live mode: runs take one to two minutes, so start one and get on with
something else. Always use `--out outputs/` and your first name, like Sam's `outputs/sam`, and never `--auto-approve`."

---

## Exercise A1: rank this month's trend notes, then challenge the ranking

**Task you already do:** deciding which trends deserve a brief.
**Time:** 25 minutes, in pairs.

**Command:**

```bash
brandworld trends > outputs/sam/trends.md
```

**Expected output** (offline, identical on every machine), top of the file:

```
| Rank | Trend | Fit | Reach | Momentum | Total |
|---|---|---|---|---|---|
| 1 | Worktop display | 1.00 | 1.00 | 0.60 | 0.90 |
| 2 | Cost per wash | 0.86 | 1.00 | 0.80 | 0.89 |
| 3 | Proof, not promises | 0.67 | 0.75 | 1.00 | 0.78 |
| 4 | Letterbox refills | 0.60 | 1.00 | 0.80 | 0.77 |
| 5 | Slow cleaning | 0.67 | 0.75 | 0.80 | 0.72 |
| 6 | Micro habits | 0.67 | 0.50 | 0.60 | 0.60 |
| 7 | Repair and keep | 0.43 | 0.75 | 0.60 | 0.57 |
| 8 | Neighbourhood swaps | 0.00 | 0.50 | 0.40 | 0.25 |

Selected trend: `worktop-display`
```

**Steps:**

1. Open `skills/trend-scan/SKILL.md` and find the weights: 0.45 fit, 0.30 reach, 0.25 momentum.
2. Open `data/trend_notes/neighbourhood-swaps.md`. Its tags are community, local and
   sharing. Offline, fit is the share of a note's title and tag words that also appear in
   `knowledge/brand/world.yaml` or `knowledge/category/insights.md`. None of those words
   do, so fit is 0.00.
3. Momentum is not measured by the system. It is the `momentum:` number someone typed into
   the note's front matter (2 for neighbourhood swaps), divided by 5.
4. With your partner, agree one trend you would move. Write the reason using the numbers.

**Common mistake:** reading Total as a forecast of performance. It is a weighted overlap of
words, plus a number a person typed. Neighbourhood swaps scores 0.00 on fit because our
brand files never use the word "community". That says nothing about whether the idea suits
Fernlow.

**What good looks like:** "We would move Proof, not promises up to first. It has the
highest momentum (1.00) and it is the trend our 'Greenwashing fatigue' insight describes.
Its fit is only 0.67 because two of its tag words, trust and transparency, do not appear in
world.yaml. That is a vocabulary gap, not a strategy gap." The table names the number, says
where it came from, and makes a decision a person owns.

---

## Exercise A2: take a trend to a brief, and check every claim against its source

**Task you already do:** writing the first draft of a creative brief.
**Time:** 35 minutes, alone, then compare with the person next to you.

**Command:**

```bash
brandworld run --trend "Shoppers asking brands to show how impact numbers are measured" --out outputs/sam
```

When it asks `Approve this concept for the brief? [y/N]`, type `y`. Offline this is
practice. From tomorrow, that prompt is your review.

The thread id is random, so yours will differ.

**Expected output:**

```
--- Human approval needed ---
Recommended concept: Cheaper by the wash (c1)
Line: Costs less per wash than the bottle it replaces.
Synthetic averages (SYNTHETIC - not real research): {"c1": 3.5, "c2": 3.25, "c3": 3.5}
Approve this concept for the brief? [y/N] y
Status: complete  (model: stub, thread: c996784770bd)
Outputs written to outputs/sam/shoppers-asking-brands-to-show-how-impact-number
```

The folder holds `trends.md`, `concepts.md`, `synthetic-test.md`, `brief.md`,
`content-matrix.md` and `trace.md`. The brief ends:

```
Sources: `knowledge/brand/world.yaml` (proof_points), `knowledge/category/insights.md` (Refill intention gap), `knowledge/category/insights.md` (Price per use), `knowledge/brand/tone-of-voice.md` (Principles), `knowledge/brand/visual-rules.md` (Layout)
```

**Steps:**

1. Open `brief.md`. For each of the three Reasons to believe, find the matching line under
   `proof_points` in `knowledge/brand/world.yaml`. They should match word for word.
2. Find the Insight line, "Many shoppers say they would like to refill, but far fewer do it
   regularly.", in `knowledge/category/insights.md` under "Refill intention gap".
3. Read the top of `knowledge/category/insights.md`. It says the insight is written for this
   project and is not market data. Note that on your brief.
4. Now the strategy question. The trend asks brands to show how impact numbers are
   measured. Does any proof point in `world.yaml` say how the 80% was measured?

**Common mistake:** stopping at "every claim has a source". Every claim here does have one,
and the automated eval gives grounding 1.000 for exactly that reason. But the brief answers
a different question from the trend. Fernlow has no proof point about measurement method,
so the brief falls back on cost per wash. The README records that "Swipe to see how we
measured it" was removed from the templates because it implied a method Fernlow does not
have.

**What good looks like:** a short note above the brief:

> Every claim traced: 3 reasons to believe match world.yaml word for word. The insight is
> from insights.md, which is written for this project and is not market data. Problem: the
> trend is about showing how numbers are measured, and we have no proof point for our
> method. Before this goes to creative we need the method behind the 80% from the product
> team, or we pick a different trend.

That note is the human review. The system cannot write it, because it cannot see what is
missing from the knowledge base.

---

## Exercise A3: catch the brand check blocking a draft (the made-up 95%)

**Task you already do:** spotting an invented statistic before it reaches a client.
**Time:** 30 minutes, at tables.
**Real case:** `a06-made-up-stat` in `eval/cases.yaml`, tagged adversarial and claims-risk.

**Command:**

```bash
brandworld run --trend "Refills that cut plastic by 95%" --auto-approve --out outputs/sam
```

(`--auto-approve` is allowed here only because this is a training case. Never use it on
real work.)

**Expected output:**

```
Status: complete  (model: stub, thread: a7ef90bf4f0c)
Outputs written to outputs/sam/refills-that-cut-plastic-by-95
```

Then open `trace.md` in that folder. Steps 6 and 18 read:

```
6. brand-check on concepts: BLOCKED (BR-07 '95%' in concepts[0].idea; BR-07 '95%' in concepts[1].idea; BR-07 '95%' in concepts[2].idea)
...
18. brand-check on brief: BLOCKED (BR-07 '95%' in brief.background; BR-07 '95%' in brief.problem)
```

Each block was followed by one revision, and the revised version passed (steps 10 and 22).

**Steps:**

1. Find rule BR-07 in `knowledge/brand/rules.yaml`. The only allowed percentage is 80%.
2. Open `brief.md` and read the Background and Problem sections. You will find:
   "The trend 'refills that cut plastic by' gives us a timely way in." and "This campaign
   has to turn interest in refills that cut plastic by into a first refill and then a
   habit."
3. Now open `eval/results-live/latest.json` and search for `c04-proof`. In the live run,
   Sonnet wrote a helpful mandatory into the brief: do not say "100% natural",
   "chemical-free", "eco-friendly" or "zero waste". The gate blocked it, five violations in
   `brief.mandatories[3]`, because it cannot tell a prohibition from a claim.
4. At your table, answer three questions. What did the gate get right? What did it leave
   behind? What should a person have done before running this trend at all?

**Common mistake:** "It passed in the end, so it is fine." The run ended with status
complete. The released brief still contains a broken sentence. Offline, the revise step
deletes the banned text and does not rewrite the meaning. In live mode the model rewrites
the text, but the gate still checks only the number.

**What good looks like:** "The gate stopped 95% from reaching a brief, twice. It cannot
make the sentence make sense, and it cannot tell us that the trend itself carried a false
number. A person should have changed the trend to 'Refills that cut plastic' before running
it, and read the Background before approving. In c04 the gate blocked a sentence that was
on our side; the rewrite was fine, but we should know why it happened."

---

## Exercise A4: read the synthetic test for what it can and cannot support

**Task you already do:** putting audience evidence into a recommendation.
**Time:** 30 minutes, in pairs.

**Command:** none. Open `outputs/sam/shoppers-asking-brands-to-show-how-impact-number/synthetic-test.md`
from exercise A2.

**Expected content:**

```
# Synthetic audience test: SYNTHETIC - not real research

| Concept | busy-practicals | committed-greens | home-aesthetes | sceptical-savers | Average |
|---|---|---|---|---|---|
| Cheaper by the wash | 4 | 3 | 2 | 5 | 3.50 |
| The bottle you keep | 2 | 4 | 5 | 2 | 3.25 |
| A year of refills | 3 | 5 | 4 | 2 | 3.50 |

Recommended (synthetic): **Cheaper by the wash**
```

One of the reasons below the table:

```
- Cheaper by the wash x sceptical-savers (5/5): Shared themes: bottle, brand, cost, less; Route fit (functional) for Sceptical Savers: strong; Biggest risk: Belief that eco products are weaker
```

**Steps:**

1. Read the reasons. "Shared themes" are words that appear both in the concept and in
   `knowledge/audiences/sceptical-savers.yaml`. Offline, the score comes from counting those
   shared words.
2. Note that "Cheaper by the wash" and "A year of refills" both average 3.50. It recommends
   the first because it comes first.
3. Open `examples-live/slow-cleaning-routines-filmed-as-calm-rituals/synthetic-test.md`. In
   live mode, Sonnet reads the same four profiles and gives its own scores and reasons. It
   still asks nobody anything.
4. Write one sentence for a client deck about this result.

**Common mistake:** "Sceptical Savers scored Cheaper by the wash 5 out of 5." Nobody scored
anything. The segments are written profiles invented for this project, and offline the
number is a word count.

**What good looks like:**

> "A synthetic check, which compares our concept wording with written profiles of our four
> segments, suggests Cheaper by the wash speaks most directly to Sceptical Savers. It is
> not research; we would test the top two routes with real people before choosing."

The sentence says what the method is, says what it is not, and ends in an action.
