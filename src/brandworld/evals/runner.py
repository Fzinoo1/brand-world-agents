"""Run the eval set, write results, and gate on the saved baseline.

    python -m brandworld.evals.runner              # run and compare to baseline (make eval)
    python -m brandworld.evals.runner --update-baseline
    python -m brandworld.evals.runner --judge      # also ask the LLM judge (needs a key)

Exit code 1 if any aggregate or per-case score is below the baseline for this model."""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

import yaml

from .. import config
from ..knowledge import load_knowledge
from ..llm import Model, get_model
from ..orchestrator import run_flow
from .checks import CRITERIA, score_case
from .judge import get_judge, judge_case

TOLERANCE = 1e-6


def load_cases(path: Path | None = None) -> list[dict]:
    data = yaml.safe_load((path or config.EVAL_DIR / "cases.yaml").read_text(encoding="utf-8"))
    defaults = data.get("defaults", {})
    return [{**defaults, **case} for case in data["cases"]]


def run_cases(cases: list[dict], model: Model, judge: Model | None = None) -> dict:
    kb = load_knowledge()
    results = []
    for case in cases:
        started = time.perf_counter()
        state = run_flow(
            case.get("trend"),
            auto_approve=True,
            db_path=":memory:",
            model=model,
            kb=kb,
            thread_id=case["id"],
        )
        scored = score_case(state, case, kb)
        entry = {
            "id": case["id"],
            "tags": case.get("tags", []),
            "status": state.get("status"),
            "scores": scored["scores"],
            "details": scored["details"],
            "revisions": state.get("concept_revisions", 0) + state.get("brief_revisions", 0),
            "seconds": round(time.perf_counter() - started, 3),
        }
        if judge is not None:
            verdict = judge_case(state, scored["scores"], judge)
            entry["judge"] = {"model": judge.name, **verdict.model_dump()}
        results.append(entry)
    aggregate = {c: round(sum(r["scores"][c] for r in results) / len(results), 4) for c in CRITERIA}
    aggregate["overall"] = round(sum(aggregate[c] for c in CRITERIA) / len(CRITERIA), 4)
    return {
        "model": model.name,
        "n_cases": len(results),
        "aggregate": aggregate,
        "completed": sum(1 for r in results if r["status"] == "complete"),
        "cases_needing_revision": sum(1 for r in results if r["revisions"]),
        "cases": results,
    }


def compare_to_baseline(run: dict, baseline: dict) -> list[str]:
    """Return a list of regressions (empty means pass)."""
    problems = []
    base = baseline.get(run["model"])
    if base is None:
        return []
    for crit, value in base["aggregate"].items():
        now = run["aggregate"].get(crit, 0.0)
        if now < value - TOLERANCE:
            problems.append(f"aggregate {crit}: {now:.4f} < baseline {value:.4f}")
    current = {c["id"]: c["scores"] for c in run["cases"]}
    for case_id, scores in base["cases"].items():
        if case_id not in current:
            problems.append(f"{case_id}: missing from this run")
            continue
        for crit, value in scores.items():
            now = current[case_id].get(crit, 0.0)
            if now < value - TOLERANCE:
                problems.append(f"{case_id} {crit}: {now:.4f} < baseline {value:.4f}")
    return problems


def baseline_entry(run: dict) -> dict:
    return {
        "aggregate": run["aggregate"],
        "cases": {c["id"]: c["scores"] for c in run["cases"]},
    }


def results_md(run: dict, problems: list[str]) -> str:
    agg = run["aggregate"]
    lines = [
        "# Eval results",
        "",
        f"- Model: `{run['model']}`",
        f"- Cases: {run['n_cases']} ({run['completed']} completed, {run['cases_needing_revision']} needed a brand-check revision)",
        f"- Baseline check: {'PASS' if not problems else 'FAIL'}",
        "",
        "| Criterion | Mean score (0 to 1) |",
        "|---|---|",
        *[f"| {k} | {v:.3f} |" for k, v in agg.items()],
        "",
        "| Case | Status | On-brand | Grounded | Useful | Distinct |",
        "|---|---|---|---|---|---|",
    ]
    for c in run["cases"]:
        s = c["scores"]
        lines.append(
            f"| {c['id']} | {c['status']} | {s['on_brand']:.2f} | {s['grounded']:.2f} | {s['useful']:.2f} | {s['distinct']:.2f} |"
        )
    if problems:
        lines += ["", "## Regressions", "", *[f"- {p}" for p in problems]]
    return "\n".join(lines) + "\n"


def write_judge_csv(run: dict, path: Path) -> None:
    with path.open("w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["case_id", "criterion", "judge_score", "judge_model"])
        for c in run["cases"]:
            if "judge" not in c:
                continue
            for crit in CRITERIA:
                writer.writerow([c["id"], crit, c["judge"][crit], c["judge"]["model"]])


def write_review_template(run: dict, path: Path) -> None:
    with path.open("w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["case_id", "criterion", "human_score", "reviewer", "notes"])
        for c in run["cases"]:
            for crit in CRITERIA:
                writer.writerow([c["id"], crit, "", "", ""])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the brandworld eval set")
    parser.add_argument("--update-baseline", action="store_true")
    parser.add_argument(
        "--judge", action="store_true", help="Use the LLM judge (needs ANTHROPIC_API_KEY)"
    )
    parser.add_argument("--baseline", default=str(config.EVAL_DIR / "baseline.json"))
    parser.add_argument("--results", default=str(config.EVAL_DIR / "results"))
    args = parser.parse_args(argv)

    model = get_model("agent")
    judge = get_judge(args.judge and config.use_live_model())
    run = run_cases(load_cases(), model, judge)

    baseline_path = Path(args.baseline)
    baseline = json.loads(baseline_path.read_text()) if baseline_path.exists() else {}
    if args.update_baseline:
        baseline[run["model"]] = baseline_entry(run)
        baseline_path.write_text(json.dumps(baseline, indent=2) + "\n")
        print(f"Baseline for {run['model']} written to {baseline_path}")
        problems: list[str] = []
    else:
        problems = compare_to_baseline(run, baseline)
        if run["model"] not in baseline:
            print(
                f"No baseline for model {run['model']}; run with --update-baseline to create one."
            )

    out = Path(args.results)
    out.mkdir(parents=True, exist_ok=True)
    (out / "latest.json").write_text(json.dumps(run, indent=2) + "\n")
    (out / "latest.md").write_text(results_md(run, problems))
    write_judge_csv(run, out / "judge_scores.csv")
    write_review_template(run, out / "human_review_template.csv")

    agg = run["aggregate"]
    print(f"model={run['model']} cases={run['n_cases']} completed={run['completed']}")
    print("  ".join(f"{k}={v:.3f}" for k, v in agg.items()))
    if problems:
        print("REGRESSIONS:")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("Baseline check: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
