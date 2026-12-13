# Your first brief in 20 minutes

Synthetic data: figures about the Fernlow team in this file are invented; every command output is real.

For your first real job after your session, in live mode. The commands use Aisha's folder,
`outputs/aisha`; type your own first name in lower case. The times come from the pilot:
Aisha's first live brief took 22 minutes and Liam's took 18. Most of the time is spent
checking, not running.

## Minutes 0 to 2: open the right place

```bash
cd ~/Projects/brand-world-agents
source .venv/bin/activate
unset BRANDWORLD_MODEL
```

`unset` makes sure you are not still in training mode. Liam has already put the team key
in `.env`.

## Minutes 2 to 4: write the trend the way you would say it

One sentence, in plain words, about what people are doing. Not a claim and not a headline.

| Good | Why not |
|---|---|
| "Renters making small upgrades they can take with them" | |
| | "Refills that cut plastic by 95%": the number is false and the gate will cut it into a broken sentence |
| | "Eco-friendly cleaning for everyone": the brand check will delete half of it |
| | Anything with a retailer's name, sales figures, unreleased plans or a person's details: these go to the model provider in live mode |

## Minutes 4 to 6: run it, then do something else

```bash
brandworld run --trend "Renters making small upgrades they can take with them" --out outputs/aisha --thread-id renters-brief-01 --db outputs/aisha/runs.sqlite
```

A live run takes 75 to 120 seconds. If you need to leave at the approval prompt, press
Ctrl+C and run the same command later. It picks up where it stopped.

## Minutes 6 to 11: the approval prompt is your review

The prompt has four lines: the recommended concept, its campaign line, the synthetic
averages for all three concepts, and the question `Approve this concept for the brief? [y/N]`.

Before you type anything, open `concepts.md` in the run folder (the folder name is printed
when the run finishes; while it waits, it is the trend in lower case with hyphens). Read
all three routes, not just the recommended one. The averages are word matching against
written profiles; they are not a vote. Type `y` only if you would put this concept in
front of creative yourself. Typing `n` is a normal answer: the run stops and no brief is
written.

## Minutes 11 to 18: check the brief

Open `brief.md`.

1. **Reasons to believe:** each one matches a line under `proof_points` in
   `knowledge/brand/world.yaml`, word for word. There are only five.
2. **Proposition:** 20 words or fewer, and the claim inside it is one of the five.
3. **Insight:** find it in `knowledge/category/insights.md`. That file is written for this
   project and is not market data. Say so if the brief goes beyond the team.
4. **Background and Problem:** read them as sentences. Live mode rewrites; it can still
   paraphrase loosely ("for years" in place of "at least five years").
5. **Mandatories:** if `trace.md` shows `brand-check on brief: BLOCKED`, this is almost
   always where it happened. Read what the rewrite put there.

## Minutes 18 to 20: check the copy you will send, and sign it

```bash
python rollout/tools/check_copy.py --headline "Costs less per wash than the bottle it replaces."
```

Paste your brief's proposition between the quotation marks; the one above is from the
renters brief.

Then add one line to the top of `brief.md`:

> Checked by Aisha: reasons to believe match world.yaml; insight from insights.md
> (project writing, not research); synthetic test not quoted.

That line is what I look for in my weekly spot-check of five briefs.

## If something looks wrong

| You see | It means | Do |
|---|---|---|
| `Status: rejected` | You typed `n`, or pressed Enter (the default is no) | Run again if you meant yes |
| `Status: blocked` | The brand check failed twice and stopped the run | Read `trace.md`, change the trend wording, run again |
| `BLOCKED` in `trace.md` but `Status: complete` | One block, then a fix that passed | Read the fixed section |
| `model: stub` in the status line | You are in training mode | `unset BRANDWORLD_MODEL` and run again |
| An error mentioning the API key | Your `.env` is missing or wrong | Message Liam. Do not paste the key anywhere |
