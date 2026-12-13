import re

from brandworld import config
from brandworld.agents.brand_check import check_text
from brandworld.cli import main
from brandworld.knowledge import load_knowledge

ROOT = config.ROOT


def test_cli_run_writes_markdown(tmp_path):
    code = main(
        [
            "run",
            "--trend",
            "Tiny daily habits",
            "--auto-approve",
            "--out",
            str(tmp_path),
            "--db",
            str(tmp_path / "c.sqlite"),
        ]
    )
    assert code == 0
    folder = next(tmp_path.glob("tiny-daily-habits"))
    for name in (
        "trends.md",
        "concepts.md",
        "synthetic-test.md",
        "brief.md",
        "content-matrix.md",
        "trace.md",
    ):
        assert (folder / name).exists()
    assert "SYNTHETIC" in (folder / "synthetic-test.md").read_text()
    assert "Sources:" in (folder / "brief.md").read_text()


def test_cli_without_approval_does_not_write_brief(tmp_path, monkeypatch):
    monkeypatch.setattr("builtins.input", lambda prompt="": "n")
    code = main(
        ["run", "--trend", "Calm", "--out", str(tmp_path), "--db", str(tmp_path / "c.sqlite")]
    )
    assert code == 2
    folder = next(tmp_path.iterdir())
    assert not (folder / "brief.md").exists()


def _prose_files():
    files = [ROOT / "README.md", ROOT / "SPEC.md", ROOT / "eval" / "rubric.md"]
    files += sorted((ROOT / "skills").glob("*/SKILL.md"))
    files += sorted((ROOT / "knowledge").rglob("*.md"))
    return [f for f in files if f.exists()]


def test_docs_follow_house_style():
    """The repo's own prose obeys the brand rules it enforces: no em dashes, no hype words,
    British spelling. Rules files are excluded because they list the banned words."""
    kb = load_knowledge()
    for path in _prose_files():
        text = path.read_text(encoding="utf-8")
        text = re.sub(r"```.*?```", "", text, flags=re.S)  # ignore code blocks
        text = re.sub(r"`[^`]*`|\"[^\"\n]*\"", "", text)  # quoted examples of banned words are fine
        result = check_text([(path.name, text)], kb)
        allowed = {
            "BR-02",
            "BR-03",
            "BR-07",
        }  # docs may quote banned claims and percentages when explaining them
        problems = [v for v in result.violations if v.rule not in allowed]
        assert not problems, f"{path.relative_to(ROOT)}: {[(v.rule, v.found) for v in problems]}"


def test_readme_says_brand_is_fictional():
    readme = (ROOT / "README.md").read_text(encoding="utf-8").lower()
    assert "fictional" in readme and "synthetic" in readme
