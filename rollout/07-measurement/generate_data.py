"""Write the synthetic rollout dataset for the 40-person Fernlow team.

Synthetic data: every row is generated here from a fixed seed; nobody was measured.

The numbers follow the story in rollout/01-adoption-plan.md:
- pilot in week 1, cohort A (strategy) week 2, cohort B (creative) week 3,
  cohort C (production and accounts) week 4;
- use is counted the way the system leaves evidence: one `brandworld run` writes a
  trace.md that shows a trends step, a concepts step, a synthetic test step and, only
  if a person approves, a brief step; `brandworld trends` adds a trends step on its own;
  every "BLOCKED" line in a trace is one brand-check block;
- week 5 dips across the team (spring range sign-off plus false-positive blocks once
  everyone was in live mode);
- creative lags, and recovers partly after the week 6 clinic and champion pairing.

Run: python rollout/07-measurement/generate_data.py
"""

from __future__ import annotations

import csv
import random
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "data"
SEED = 940
WEEKS = range(1, 9)

# name, sub_team, role, lead, pilot, champion, readiness (1 low to 5 high)
ROSTER = [
    ("Priya", "Strategy", "Head of strategy", 1, 0, 0, 4),
    ("Sam", "Strategy", "Senior strategist", 0, 1, 1, 5),
    ("Aisha", "Strategy", "Planner", 0, 1, 1, 5),
    ("Josh", "Strategy", "Strategist", 0, 0, 0, 4),
    ("Hannah", "Strategy", "Senior planner", 0, 0, 0, 3),
    ("Kwame", "Strategy", "Strategist", 0, 0, 0, 4),
    ("Ellie", "Strategy", "Junior planner", 0, 0, 0, 4),
    ("Ravi", "Strategy", "Data planner", 0, 0, 0, 5),
    ("Megan", "Strategy", "Strategist", 0, 0, 0, 3),
    ("Callum", "Strategy", "Planner", 0, 0, 0, 3),
    ("Zara", "Strategy", "Strategist", 0, 0, 0, 4),
    ("Owen", "Strategy", "Senior strategist", 0, 0, 0, 2),
    ("Freya", "Strategy", "Junior strategist", 0, 0, 0, 4),
    ("Imran", "Strategy", "Planner", 0, 0, 0, 3),
    ("Tom", "Creative", "Creative director", 1, 0, 0, 3),
    ("Rhys", "Creative", "Senior copywriter", 0, 0, 0, 1),
    ("Nadia", "Creative", "Senior designer", 0, 1, 1, 4),
    ("Lewis", "Creative", "Copywriter", 0, 1, 0, 4),
    ("Chloe", "Creative", "Copywriter", 0, 0, 1, 4),
    ("Ben", "Creative", "Designer", 0, 0, 0, 2),
    ("Maya", "Creative", "Designer", 0, 0, 0, 3),
    ("Dev", "Creative", "Motion designer", 0, 0, 0, 2),
    ("Isla", "Creative", "Junior copywriter", 0, 0, 0, 3),
    ("Jordan", "Creative", "Art director", 0, 0, 0, 2),
    ("Sofia", "Creative", "Designer", 0, 0, 0, 3),
    ("Kieran", "Creative", "Copywriter", 0, 0, 0, 2),
    ("Grace", "Production", "Head of production", 1, 0, 0, 4),
    ("Liam", "Production", "Producer", 0, 1, 1, 5),
    ("Amara", "Production", "Project manager", 0, 0, 0, 4),
    ("Ethan", "Production", "Producer", 0, 0, 0, 3),
    ("Rosie", "Production", "Project manager", 0, 0, 0, 4),
    ("Femi", "Production", "Producer", 0, 0, 0, 3),
    ("Holly", "Production", "Project manager", 0, 0, 0, 3),
    ("Adam", "Production", "Junior producer", 0, 0, 0, 3),
    ("Daniel", "Accounts", "Head of accounts", 1, 0, 0, 3),
    ("Lucy", "Accounts", "Account director", 0, 1, 1, 4),
    ("Tariq", "Accounts", "Account manager", 0, 0, 0, 3),
    ("Emma", "Accounts", "Account manager", 0, 0, 0, 3),
    ("Will", "Accounts", "Account executive", 0, 0, 0, 2),
    ("Jess", "Accounts", "Account director", 0, 0, 0, 3),
]

COHORT = {"Strategy": "A", "Creative": "B", "Production": "C", "Accounts": "C"}
COHORT_WEEK = {"A": 2, "B": 3, "C": 4}
SESSION_DAY = {"A": "Week 2, Tuesday", "B": "Week 3, Wednesday", "C": "Week 4, Tuesday"}

# Chance of being active in a week once trained, by sub-team.
BASE_ACTIVE = {"Strategy": 0.80, "Creative": 0.44, "Production": 0.72, "Accounts": 0.64}
# Runs in an active week: (low, high).
RUNS = {"Strategy": (1, 3), "Creative": (1, 2), "Production": (1, 2), "Accounts": (1, 1)}
WEEK_FACTOR = {5: 0.58, 6: 0.95, 7: 1.0, 8: 1.0}
CREATIVE_RECOVERY = {6: 1.30, 7: 1.45, 8: 1.50}  # after the week 6 clinic and pairing
# People who came to the creative clinic in week 6 (counted as a session attended).
CLINIC = {"Tom", "Rhys", "Ben", "Maya", "Dev", "Isla", "Jordan", "Sofia", "Kieran"}


def start_week(sub_team: str, pilot: int) -> int:
    return 1 if pilot else COHORT_WEEK[COHORT[sub_team]]


def build(seed: int = SEED) -> tuple[list[dict], list[dict], list[dict]]:
    rng = random.Random(seed)
    people, usage, confidence = [], [], []
    for name, team, role, lead, pilot, champ, ready in ROSTER:
        cohort = COHORT[team]
        people.append(
            {
                "name": name,
                "sub_team": team,
                "role": role,
                "lead": lead,
                "pilot": pilot,
                "champion": champ,
                "cohort": cohort,
                "session": SESSION_DAY[cohort],
                "readiness": ready,
            }
        )
        first = start_week(team, pilot)
        for week in WEEKS:
            sessions = 0
            if week == first:
                sessions += 1
            if pilot and week == COHORT_WEEK[cohort]:
                sessions += 1  # pilot members help at their own cohort's session
            if team == "Creative" and week == 6 and name in CLINIC:
                sessions += 1
            row = {
                "name": name,
                "week": week,
                "sessions_attended": sessions,
                "trends_uses": 0,
                "concepts_uses": 0,
                "synthetic_test_uses": 0,
                "brief_uses": 0,
                "briefs_produced": 0,
                "brand_check_blocks": 0,
            }
            if week >= first:
                p = BASE_ACTIVE[team] * (0.75 + 0.08 * ready)
                if pilot or champ:
                    p += 0.12
                p *= WEEK_FACTOR.get(week, 1.0)
                if team == "Creative":
                    p *= CREATIVE_RECOVERY.get(week, 1.0)
                if name == "Rhys":
                    p = 0.0 if week < 6 else 0.5
                if week == first:
                    p = 1.0  # everyone runs the exercises in their session week
                p = min(p, 0.97)
                if rng.random() < p or week == first:
                    lo, hi = RUNS[team]
                    if week == first:
                        runs = 4  # the four session exercises
                    else:
                        runs = rng.randint(lo, hi)
                        if week == 5:
                            runs = max(1, runs - 1)
                    live = week > first
                    extra_trends = rng.randint(0, 2) if team == "Strategy" else 0
                    stopped = sum(1 for _ in range(runs) if live and rng.random() < 0.03)
                    tested = runs - stopped
                    approved = sum(1 for _ in range(tested) if rng.random() < 0.55)
                    if week == first:
                        approved, stopped, tested = 3, 0, 4  # exercise 3 or 4 is a "no"
                    # Pilot members each took one real job live in week 1 (one released brief).
                    # Live mode: about 0.6 blocks per run (the live eval needed a revision
                    # in 15 of 24 cases). Session week: the block exercise gives two.
                    if live:
                        blocks = sum(1 for _ in range(runs) if rng.random() < 0.6)
                        blocks += sum(1 for _ in range(stopped))
                    else:
                        blocks = 2
                    row.update(
                        trends_uses=runs + extra_trends,
                        concepts_uses=runs,
                        synthetic_test_uses=tested,
                        brief_uses=approved,
                        briefs_produced=approved if live else (1 if pilot else 0),
                        brand_check_blocks=blocks,
                    )
            usage.append(row)

        # Confidence 1 to 5: "I could use the system on a live job without help".
        w0 = max(1, min(4, ready - 1 + (1 if rng.random() < 0.3 else 0)))
        gain4 = {"Strategy": 1.2, "Creative": 0.5, "Production": 1.0, "Accounts": 0.9}[team]
        gain8 = {"Strategy": 0.5, "Creative": 0.6, "Production": 0.6, "Accounts": 0.4}[team]
        w4 = w0 + round(gain4 + rng.uniform(-0.5, 0.5))
        w8 = w4 + round(gain8 + rng.uniform(-0.5, 0.5))
        if name == "Rhys":
            w0, w4, w8 = 1, 1, 2
        confidence.append(
            {
                "name": name,
                "week_0": w0,
                "week_4": max(1, min(5, w4)),
                "week_8": max(1, min(5, w8)),
            }
        )
    return people, usage, confidence


def write(folder: Path = DATA, seed: int = SEED) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for fname, rows in zip(
        ("people.csv", "weekly_usage.csv", "confidence.csv"), build(seed), strict=True
    ):
        with (folder / fname).open("w", newline="", encoding="utf-8") as f:
            f.write("# Synthetic data for a fictional team, generated by generate_data.py.\n")
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    write()
    print(f"Wrote {DATA}/people.csv, weekly_usage.csv, confidence.csv")
