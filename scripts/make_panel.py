"""Generate data/audience_panel.csv: 120 synthetic respondents. Seeded, so it is reproducible.

Every row is invented. Respondents are drawn around the four segment centroids with noise,
so the grouping step has something real to recover, but no real person is represented."""

from __future__ import annotations

import csv
import random
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ATTRS = ["price_sensitivity", "eco_motivation", "convenience_need", "design_interest", "scepticism"]
MIX = {"busy-practicals": 38, "committed-greens": 25, "home-aesthetes": 29, "sceptical-savers": 28}
REGIONS = [
    "London",
    "South East",
    "North West",
    "Scotland",
    "Wales",
    "Midlands",
    "Yorkshire",
    "South West",
]
AGE_BANDS = ["18-24", "25-34", "35-44", "45-54", "55-64", "65+"]
CHANNELS = ["supermarket", "online grocery", "discounter", "independent shop", "subscription"]


def main() -> None:
    rng = random.Random(20261213)
    rows = []
    n = 0
    for seg_id, count in MIX.items():
        seg = yaml.safe_load((ROOT / "knowledge" / "audiences" / f"{seg_id}.yaml").read_text())
        for _ in range(count):
            n += 1
            row = {
                "respondent_id": f"R{n:03d}",
                "age_band": rng.choice(AGE_BANDS),
                "region": rng.choice(REGIONS),
            }
            row["household_size"] = rng.randint(1, 5)
            row["shopping_channel"] = rng.choice(CHANNELS)
            for attr in ATTRS:
                value = seg["centroid"][attr] + rng.choice([-1, 0, 0, 0, 1])
                row[attr] = max(1, min(5, value))
            row["preferred_format"] = rng.choice(seg["preferred_formats"])
            rows.append(row)
    rng.shuffle(rows)
    out = ROOT / "data" / "audience_panel.csv"
    with out.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {len(rows)} synthetic rows to {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
