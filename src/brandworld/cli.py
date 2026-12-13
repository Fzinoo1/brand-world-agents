"""Command line: brandworld run | trends | content-engine | mcp."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import config


def _ask(payload: dict) -> dict:
    print("\n--- Human approval needed ---")
    print(f"Recommended concept: {payload['concept']} ({payload['concept_id']})")
    print(f"Line: {payload['line']}")
    print(f"Synthetic averages ({payload['label']}): {json.dumps(payload['averages'])}")
    answer = input("Approve this concept for the brief? [y/N] ").strip().lower()
    return {"approved": answer in {"y", "yes"}, "by": "cli"}


def cmd_run(args: argparse.Namespace) -> int:
    from .orchestrator import run_flow
    from .render import write_outputs

    state = run_flow(
        args.trend,
        auto_approve=args.auto_approve,
        approve_fn=_ask,
        thread_id=args.thread_id,
        db_path=args.db,
    )
    folder = write_outputs(state, Path(args.out))
    print(f"Status: {state['status']}  (model: {state['model']}, thread: {state['thread_id']})")
    print(f"Outputs written to {folder}")
    return 0 if state["status"] == "complete" else 2


def cmd_trends(args: argparse.Namespace) -> int:
    from .agents import trends
    from .knowledge import load_knowledge
    from .llm import get_model
    from .render import trends_md

    report = trends.run(get_model(), load_knowledge(), Path(args.notes), args.trend)
    print(trends_md(report))
    return 0


def cmd_content_engine(args: argparse.Namespace) -> int:
    from .content_engine import grouping_md, run_content_engine

    result = run_content_engine(Path(args.csv), Path(args.out), args.trend)
    print(grouping_md(result["groups"], sum(len(g.members) for g in result["groups"])))
    print(f"Status: {result['state']['status']}. Outputs written to {result['folder']}")
    return 0


def cmd_mcp(_: argparse.Namespace) -> int:
    from .mcp_server import main as serve

    serve()
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="brandworld", description="Fernlow brand world agents (fictional brand)."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser(
        "run", help="Run the whole flow: trends, concepts, synthetic test, approval, brief"
    )
    run.add_argument(
        "--trend", help="A trend to build from. If omitted, the top-ranked trend note is used."
    )
    run.add_argument("--auto-approve", action="store_true", help="Skip the human approval prompt")
    run.add_argument("--out", default="outputs", help="Output folder (default: outputs)")
    run.add_argument("--thread-id", help="Checkpoint thread id, to resume or inspect a run")
    run.add_argument(
        "--db", default=str(config.DEFAULT_CHECKPOINT_DB), help="SQLite checkpoint file"
    )
    run.set_defaults(func=cmd_run)

    trends = sub.add_parser("trends", help="Rank the trend notes only")
    trends.add_argument("--notes", default=str(config.TREND_NOTES_DIR))
    trends.add_argument("--trend", help="Optional extra trend to include")
    trends.set_defaults(func=cmd_trends)

    ce = sub.add_parser(
        "content-engine", help="Synthetic CSV -> audience groups -> brief -> content matrix"
    )
    ce.add_argument("--csv", default=str(config.PANEL_CSV))
    ce.add_argument("--out", default="outputs")
    ce.add_argument("--trend", help="Optional trend; defaults to the top-ranked note")
    ce.set_defaults(func=cmd_content_engine)

    mcp = sub.add_parser("mcp", help="Serve the knowledge base and skills over MCP (stdio)")
    mcp.set_defaults(func=cmd_mcp)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
