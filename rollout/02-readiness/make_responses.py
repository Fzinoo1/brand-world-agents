"""Write the synthetic readiness survey responses for all 40 people.

Synthetic data: generated here from a fixed seed and the roster in
rollout/07-measurement/generate_data.py, so question 12 matches the week 0 confidence
score in the measurement dataset.

Run: python rollout/02-readiness/make_responses.py
"""

from __future__ import annotations

import csv
import random
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "07-measurement"))
import generate_data  # noqa: E402

SEED = 7
OUT = HERE / "responses.csv"

TASKS = {
    "Strategy": ["trend scanning", "writing briefs", "audience checks"],
    "Creative": ["concept routes", "checking copy against brand rules"],
    "Production": ["content matrices", "writing briefs"],
    "Accounts": ["checking copy against brand rules", "writing briefs"],
}
HOURS = {
    "Strategy": ["3 to 5", "6 to 10", "6 to 10", "more than 10"],
    "Creative": ["0 to 2", "3 to 5", "3 to 5"],
    "Production": ["0 to 2", "3 to 5", "3 to 5"],
    "Accounts": ["0 to 2", "0 to 2", "3 to 5"],
}
TERMINAL = {"Strategy": 2.9, "Creative": 1.5, "Production": 2.6, "Accounts": 1.6}
WORRY = {
    "Strategy": [
        "accuracy and invented claims",
        "accuracy and invented claims",
        "time to learn it",
        "client confidentiality",
    ],
    "Creative": [
        "originality and authorship",
        "originality and authorship",
        "originality and authorship",
        "time to learn it",
    ],
    "Production": ["client confidentiality", "time to learn it", "accuracy and invented claims"],
    "Accounts": [
        "client confidentiality",
        "client confidentiality",
        "accuracy and invented claims",
    ],
}
KNOW_CLAIMS = {"Strategy": 3.4, "Creative": 3.6, "Production": 2.6, "Accounts": 2.3}
SENT_BACK = {
    "Strategy": ["once", "never", "never", "don't know"],
    "Creative": ["several times", "several times", "once"],
    "Production": ["never", "don't know", "once"],
    "Accounts": ["once", "several times", "never"],
}
LEARN = ["hands-on session", "hands-on session", "pairing with a colleague", "written guide"]
AVAILABLE = ["yes", "yes", "yes", "only with two weeks' notice"]

# Free-text answers to question 7, written for the people who left one.
COMMENTS = {
    "Rhys": "I have read the example outputs. Three concepts with the same names for every "
    "trend is a template, not thinking, and I do not want my name on it.",
    "Jordan": "If it writes the first idea, the second idea gets harder to find.",
    "Ben": "I don't use Terminal and I am not sure I want to start.",
    "Tom": "Happy to try it on briefs. Nervous about it writing lines.",
    "Daniel": "We hold retailer sales data under NDA. Where does what I type go?",
    "Jess": "Need to know what I can and cannot paste in before I touch it.",
    "Will": "Not sure what the brand check covers. I send copy to retailers every week.",
    "Grace": "Who holds the API key and who pays for it.",
    "Owen": "I have seen AI invent statistics. Our category is full of made-up numbers already.",
    "Hannah": "How do I know the insight it gives me is real.",
    "Femi": "Half a day is a lot in a launch month.",
    "Ravi": "Keen. Want to see how the trend scoring works under the hood.",
}


def scale(rng: random.Random, centre: float, nudge: int) -> int:
    return max(1, min(5, round(centre + nudge * 0.4 + rng.uniform(-0.8, 0.8))))


def build(seed: int = SEED) -> list[dict]:
    rng = random.Random(seed)
    people, _, confidence = generate_data.build()
    conf0 = {c["name"]: c["week_0"] for c in confidence}
    rows = []
    for p in people:
        name, team, ready = p["name"], p["sub_team"], p["readiness"]
        nudge = ready - 3
        ai_use = {5: "daily", 4: "weekly", 3: "monthly", 2: "monthly", 1: "never"}[ready]
        if ready == 2 and rng.random() < 0.4:
            ai_use = "never"
        rows.append(
            {
                "name": name,
                "q1_sub_team": team,
                "q2_ai_use_now": ai_use,
                "q3_monthly_tasks": "; ".join(TASKS[team]),
                "q4_hours_on_first_drafts": rng.choice(HOURS[team]),
                "q5_terminal_comfort": scale(rng, TERMINAL[team], nudge),
                "q6_trust_cited_draft": scale(rng, 3.0, nudge),
                "q7_biggest_worry": rng.choice(WORRY[team]),
                "q7_comment": COMMENTS.get(name, ""),
                "q8_know_what_fernlow_can_claim": scale(rng, KNOW_CLAIMS[team], nudge // 2),
                "q9_copy_sent_back_for_brand_rule": rng.choice(SENT_BACK[team]),
                "q10_preferred_way_to_learn": rng.choice(LEARN),
                "q11_half_day_in_weeks_2_to_4": rng.choice(AVAILABLE),
                "q12_confidence_live_job": conf0[name],
            }
        )
    fixed = {
        "Rhys": {"q7_biggest_worry": "originality and authorship", "q6_trust_cited_draft": 1},
        "Jordan": {"q7_biggest_worry": "originality and authorship"},
        "Daniel": {"q7_biggest_worry": "client confidentiality"},
        "Jess": {"q7_biggest_worry": "client confidentiality"},
        "Owen": {"q7_biggest_worry": "accuracy and invented claims"},
        "Hannah": {"q7_biggest_worry": "accuracy and invented claims"},
        "Grace": {"q7_biggest_worry": "client confidentiality"},
        "Femi": {"q11_half_day_in_weeks_2_to_4": "only with two weeks' notice"},
        "Ben": {"q5_terminal_comfort": 1},
        "Will": {"q8_know_what_fernlow_can_claim": 1},
    }
    for row in rows:
        row.update(fixed.get(row["name"], {}))
    return rows


def write(path: Path = OUT) -> None:
    rows = build()
    with path.open("w", newline="", encoding="utf-8") as f:
        f.write("# Synthetic data for a fictional team, generated by make_responses.py.\n")
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    write()
    print(f"Wrote {OUT}")
