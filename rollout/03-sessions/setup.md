# Machine setup, done before every session

Liam runs this on every laptop on the afternoon before each session, using a list of
names I send him. He does not do it in the room: in the pilot, two of six people lost 20
minutes to a Python version problem. The check at the end takes ten seconds and is the
first thing everyone runs at 9:55.

## Once per laptop

```bash
cd ~/Projects
git clone https://github.com/Fzinoo1/brand-world-agents.git
cd brand-world-agents
python3.12 -m venv .venv
source .venv/bin/activate
make install
```

If `python3.12` is not found, install Python 3.12 first. Python 3.11 also works; CI tests
both. Do not use the system Python on a Mac.

## Training mode (sessions)

```bash
cd ~/Projects/brand-world-agents
source .venv/bin/activate
export BRANDWORLD_MODEL=stub
mkdir -p outputs/hannah
```

That last line is from Hannah's laptop. Liam's list from me gives each person's folder name:
their first name in lower case.

`BRANDWORLD_MODEL=stub` forces the offline model. Every result is then identical to the
expected outputs printed in the session packs, it costs nothing, and a full run takes
under a second.

## Live mode (real work, from the day after the session)

Liam adds the team key to `.env` in the repo folder, copied from the vault entry Grace
owns. The file looks like `.env.example` with the key filled in. Nobody pastes the key
into chat, email or a document. To go live, open a new Terminal window, or run
`unset BRANDWORLD_MODEL`.

The first line printed after each run says which mode was used:

```
Status: complete  (model: claude-sonnet-5-5, thread: 9c1e5a07b2d4)
```

`model: stub` means offline.

## The ten-second check (first thing at 9:55)

```bash
brandworld trends | head -5
python rollout/tools/check_copy.py "Same clean, 80% less plastic per refill."
```

Expected:

```
# Ranked trends

| Rank | Trend | Fit | Reach | Momentum | Total |
|---|---|---|---|---|---|
| 1 | Worktop display | 1.00 | 1.00 | 0.60 | 0.90 |
PASS: no brand rule broken. A person still needs to read it for tone and claims.
```

If either line is different, put a hand up. The table helper at your table can fix it,
or you can share a screen with your neighbour.
