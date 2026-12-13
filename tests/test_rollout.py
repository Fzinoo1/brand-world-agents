"""Tests for the rollout pack in rollout/: data, dashboard, trace counter, copy checker and
the pack's own writing rules."""

from __future__ import annotations

import csv
import importlib.util
import re
import shlex
import sys
from pathlib import Path

import pytest

from brandworld import config
from brandworld.agents.brand_check import check_text
from brandworld.cli import build_parser

ROOT = config.ROOT
ROLLOUT = ROOT / "rollout"
MEASURE = ROLLOUT / "07-measurement"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


gen = _load("generate_data", MEASURE / "generate_data.py")
dash = _load("build_dashboard", MEASURE / "build_dashboard.py")
traces = _load("count_traces", MEASURE / "count_traces.py")
responses = _load("make_responses", ROLLOUT / "02-readiness" / "make_responses.py")
check_copy = _load("check_copy", ROLLOUT / "tools" / "check_copy.py")


@pytest.fixture(scope="module")
def data():
    return dash.load()


@pytest.fixture(scope="module")
def summary(data):
    return dash.summarise(data)


# ---------- dataset ----------


def test_team_shape(data):
    people = data["people"]
    assert len(people) == 40
    sizes = {t: sum(p["sub_team"] == t for p in people) for t in dash.TEAMS}
    assert sizes == {"Strategy": 14, "Creative": 12, "Production": 8, "Accounts": 6}
    assert sum(p["lead"] for p in people) == 4
    assert {p["name"] for p in people if p["pilot"]} == {
        "Sam",
        "Aisha",
        "Nadia",
        "Lewis",
        "Liam",
        "Lucy",
    }
    assert {p["name"] for p in people if p["champion"]} == {
        "Sam",
        "Aisha",
        "Nadia",
        "Chloe",
        "Liam",
        "Lucy",
    }
    assert len({p["name"] for p in people}) == 40


def test_weekly_rows_complete(data):
    usage = data["usage"]
    assert len(usage) == 320
    assert {(u["name"], u["week"]) for u in usage} == {
        (p["name"], w) for p in data["people"] for w in range(1, 9)
    }
    for u in usage:
        # A brief step only follows a synthetic test, which only follows concepts.
        assert u["brief_uses"] <= u["synthetic_test_uses"] <= u["concepts_uses"]
        assert u["briefs_produced"] <= max(u["brief_uses"], 1)


def test_everyone_attended_a_session(summary):
    assert summary["trained"] == 40


def test_committed_csvs_match_generator(tmp_path):
    gen.write(tmp_path)
    for name in ("people.csv", "weekly_usage.csv", "confidence.csv"):
        assert (tmp_path / name).read_text() == (MEASURE / "data" / name).read_text(), name


def test_generator_is_deterministic():
    assert gen.build() == gen.build()
    assert gen.build(seed=1) != gen.build()


def test_story_shape(summary):
    """The week-5 dip and the lagging creative sub-team described in the readouts."""
    active = summary["active"]
    total = {w: active[(w, "All")] for w in range(1, 9)}
    assert total[5] < total[4] and total[5] < total[6]
    share = summary["active_share"]
    for w in range(5, 9):
        others = [share[(w, t)] for t in dash.TEAMS if t != "Creative"]
        assert share[(w, "Creative")] <= min(others)
    conf = summary["confidence"]
    gains = {t: conf[t]["week_8"] - conf[t]["week_0"] for t in dash.TEAMS}
    assert gains["Creative"] == min(gains.values())


def test_readouts_quote_the_data(summary, data):
    readout = (MEASURE / "readout-week-8.md").read_text()
    a8 = summary["active"][(8, "All")]
    assert f"{a8} of 40" in readout
    assert str(summary["briefs_late"]) in readout
    conf = summary["confidence"]["All"]
    assert f"{conf['week_0']:.2f}" in readout and f"{conf['week_8']:.2f}" in readout
    creative8 = summary["active"][(8, "Creative")]
    assert f"{creative8} of 12" in readout
    update = (ROLLOUT / "06-comms" / "week-4-update.md").read_text()
    assert f"{summary['active'][(4, 'All')]} of you ran the system" in update
    assert f"{summary['confidence']['All']['week_4']:.2f}" in update


def test_readiness_responses(data):
    rows = list(
        csv.DictReader(
            line
            for line in (ROLLOUT / "02-readiness" / "responses.csv").open()
            if not line.startswith("#")
        )
    )
    assert len(rows) == 40
    assert len([c for c in rows[0] if c.startswith("q")]) == 13  # 12 questions, q7 has a comment
    week0 = {c["name"]: c["week_0"] for c in data["confidence"]}
    assert all(int(r["q12_confidence_live_job"]) == week0[r["name"]] for r in rows)
    assert responses.build() == responses.build()


def test_survey_has_twelve_questions():
    text = (ROLLOUT / "02-readiness" / "survey.md").read_text()
    assert re.findall(r"^\*\*(\d+)\.", text, re.M) == [str(i) for i in range(1, 13)]


# ---------- dashboard ----------


def test_dashboard_builds(tmp_path):
    out = dash.build(out=tmp_path / "index.html")
    html = out.read_text()
    assert html.startswith("<!DOCTYPE html>")
    assert html.count("Synthetic data") == 1
    for label in dash.TEAM_LABEL.values():
        assert label in html
    assert "Week 5 dip" in html
    assert html.count("<svg") == 5
    assert "<title>" in html  # hover text on marks


def test_dashboard_cli(tmp_path):
    assert dash.main(["--out", str(tmp_path / "site" / "index.html")]) == 0
    assert (tmp_path / "site" / "index.html").exists()


# ---------- trace counter ----------


def test_count_traces_on_shipped_examples():
    totals = traces.count_folder(ROOT / "examples")
    counts = totals["(no name folder)"]
    # Two full runs; the zero-waste run was blocked once at concepts and once at the brief.
    assert counts["concepts_uses"] == 2
    assert counts["brief_uses"] == 2
    assert counts["brand_check_blocks"] == 2
    assert counts["briefs_produced"] == 2


def test_count_traces_per_person(tmp_path):
    from brandworld.cli import main

    for name, trend in (("aisha", "Calm"), ("liam", "Refills that cut plastic by 95%")):
        out = str(tmp_path / name)
        main(["run", "--trend", trend, "--auto-approve", "--out", out, "--db", ":memory:"])
    totals = traces.count_folder(tmp_path)
    assert totals["aisha"]["brand_check_blocks"] == 0
    assert totals["liam"]["brand_check_blocks"] == 2
    assert totals["liam"]["concepts_uses"] == 1  # the revision is not a second use


# ---------- copy checker ----------


@pytest.mark.parametrize(
    "text,headline,passed",
    [
        ("Same clean, 80% less plastic per refill.", False, True),
        ("Refills that cut plastic by 95%", False, False),
        ("Do not say eco-friendly.", False, False),  # the documented false positive
        ("Lasts for years.", False, True),  # the documented miss
        ("Your bin will notice!", False, True),
        ("Your bin will notice!", True, False),
    ],
)
def test_check_copy(text, headline, passed):
    assert check_copy.check(text, headline=headline)[0] is passed


def test_check_copy_exit_codes(tmp_path, capsys):
    assert check_copy.main(["Keep the bottle. Refill the habit."]) == 0
    email = tmp_path / "email.txt"
    email.write_text("Our ultimate refill — now in fern green.")
    assert check_copy.main(["--file", str(email)]) == 1
    out = capsys.readouterr().out
    assert "BR-01 'ultimate'" in out and "BR-04" in out


# ---------- the pack's own writing ----------


def _pack_docs() -> list[Path]:
    return sorted(ROLLOUT.rglob("*.md"))


EXTRA_HYPE = ["seamless", "supercharge", "game changer", "cutting edge", "unlock", "empower"]
PLACEHOLDERS = [
    "[insert",
    "TBC",
    "TODO",
    "adapt as needed",
    "lorem",
    "<first name>",
    "<your",
    "<name>",
]
MONTHS = "January|February|March|April|June|July|August|September|October|November|December"


def _prose(text: str) -> str:
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"\]\([^)]*\)", "]", text)  # link targets are paths, not prose
    return re.sub(r"`[^`]*`|\"[^\"\n]*\"", "", text)


@pytest.mark.parametrize("path", _pack_docs(), ids=lambda p: str(p.relative_to(ROLLOUT)))
def test_pack_follows_house_style(path, kb):
    """Each page passes the brand check it teaches. Banned words may appear only inside
    quotes or code, as exercise material."""
    text = path.read_text(encoding="utf-8")
    prose = _prose(text)
    result = check_text([(path.name, prose)], kb)
    problems = [v for v in result.violations if v.rule not in {"BR-02", "BR-03", "BR-07"}]
    assert not problems, [(v.rule, v.found) for v in problems]
    low = prose.lower()
    assert not [w for w in EXTRA_HYPE if w in low]
    assert "—" not in prose


@pytest.mark.parametrize("path", _pack_docs(), ids=lambda p: str(p.relative_to(ROLLOUT)))
def test_pack_has_no_placeholders_or_dates(path):
    text = path.read_text(encoding="utf-8")
    if path.name == "SPEC.md":
        return  # the spec describes the rules, so it names some of these words
    assert not [p for p in PLACEHOLDERS if p in text]
    assert not re.search(rf"\b\d{{1,2}} ({MONTHS})\b|\b({MONTHS}) \d", text)
    assert not re.search(r"\b20[2-3]\d\b", text)


def test_synthetic_label_once_per_file():
    for path in _pack_docs():
        text = path.read_text(encoding="utf-8")
        assert len(re.findall(r"^(> )?Synthetic (data|scenario):", text, re.M)) <= 1, path
    for csv_path in ROLLOUT.rglob("*.csv"):
        lines = csv_path.read_text().splitlines()
        assert lines[0].startswith("# Synthetic data")
        assert sum("Synthetic" in line for line in lines) == 1


def test_fictional_said_once_at_top_of_readme():
    text = (ROLLOUT / "README.md").read_text()
    assert text.count("fictional") == 1
    assert text.index("fictional") < 300


def _commands() -> list[str]:
    found = []
    for path in _pack_docs():
        for block in re.findall(r"```(?:bash)?\n(.*?)```", path.read_text(), re.S):
            for line in block.splitlines():
                line = line.strip()
                if line.startswith(("brandworld ", "python rollout/")):
                    found.append(re.split(r"\s[|>]\s", line)[0])
    return found


def test_quoted_commands_parse():
    commands = _commands()
    assert len(commands) > 30
    parser = build_parser()
    copy_parser_errors = []
    for command in commands:
        args = shlex.split(command, comments=True)
        if args[0] == "brandworld":
            parser.parse_args(args[1:])  # raises SystemExit on a bad command
        else:
            script = ROOT / args[1]
            assert script.exists(), command
            if script.name == "check_copy.py":
                try:
                    check_copy.main(args[2:]) if "--file" not in args else None
                except SystemExit as exc:  # parser error
                    copy_parser_errors.append((command, exc))
    assert not copy_parser_errors


def test_main_readme_links_the_pack():
    assert "rollout/README.md" in (ROOT / "README.md").read_text()
