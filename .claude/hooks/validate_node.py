#!/usr/bin/env python3
"""
PostToolUse hook: runs the NSM validator after any edit to a universe node file.
Injects blocking violations and warnings into the next Claude turn.
Suppresses informs to avoid noise. Exits cleanly (no output) when the universe is valid.
"""
import json
import sys
import subprocess
from pathlib import Path


def extract_universe(file_path: str) -> str | None:
    path = Path(file_path)
    if not file_path.endswith(".md"):
        return None
    parts = path.parts
    try:
        idx = next(i for i, p in enumerate(parts) if p == "universes")
    except StopIteration:
        return None
    if len(parts) <= idx + 1:
        return None
    return parts[idx + 1]


def find_project_root(start: Path) -> Path | None:
    current = start if start.is_dir() else start.parent
    for _ in range(10):
        if (current / "nsm" / "validate.py").exists():
            return current
        parent = current.parent
        if parent == current:
            return None
        current = parent
    return None


def main():
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        sys.exit(0)

    tool_input = data.get("tool_input", {})
    file_path = tool_input.get("file_path", "")

    if not file_path:
        sys.exit(0)

    universe = extract_universe(file_path)
    if not universe:
        sys.exit(0)

    project_root = find_project_root(Path(file_path))
    if not project_root:
        sys.exit(0)

    result = subprocess.run(
        [sys.executable, str(project_root / "nsm" / "validate.py"),
         "--universe", universe, "--format", "json"],
        capture_output=True,
        text=True,
        cwd=str(project_root),
    )

    try:
        output = json.loads(result.stdout)
    except json.JSONDecodeError:
        sys.exit(0)

    universes = output.get("universes", [])
    if not universes:
        sys.exit(0)

    u = universes[0]
    overall = u.get("overall", "pass")
    issues = u.get("issues", [])

    actionable = [i for i in issues if i.get("severity") in ("block", "warn")]

    if not actionable:
        sys.exit(0)

    blocks = [i for i in actionable if i.get("severity") == "block"]
    warns = [i for i in actionable if i.get("severity") == "warn"]

    lines = [f"[NSM] {universe} — {overall.upper()}"]

    if blocks:
        lines.append(f"\nBLOCKING ({len(blocks)}):")
        for issue in blocks:
            lines.append(f"  [{issue['node_id']}] {issue['field']}: {issue['reason']}")

    if warns:
        lines.append(f"\nWARNINGS ({len(warns)}):")
        for issue in warns:
            lines.append(f"  [{issue['node_id']}] {issue['field']}: {issue['reason']}")

    print("\n".join(lines))


if __name__ == "__main__":
    main()
