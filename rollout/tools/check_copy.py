"""Check a line of copy against Fernlow's brand rules, without running the whole flow.

This is a thin wrapper around the real gate, `brandworld.agents.brand_check.check_text`,
reading the real `knowledge/brand/rules.yaml`. It changes no product code. It exists because
the CLI has no standalone brand check command yet (see rollout/08-feedback/change-requests.md).

Usage:
    python rollout/tools/check_copy.py "Same clean, 80% less plastic per refill."
    python rollout/tools/check_copy.py --headline "Refill day is here!"
    python rollout/tools/check_copy.py --file my-email.txt

Exit code 0 if the copy passes, 1 if the gate would block it.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from brandworld.agents.brand_check import check_text
from brandworld.knowledge import load_knowledge


def check(text: str, headline: bool = False) -> tuple[bool, list[str]]:
    """Return (passed, lines describing each violation)."""
    field = "line" if headline else "text"
    result = check_text([(field, text)], load_knowledge())
    lines = [f"{v.rule} '{v.found}': {v.reason}" for v in result.violations]
    return result.passed, lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check copy against Fernlow's brand rules.")
    parser.add_argument("text", nargs="?", help="The copy to check")
    parser.add_argument("--file", help="Read the copy from a text file instead")
    parser.add_argument(
        "--headline",
        action="store_true",
        help="Treat the copy as a headline or campaign line (adds the exclamation mark rule)",
    )
    args = parser.parse_args(argv)
    if args.file:
        text = Path(args.file).read_text(encoding="utf-8")
    elif args.text:
        text = args.text
    else:
        parser.error("give the copy as an argument or with --file")
    passed, lines = check(text, headline=args.headline)
    if passed:
        print("PASS: no brand rule broken. A person still needs to read it for tone and claims.")
        return 0
    print(f"BLOCKED: {len(lines)} problem(s)")
    for line in lines:
        print(f"  {line}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
