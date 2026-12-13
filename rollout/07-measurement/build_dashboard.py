"""Build the rollout dashboard as one self-contained HTML file (standard library only).

Reads rollout/07-measurement/data/*.csv and writes site/index.html (or --out).

Run: python rollout/07-measurement/build_dashboard.py --out site/index.html
"""

from __future__ import annotations

import argparse
import csv
import html
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "data"
TEAMS = ["Strategy", "Creative", "Production", "Accounts"]
TEAM_LABEL = {
    "Strategy": "Strategy and planning",
    "Creative": "Creative",
    "Production": "Production and PM",
    "Accounts": "Client and account",
}
WEEKS = list(range(1, 9))
AGENTS = [
    ("trends_uses", "Trends"),
    ("concepts_uses", "Concepts"),
    ("synthetic_test_uses", "Synthetic test"),
    ("brief_uses", "Brief"),
]
SERIES = ["var(--s1)", "var(--s2)", "var(--s3)", "var(--s4)"]
INT_FIELDS = {
    "week",
    "sessions_attended",
    "trends_uses",
    "concepts_uses",
    "synthetic_test_uses",
    "brief_uses",
    "briefs_produced",
    "brand_check_blocks",
    "lead",
    "pilot",
    "champion",
    "readiness",
    "week_0",
    "week_4",
    "week_8",
}


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8") as f:
        rows = list(csv.DictReader(line for line in f if not line.startswith("#")))
    return [{k: int(v) if k in INT_FIELDS else v for k, v in r.items()} for r in rows]


def load(data_dir: Path = DATA) -> dict:
    return {
        "people": read_csv(data_dir / "people.csv"),
        "usage": read_csv(data_dir / "weekly_usage.csv"),
        "confidence": read_csv(data_dir / "confidence.csv"),
    }


def summarise(data: dict) -> dict:
    """All the numbers the dashboard shows, in one place so tests can check them."""
    team_of = {p["name"]: p["sub_team"] for p in data["people"]}
    size = defaultdict(int)
    for p in data["people"]:
        size[p["sub_team"]] += 1
    active = defaultdict(int)  # (week, team) -> people with at least one run
    totals = defaultdict(lambda: defaultdict(int))  # week -> field -> sum
    grid = defaultdict(dict)  # name -> week -> runs
    for u in data["usage"]:
        w, team = u["week"], team_of[u["name"]]
        runs = u["concepts_uses"]
        grid[u["name"]][w] = runs
        if runs > 0:
            active[(w, team)] += 1
            active[(w, "All")] += 1
        for key, value in u.items():
            if key not in {"name", "week"}:
                totals[w][key] += value
    conf = {}
    for team in [*TEAMS, "All"]:
        rows = [c for c in data["confidence"] if team == "All" or team_of[c["name"]] == team]
        conf[team] = {
            k: sum(c[k] for c in rows) / len(rows) for k in ("week_0", "week_4", "week_8")
        }
    trained = len({u["name"] for u in data["usage"] if u["sessions_attended"] > 0})
    late = [w for w in WEEKS if w >= 5]
    return {
        "size": dict(size),
        "n": len(data["people"]),
        "active": dict(active),
        "active_share": {
            (w, t): active[(w, t)] / (size[t] if t != "All" else len(data["people"]))
            for w in WEEKS
            for t in [*TEAMS, "All"]
        },
        "totals": {w: dict(totals[w]) for w in WEEKS},
        "grid": dict(grid),
        "confidence": conf,
        "trained": trained,
        "briefs_late": sum(totals[w]["briefs_produced"] for w in late),
        "runs_late": sum(totals[w]["concepts_uses"] for w in late),
        "blocks_late": sum(totals[w]["brand_check_blocks"] for w in late),
    }


# ---------- SVG helpers ----------

W, H = 640, 300
PAD_L, PAD_R, PAD_T, PAD_B = 48, 170, 20, 40


def _x(week: int) -> float:
    """Centre of a week's slot. Slots leave half a slot of room at each end, so the
    first bars never sit on the axis labels."""
    slot = (W - PAD_L - PAD_R) / len(WEEKS)
    return PAD_L + (week - 0.5) * slot


def _y(value: float, top: float) -> float:
    return PAD_T + (1 - value / top) * (H - PAD_T - PAD_B)


def _axes(top: float, ticks: list[float], fmt) -> str:
    parts = []
    for t in ticks:
        y = _y(t, top)
        parts.append(
            f'<line x1="{PAD_L}" x2="{W - PAD_R}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/>'
            f'<text x="{PAD_L - 8}" y="{y + 4:.1f}" class="tick" text-anchor="end">{fmt(t)}</text>'
        )
    for w in WEEKS:
        parts.append(
            f'<text x="{_x(w):.1f}" y="{H - PAD_B + 20}" class="tick" '
            f'text-anchor="middle">Wk {w}</text>'
        )
    return "".join(parts)


def _dip_band(label: str) -> str:
    x0 = (_x(4) + _x(5)) / 2
    x1 = (_x(5) + _x(6)) / 2
    return (
        f'<rect x="{x0:.1f}" y="{PAD_T}" width="{x1 - x0:.1f}" '
        f'height="{H - PAD_T - PAD_B}" class="band"/>'
        f'<text x="{(x0 + x1) / 2:.1f}" y="{PAD_T + 12}" class="note" '
        f'text-anchor="middle">{html.escape(label)}</text>'
    )


def line_chart(series: list[tuple[str, list[float]]], top: float, fmt, title: str) -> str:
    body = [_axes(top, [top * i / 4 for i in range(5)], fmt), _dip_band("Week 5 dip")]
    ends = []
    for i, (name, values) in enumerate(series):
        colour = SERIES[i]
        pts = " ".join(f"{_x(w):.1f},{_y(v, top):.1f}" for w, v in zip(WEEKS, values, strict=True))
        body.append(f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="2"/>')
        for w, v in zip(WEEKS, values, strict=True):
            body.append(
                f'<circle cx="{_x(w):.1f}" cy="{_y(v, top):.1f}" r="4" fill="{colour}" '
                f'class="dot"><title>{html.escape(name)}, week {w}: {fmt(v)}</title></circle>'
            )
        ends.append([_y(values[-1], top), name, colour, values[-1]])
    # Direct labels at line ends, nudged apart so they never overlap.
    ends.sort()
    for i in range(1, len(ends)):
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 14)
    for y, name, colour, v in ends:
        body.append(
            f'<rect x="{_x(8) + 10:.1f}" y="{y - 5:.1f}" width="10" height="10" rx="2" '
            f'fill="{colour}"/><text x="{_x(8) + 24:.1f}" y="{y + 4:.1f}" class="lab">'
            f"{html.escape(name)} {fmt(v)}</text>"
        )
    return _svg(title, "".join(body))


def grouped_bars(series: list[tuple[str, list[float]]], title: str) -> str:
    top = max(max(v) for _, v in series)
    top = ((int(top) // 20) + 1) * 20
    body = [_axes(top, [top * i / 4 for i in range(5)], lambda t: f"{t:.0f}")]
    slot = (W - PAD_L - PAD_R) / len(WEEKS)
    bar = min(14, (slot * 0.8) / len(series) - 2)
    group = len(series) * (bar + 2) - 2
    for i, (name, values) in enumerate(series):
        for w, v in zip(WEEKS, values, strict=True):
            x = _x(w) - group / 2 + i * (bar + 2)
            y = _y(v, top)
            h = max(0.0, H - PAD_B - y)
            body.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar:.1f}" height="{h:.1f}" rx="2" '
                f'fill="{SERIES[i]}" class="bar"><title>{html.escape(name)}, week {w}: '
                f"{v:.0f}</title></rect>"
            )
    legend = "".join(
        f'<rect x="{W - PAD_R + 16}" y="{PAD_T + i * 18}" width="10" height="10" rx="2" '
        f'fill="{SERIES[i]}"/><text x="{W - PAD_R + 32}" y="{PAD_T + i * 18 + 9}" '
        f'class="lab">{html.escape(name)}</text>'
        for i, (name, _) in enumerate(series)
    )
    return _svg(title, "".join(body) + legend)


def confidence_chart(conf: dict) -> str:
    rows = [*TEAMS, "All"]
    w, row_h, left, right = 640, 34, 170, 40
    h = 40 + row_h * len(rows)

    def cx(v: float) -> float:
        return left + (v - 1) / 4 * (w - left - right)

    body = []
    for s in range(1, 6):
        body.append(
            f'<line x1="{cx(s):.1f}" x2="{cx(s):.1f}" y1="20" y2="{h - 20}" class="grid"/>'
            f'<text x="{cx(s):.1f}" y="{h - 4}" class="tick" text-anchor="middle">{s}</text>'
        )
    for i, team in enumerate(rows):
        y = 34 + i * row_h
        c = conf[team]
        label = TEAM_LABEL.get(team, "Whole team")
        body.append(
            f'<text x="{left - 12}" y="{y + 4}" class="lab" text-anchor="end">{label}</text>'
        )
        body.append(
            f'<line x1="{cx(c["week_0"]):.1f}" x2="{cx(c["week_8"]):.1f}" y1="{y}" y2="{y}" '
            f'class="track"/>'
        )
        for key, cls, name in (
            ("week_0", "c0", "Week 0"),
            ("week_4", "c4", "Week 4"),
            ("week_8", "c8", "Week 8"),
        ):
            body.append(
                f'<circle cx="{cx(c[key]):.1f}" cy="{y}" r="6" class="{cls} dot">'
                f"<title>{label}, {name}: {c[key]:.2f}</title></circle>"
            )
    legend = (
        '<circle cx="180" cy="10" r="5" class="c0"/><text x="190" y="14" class="lab">Week 0</text>'
        '<circle cx="260" cy="10" r="5" class="c4"/><text x="270" y="14" class="lab">Week 4</text>'
        '<circle cx="340" cy="10" r="5" class="c8"/><text x="350" y="14" class="lab">Week 8</text>'
    )
    return (
        f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Mean confidence by sub-team">'
        f"{legend}{''.join(body)}</svg>"
    )


def heatmap(people: list[dict], grid: dict) -> str:
    cell, left, gap = 22, 120, 2
    order = sorted(people, key=lambda p: (TEAMS.index(p["sub_team"]), -p["lead"], p["name"]))
    rows, y = [], 24
    current = None
    for p in order:
        if p["sub_team"] != current:
            current = p["sub_team"]
            rows.append(f'<text x="0" y="{y + 14}" class="lab strong">{TEAM_LABEL[current]}</text>')
            y += cell
        tag = " (champion)" if p["champion"] else ""
        rows.append(
            f'<text x="{left - 8}" y="{y + 15}" class="tick" text-anchor="end">'
            f"{html.escape(p['name'])}{tag}</text>"
        )
        for w in WEEKS:
            runs = grid[p["name"]].get(w, 0)
            level = min(runs, 4)
            rows.append(
                f'<rect x="{left + (w - 1) * (cell + gap)}" y="{y}" width="{cell}" '
                f'height="{cell}" rx="3" class="h{level}"><title>{html.escape(p["name"])}, '
                f"week {w}: {runs} run(s)</title></rect>"
            )
        y += cell + gap
    head = "".join(
        f'<text x="{left + (w - 1) * (cell + gap) + cell / 2}" y="14" class="tick" '
        f'text-anchor="middle">{w}</text>'
        for w in WEEKS
    )
    width = left + len(WEEKS) * (cell + gap) + 220
    key = "".join(
        f'<rect x="{left + 8 * (cell + gap) + 20}" y="{30 + i * 20}" width="14" height="14" '
        f'rx="3" class="h{i}"/><text x="{left + 8 * (cell + gap) + 40}" y="{42 + i * 20}" '
        f'class="tick">{label}</text>'
        for i, label in enumerate(["no runs", "1 run", "2 runs", "3 runs", "4 or more"])
    )
    return (
        f'<svg viewBox="0 0 {width} {y + 10}" role="img" '
        f'aria-label="Runs per person per week">{head}{"".join(rows)}{key}</svg>'
    )


def _svg(title: str, body: str) -> str:
    return f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(title)}">{body}</svg>'


def _table(head: list[str], rows: list[list[object]]) -> str:
    th = "".join(f"<th>{html.escape(h)}</th>" for h in head)
    tr = "".join(
        "<tr>" + "".join(f"<td>{html.escape(str(c))}</td>" for c in r) + "</tr>" for r in rows
    )
    return f"<table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>"


CSS = """
.viz-root{color-scheme:light;--bg:#ffffff;--text:#191919;--muted:#666666;--grid:#e6e6e6;
--s1:#257de0;--s2:#f47230;--s3:#00b894;--s4:#f2a600;--band:#f4f4f4;
--h0:#efefef;--h1:#b6d5f8;--h2:#6aabf1;--h3:#257de0;--h4:#0f4a96;
font-family:system-ui,-apple-system,"Segoe UI",sans-serif;background:var(--bg);color:var(--text);
margin:0;padding:24px;line-height:1.45}
@media (prefers-color-scheme:dark){.viz-root{color-scheme:dark;--bg:#191919;--text:#efefef;
--muted:#9c9c9c;--grid:#333333;--s1:#338ced;--s2:#e76624;--s3:#00a888;--s4:#d28e05;--band:#242424;
--h0:#2a2a2a;--h1:#1757ac;--h2:#2370cd;--h3:#519ced;--h4:#9dc8f7}}
main{max-width:980px;margin:0 auto}
h1{font-size:1.6rem;margin:0 0 4px} h2{font-size:1.1rem;margin:32px 0 4px}
p.lede,p.note{color:var(--muted);margin:4px 0 12px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:20px 0}
.tile{border:1px solid var(--grid);border-radius:8px;padding:12px 14px}
.tile .v{font-size:1.7rem;font-weight:600} .tile .k{color:var(--muted);font-size:.85rem}
svg{width:100%;height:auto;display:block;margin:8px 0}
svg text{font-size:12px;fill:var(--text)} svg .tick{fill:var(--muted);font-size:11px}
svg .note{fill:var(--muted);font-size:11px} svg .strong{font-weight:600}
svg .grid{stroke:var(--grid);stroke-width:1} svg .band{fill:var(--band)}
svg .dot{stroke:var(--bg);stroke-width:2} svg .bar:hover,svg .dot:hover{opacity:.8}
svg .track{stroke:var(--grid);stroke-width:4;stroke-linecap:round}
svg .c0{fill:var(--h1)} svg .c4{fill:var(--h3)} svg .c8{fill:var(--h4)}
svg .h0{fill:var(--h0)} svg .h1{fill:var(--h1)} svg .h2{fill:var(--h2)}
svg .h3{fill:var(--h3)} svg .h4{fill:var(--h4)}
details{margin:8px 0 0} summary{cursor:pointer;color:var(--muted)}
table{border-collapse:collapse;font-size:.85rem;margin:8px 0}
th,td{border-bottom:1px solid var(--grid);padding:4px 10px;text-align:right}
th:first-child,td:first-child{text-align:left}
footer{color:var(--muted);font-size:.85rem;margin-top:40px}
"""


def render(data: dict) -> str:
    s = summarise(data)
    t = s["totals"]
    pct = lambda v: f"{v * 100:.0f}%"  # noqa: E731
    active_series = [(team, [s["active_share"][(w, team)] for w in WEEKS]) for team in TEAMS]
    agent_series = [(label, [t[w][key] for w in WEEKS]) for key, label in AGENTS]
    output_series = [
        ("Briefs released", [t[w]["briefs_produced"] for w in WEEKS]),
        ("Brand-check blocks", [t[w]["brand_check_blocks"] for w in WEEKS]),
    ]
    conf = s["confidence"]["All"]
    a8 = s["active"].get((8, "All"), 0)
    tiles = [
        (f"{s['trained']} of {s['n']}", "attended a half-day session"),
        (f"{a8} of {s['n']}", "ran the system in week 8"),
        (str(s["briefs_late"]), "briefs released, weeks 5 to 8"),
        (
            f"{s['blocks_late'] / max(1, s['runs_late']):.2f}",
            f"blocks per run, weeks 5 to 8 ({s['blocks_late']} in {s['runs_late']} runs)",
        ),
        (
            f"{conf['week_0']:.1f} to {conf['week_8']:.1f}",
            "mean confidence (1 to 5), week 0 to week 8",
        ),
    ]
    tiles_html = "".join(
        f'<div class="tile"><div class="v">{html.escape(v)}</div>'
        f'<div class="k">{html.escape(k)}</div></div>'
        for v, k in tiles
    )
    weekly_rows = [
        [
            f"Week {w}",
            s["active"].get((w, "All"), 0),
            *[s["active"].get((w, team), 0) for team in TEAMS],
            t[w]["trends_uses"],
            t[w]["concepts_uses"],
            t[w]["synthetic_test_uses"],
            t[w]["brief_uses"],
            t[w]["briefs_produced"],
            t[w]["brand_check_blocks"],
        ]
        for w in WEEKS
    ]
    weekly_table = _table(
        [
            "Week",
            "Active",
            *[f"{TEAM_LABEL[x]} ({s['size'][x]})" for x in TEAMS],
            "Trends",
            "Concepts",
            "Synthetic test",
            "Brief",
            "Briefs released",
            "Blocks",
        ],
        weekly_rows,
    )
    conf_table = _table(
        ["Sub-team", "Week 0", "Week 4", "Week 8"],
        [
            [
                TEAM_LABEL.get(k, "Whole team"),
                *(f"{v[x]:.2f}" for x in ("week_0", "week_4", "week_8")),
            ]
            for k, v in s["confidence"].items()
        ],
    )
    return f"""<!DOCTYPE html>
<html lang="en-GB"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Fernlow brand-world-agents rollout: 8-week dashboard</title>
<style>{CSS}</style></head>
<body class="viz-root"><main>
<h1>Fernlow brand-world-agents rollout: 8-week dashboard</h1>
<p class="lede">Synthetic data for a fictional 40-person team; nobody was measured.
Use is counted from the trace.md files each run writes to the team's shared outputs folder.</p>
<div class="tiles">{tiles_html}</div>

<h2>Who is using it each week</h2>
<p class="note">Share of each sub-team with at least one run that week. Creative lags throughout;
everyone dips in week 5 (spring range sign-off, and false-positive blocks once everyone was
in live mode). The creative clinic ran in week 6.</p>
{line_chart(active_series, 1.0, pct, "Weekly active share by sub-team")}

<h2>Use by agent</h2>
<p class="note">Steps recorded in trace.md. A brief step only appears when a person approved
the concept, so the gap between synthetic test and brief is the human "no".</p>
{grouped_bars(agent_series, "Weekly uses by agent")}

<h2>Briefs released and brand-check blocks</h2>
<p class="note">Training weeks run offline, where the exercises produce blocks on purpose and
no brief counts as released. From week 5 nearly all runs are live.</p>
{grouped_bars(output_series, "Briefs released and blocks per week")}

<h2>Confidence</h2>
<p class="note">Mean answer to "I could use the system on a live job without help", 1 to 5.</p>
{confidence_chart(s["confidence"])}

<h2>Runs per person per week</h2>
{heatmap(data["people"], s["grid"])}

<h2>Data tables</h2>
<details open><summary>Weekly totals</summary>{weekly_table}</details>
<details><summary>Confidence by sub-team</summary>{conf_table}</details>
<footer>Built by rollout/07-measurement/build_dashboard.py from the CSV files in
rollout/07-measurement/data/. Fernlow is a fictional brand.</footer>
</main></body></html>
"""


def build(data_dir: Path = DATA, out: Path = Path("site/index.html")) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(load(data_dir)), encoding="utf-8")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the rollout dashboard.")
    parser.add_argument("--data", default=str(DATA))
    parser.add_argument("--out", default="site/index.html")
    args = parser.parse_args(argv)
    path = build(Path(args.data), Path(args.out))
    print(f"Dashboard written to {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
