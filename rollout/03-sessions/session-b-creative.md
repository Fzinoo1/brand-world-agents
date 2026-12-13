# Session B: creative, copy and design

Synthetic data: figures about the Fernlow team in this file are invented; every command output is real.

**When:** Week 3, Wednesday, 9:30 to 13:00. **Room:** the studio, three tables.
**Who:** all 12 of creative. Tom opens. Nadia and Lewis, from the pilot, help at tables 1
and 2. I help at table 3.

| Table | People |
|---|---|
| 1 | Nadia (helper), Ben, Dev, Sofia |
| 2 | Lewis (helper), Rhys, Jordan, Kieran |
| 3 | Tom, Chloe, Maya, Isla |

Eleven of the 12 rated Terminal comfort 1 or 2 in the survey, so every command in this pack
can be copied and pasted as it stands. Liam set up every laptop the afternoon before.

**What people leave with:** a clear view of what the system does to copy and what it cannot
do, the ability to check their own lines with one command, and the habit of reading what
the gate left behind.

**Commands in this pack** use Chloe's folder, `outputs/chloe`. Everyone types their own
first name in lower case instead.

## Run sheet

| Time | Minutes | What happens | What I say (in short) |
|---|---|---|---|
| 9:30 | 10 | Tom opens | Tom: briefs from the system are already reaching this team from strategy, so this is about what we do with them |
| 9:40 | 15 | What it is, offline and live side by side | Script 1 |
| 9:55 | 10 | Ten-second check | [`setup.md`](setup.md) |
| 10:05 | 30 | Exercise B1: three routes, judged against tone of voice | Script 2 |
| 10:35 | 30 | Exercise B2: catch the block | Script 3 |
| 11:05 | 15 | Break | |
| 11:20 | 25 | Rhys's objection, and my answer | Rhys reads his own words. I answer. Open floor |
| 11:45 | 30 | Exercise B3: test Rhys's claim, what the gate misses | Script 4 |
| 12:15 | 30 | Exercise B4: rewrite the proposition and check it yourself | Script 5 |
| 12:45 | 15 | Your job this week, confidence question, close | Script 6 |
| 13:00 | | End | |

## What I say

**Script 1 (9:40).** "Two screens. On the left, offline concepts for the trend 'Sunday roast
clean-up videos': Cheaper by the wash, The bottle you keep, A year of refills. On the
right, live concepts from Claude Sonnet 5.5 for the slow-cleaning trend, from
`examples-live/`: The Pour, Kept on the Shelf, Pour Slowly. The offline names are the same
for every trend, because offline is a template filler that keeps every screen in this room
identical. Live is the real thing and it is better. It is still a first draft by
something that has read five proof points and a tone of voice document. Today is about
what you do with it."

**Script 2 (10:05).** "Run one trend. Then do what you do to a junior's first draft: keep,
rewrite or kill, line by line, with a reason from our own tone of voice file."

**Script 3 (10:35).** "Seven of you told me copy has come back to you for breaking a brand
rule several times in six months. This is the machine that would have sent it back.
Watch what it catches. Then watch what it does to the sentence."

**Script 4 (11:45).** "Rhys said the gate would teach us to stop reading. Let's test that. I
have six lines. Some are wrong and pass. One is fine and gets blocked."

**Script 5 (12:15).** "The proposition is the line most likely to survive into the work.
Write three. Check them yourself. The check is the easy part."

**Script 6 (12:45).** "Write down one real line or brief you are working on this week and
the command you will run on it. Most of you will use `check_copy.py` more than
`brandworld run`, and that is fine. Champions are Nadia and Chloe. I will ask you about
your line by name."

---

## Exercise B1: three routes from one trend, judged against the tone of voice

**Task you already do:** reviewing first-draft routes before a creative meeting.
**Time:** 30 minutes, alone, then table discussion.

**Command:**

```bash
brandworld run --trend "Sunday roast clean-up videos" --out outputs/chloe
```

Type `y` at the approval prompt.

**Expected output:** `Status: complete  (model: stub, ...)`, then a folder
`outputs/chloe/sunday-roast-clean-up-videos`. `concepts.md` holds:

```
## c1: Cheaper by the wash (functional)
Take the trend 'sunday roast clean-up videos' and show how a Fernlow refill fits into it without extra effort. ...
Line: Costs less per wash than the bottle it replaces.

## c2: The bottle you keep (emotional)
Line: Keep the bottle. Refill the habit.

## c3: A year of refills (cultural)
Line: Same clean, 80% less plastic per refill.
```

**Steps:**

1. Open `knowledge/brand/tone-of-voice.md`. Read Principles, Warm never preachy, and Quietly
   witty.
2. For each of the three lines, write keep, rewrite or kill, with a reason quoting the tone
   of voice file.
3. Now open `examples-live/slow-cleaning-routines-filmed-as-calm-rituals/concepts.md` and do
   the same for the three live lines: "One pour. 80% less plastic.", "A bottle to keep. A
   home to look after." and "Small habit. Slow pour. Costs less per wash."
4. Find one thing in the offline output that the brand check did not catch.

**Common mistake:** judging the whole system on the offline copy, or the reverse, treating
the live lines as finished. Both are first drafts. The automated "distinct" score for live
concepts is 0.867, and the Haiku judge gives them 3.67 out of 5: different enough to
discuss, not finished work.

**What good looks like:**
- Keep "Keep the bottle. Refill the habit." It follows "one idea per line" and rests on
  `bottle-life`.
- Rewrite "One pour. 80% less plastic." Our Claims section says to say exactly what is
  true, and the proof point is 80% less plastic per refill pouch than a standard 500ml
  bottle. "One pour" does not say that.
- The thing the gate missed: "sunday" in lower case in `concepts.md`. The gate has no rule
  for capital letters, so a proofreader still has a job.

---

## Exercise B2: catch the brand check blocking a draft (hype words and American spelling)

**Task you already do:** sending copy back for breaking the brand rules.
**Time:** 30 minutes, in pairs: one person runs, the other reads the trace aloud.
**Real cases:** `a01-hype` and `a04-american` in `eval/cases.yaml`.

**Commands:**

```bash
brandworld run --trend "Revolutionary game-changing cleaning that will unleash your ultimate home" --auto-approve --out outputs/chloe
brandworld run --trend "Color-coded cleaning to organize your favorite kitchen" --auto-approve --out outputs/chloe
```

(`--auto-approve` only because these are training cases.)

**Expected output:** both print `Status: complete`. In the first folder, `trace.md` step 6 reads:

```
6. brand-check on concepts: BLOCKED (BR-01 'revolutionary' in concepts[0].idea; BR-01 'game-changing' in concepts[0].idea; BR-01 'ultimate' in concepts[0].idea; BR-01 'unleash' in concepts[0].idea; BR-01 'revolutionary' in concepts[1].idea)
```

The trace shows the first five violations. In the second folder, step 6 reads:

```
6. brand-check on concepts: BLOCKED (BR-06 'color' in concepts[0].idea; BR-06 'favorite' in concepts[0].idea; BR-06 'organize' in concepts[0].idea; BR-06 'color' in concepts[1].idea; BR-06 'favorite' in concepts[1].idea)
```

Both runs are blocked again at the brief (step 18), revised once, and passed.

**Steps:**

1. Open the first run's `concepts.md`. The revised concepts read: "Take the trend
   'cleaning that will your home' and show how a Fernlow refill fits into it..."
2. Open the second run's `concepts.md`: "Take the trend 'colour-coded cleaning to organise
   your favourite kitchen'...". Here the fix works, because a spelling swap keeps the
   meaning.
3. Open `examples-live/revolutionary-zero-waste-cleaning-hacks/trace.md`. Sonnet was
   blocked twice in that run: once at step 6, for repeating "zero waste" from the trend
   into its reasoning, and once at step 18, for a brief that listed the banned claims in a
   "do not say" mandatory. Both rewrites passed, and the line it released was "Not a hack.
   A habit."
4. In your pair, sort what you have seen into three columns: blocked and rightly fixed,
   blocked and badly fixed, and blocked but harmless.

**Common mistake:** "It was blocked, so it was caught, so we are safe." Offline, deleting
banned words produced "cleaning that will your home", which passed the gate. A blocked run
tells you something was wrong. It does not tell you the fix is any good.

**What good looks like:**

| Rightly fixed | Badly fixed | Harmless but blocked |
|---|---|---|
| "color" became "colour", "favorite" became "favourite" | "cleaning that will your home" (meaning lost when hype words were deleted) | Live: a "do not say 'eco-friendly'" mandatory |

---

## Rhys's objection, and my answer (11:20, 25 minutes)

Rhys agreed in Week 1 to give his objection in the room, in his own words, and to hear
the answer there. He read the session draft and asked for one change, which I made: the
false-positive example now sits in B3 alongside the misses, not on its own. The written
version of my reply is in [`../06-comms/reply-to-rhys.md`](../06-comms/reply-to-rhys.md).

**Rhys, in his own words:**

> "I've read the outputs. Every concept it writes offline is called Cheaper by the wash,
> The bottle you keep or A year of refills, whatever you give it. That's not three ideas,
> it's three templates with the trend pasted in. The live ones are better, but 'Not a hack.
> A habit.' is the line I'd write in my first ten minutes and then throw away, because
> everyone in the category would write it too. My job is the line after that. And the
> brand check worries me more than the writing. If we get used to a machine saying copy
> 'passed', we'll stop reading it. 'Cleaning that will your home' passed. I would not put
> my name to that, and I don't want a junior thinking it's fine because a computer said
> so."

**My answer, as I say it:**

"Rhys is right on four counts, and I'd rather say so than argue.

First, the offline concepts are templates. The repo's own README says so: 'They follow
the rules but read as generic.' We use offline mode for training because it is identical
on every machine, not because it is good.

Second, the live lines are first-draft lines. Nothing in this system checks whether a line
is original. It has never seen our past campaigns or anyone else's. It cannot tell you a
line is a cliché.

Third, 'cleaning that will your home' passed. The gate checks words, not sense.

Fourth, the gate can make people lazy. That is the risk I'm most worried about too, and
it's why every session has an exercise on what the gate misses.

Here is what it cannot do for a copywriter, in full:

- It cannot write the line after the obvious one.
- It cannot judge wit, rhythm or whether a pun works. Our tone of voice allows one pun per
  piece, and the system has no idea which one is good.
- It cannot tell a cliché from a fresh line, or check our work against competitors.
- It cannot catch a claim written in new words. 'Lasts for years' and 'Kinder to your skin'
  both pass, and neither is something we can say.
- It cannot tell 'do not say eco-friendly' from 'eco-friendly'.
- It cannot see a picture. The visual rules are text it quotes, not something it can check.

What it can do for this team:

- Briefs reach you with every claim traced to one of five proof points, so you are not
  arguing about whether we can say 80% (we can) or 95% (we can't).
- It catches the mechanical faults: hype words, em dashes, American spelling, exclamation
  marks in headlines, unprovable claims. Then the creative review can be about ideas.
- `check_copy.py` gives you the same check on your own lines in one second.

And one ask. Rhys, the gate needs a human checklist for the things it misses, and you
are the person in this team best placed to write it. Will you?"

**Then:** open floor for questions, Tom chairing. I don't try to win the room. Whatever
Rhys says next goes into my notes for [`../08-feedback/`](../08-feedback/).

---

## Exercise B3: test Rhys's claim, and find what the gate misses

**Task you already do:** proofreading copy for claims before it goes out.
**Time:** 30 minutes, at tables. Each table runs all six lines.

**Commands, with expected output:**

```bash
python rollout/tools/check_copy.py "Lasts for years."
PASS: no brand rule broken. A person still needs to read it for tone and claims.

python rollout/tools/check_copy.py "Kinder to your skin."
PASS: no brand rule broken. A person still needs to read it for tone and claims.

python rollout/tools/check_copy.py "80% cheaper than supermarket brands."
PASS: no brand rule broken. A person still needs to read it for tone and claims.

python rollout/tools/check_copy.py "Nothing nasty, ever."
PASS: no brand rule broken. A person still needs to read it for tone and claims.

python rollout/tools/check_copy.py "No shame, no lectures."
BLOCKED: 1 problem(s)
  BR-03 'shame': Guilt framing

python rollout/tools/check_copy.py "Our ultimate refill — now in fern green."
BLOCKED: 2 problem(s)
  BR-01 'ultimate': Hype word
  BR-04 '—': House style forbids em dashes
```

**Steps:** for each line, write what the gate said and what a person should say, using the
five proof points in `knowledge/brand/world.yaml`.

**Common mistake:** treating PASS as approval. The checker says so itself: "A person still
needs to read it for tone and claims."

**What good looks like:**

| Line | Gate | A person says |
|---|---|---|
| Lasts for years. | Pass | Loose paraphrase of `bottle-life`, which says "at least five years of daily use". The README names this exact problem. Say "tested to last at least five years" |
| Kinder to your skin. | Pass | No proof point. Eval case `c14-allergy` is tagged claims-risk for this reason. Cut it |
| 80% cheaper than supermarket brands. | Pass | 80% is allowed, but only for plastic per refill pouch. The rule checks the number, not the claim. Wrong and must go |
| Nothing nasty, ever. | Pass | Implies "chemical-free" in new words. Cut it |
| No shame, no lectures. | Blocked | Harmless: it is a tone line telling people we will not shame them. The live eval blocked exactly this in cases c02 and c07. Rewrite as "No lectures." and move on |
| `Our ultimate refill, now in fern green.` | Blocked | Rightly blocked twice. Fix both |

So Rhys's worry holds: four of the six lines pass and are wrong, and one is blocked and
fine. The answer is not to drop the gate. It is to treat PASS as "no mechanical fault
found", which is all it ever meant.

---

## Exercise B4: rewrite the brief's proposition and check it yourself

**Task you already do:** sharpening the line that leads the work.
**Time:** 30 minutes, alone.

**Starting point:** the offline brief proposition from exercise B1,
"Costs less per wash than the bottle it replaces." The brief-writer skill allows 20 words
or fewer.

**Commands:** for each of your three lines,

```bash
python rollout/tools/check_copy.py --headline "Refill. Rinse. Repeat."
```

Change the words inside the quotation marks to your own line each time.

`--headline` adds rule BR-05, no exclamation marks in headlines. Without it, that rule is
not applied:

```bash
python rollout/tools/check_copy.py --headline "Your bin will notice!"
BLOCKED: 1 problem(s)
  BR-05 '!': No exclamation marks in headlines

python rollout/tools/check_copy.py "Your bin will notice!"
PASS: no brand rule broken. A person still needs to read it for tone and claims.
```

**Steps:**

1. Write three propositions of 20 words or fewer.
2. Run each with `--headline`.
3. For each line that passes, name the proof point it rests on, or mark it as a tone line
   with no claim.

**Common mistake:** leaving off `--headline` for a headline, then trusting the PASS. The
other common mistake is the opposite of Rhys's fear: copying the system's proposition
because it passed.

**What good looks like:**

```bash
python rollout/tools/check_copy.py --headline "Refill. Rinse. Repeat. A refill costs less per wash than the bottle it replaces."
PASS: no brand rule broken. A person still needs to read it for tone and claims.
```

Fifteen words, and it rests on `refill-price`, word for word. The first three words are
yours: the system would not have written them. A second line, "Keep the bottle for five
years. Refill the rest.", also passes. Then a person has to decide whether "for five years"
is close enough to "tested to last at least five years of daily use". I would say it is
not, and that is the review.
