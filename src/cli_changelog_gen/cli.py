"""CLI for cli-changelog-gen."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import next_version, parse_log, render_changelog


def build_parser():
    p = argparse.ArgumentParser(
        prog="cli-changelog-gen",
        description="Generate grouped release notes from conventional commits.",
    )
    p.add_argument("input", nargs="?", default="-", help="commit log file, or - for stdin")
    p.add_argument("--current-version", default="0.1.0")
    p.add_argument("--output", "-o", type=Path)
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        text = (
            sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
        )
        commits = parse_log(text)
        version = next_version(args.current_version, commits)
        if args.json:
            payload = {
                "version": version,
                "commits": [
                    {
                        "type": c.type,
                        "subject": c.subject,
                        "scope": c.scope,
                        "breaking": c.breaking,
                        "hash": c.hash,
                    }
                    for c in commits
                ],
            }
            out = json.dumps(payload, indent=2)
        else:
            out = render_changelog(commits, version=version)
        if args.output:
            args.output.write_text(out, encoding="utf-8")
        else:
            sys.stdout.write(out)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
