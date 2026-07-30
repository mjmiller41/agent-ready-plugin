#!/usr/bin/env python3
"""Generate pi-compatible custom agent files from agents/*.md.

Claude Code subagent definitions (agents/*.md) use frontmatter fields
(model, maxTurns, tools) that are specific to Claude Code's Task tool. Pi's
custom-agent convention (.pi/agents/<name>.md or ~/.pi/agent/agents/<name>.md)
only needs a name and the instruction body -- this script strips the
Claude-only fields and writes one file per source agent into an output
directory, preserving name/description and the full Markdown body untouched.

Usage:
    python3 adapters/pi/sync_pi_agents.py [--out DIR] [--dry-run]

Default --out is ~/.pi/agent/agents/agent-ready/ (global, namespaced so it
doesn't collide with unrelated custom agents). Re-run after pulling upstream
changes to agents/*.md; this script is idempotent and safe to re-run.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SOURCE_DIR = REPO_ROOT / "agents"
DEFAULT_OUT = Path.home() / ".pi" / "agent" / "agents" / "agent-ready"

FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n(.*)$", re.DOTALL)
PORTABLE_FIELDS = ("name", "description")


def parse_frontmatter(text: str) -> tuple[dict, str]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return {}, text
    raw_fm, body = match.groups()
    fields: dict[str, str] = {}
    for line in raw_fm.splitlines():
        if ":" not in line:
            continue
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    return fields, body


def convert(source: Path) -> str:
    text = source.read_text(encoding="utf-8")
    fields, body = parse_frontmatter(text)
    name = fields.get("name", source.stem)
    description = fields.get("description", "").strip('"')
    dropped = [k for k in fields if k not in PORTABLE_FIELDS]
    lines = ["---", f"name: {name}", f"description: {description}", "---", ""]
    if dropped:
        lines.insert(
            0,
            f"<!-- Converted from agents/{source.name}: dropped Claude-Code-only "
            f"fields ({', '.join(dropped)}). Regenerate with "
            f"adapters/pi/sync_pi_agents.py. -->",
        )
    lines.append(body.strip() + "\n")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    sources = sorted(SOURCE_DIR.glob("*.md"))
    if not sources:
        print(f"No agent definitions found in {SOURCE_DIR}", file=sys.stderr)
        return 1

    if not args.dry_run:
        args.out.mkdir(parents=True, exist_ok=True)

    for source in sources:
        converted = convert(source)
        dest = args.out / source.name
        if args.dry_run:
            print(f"--- would write {dest} ---")
            print(converted)
        else:
            dest.write_text(converted, encoding="utf-8")
            print(f"wrote {dest}")

    if not args.dry_run:
        print(f"\n{len(sources)} agents synced to {args.out}")
        print("Reference them from pi via the subagent tool's subagent_type, "
              "or from a skill body that names one directly.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
