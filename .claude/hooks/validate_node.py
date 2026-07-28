#!/usr/bin/env python3
"""
PostToolUse hook: runs the NSM validator after any edit to a universe node file.
Injects blocking violations and warnings into the next Claude turn.
Suppresses informs to avoid noise. Exits cleanly (no output) when the universe is valid.
"""
import json
import shutil
import sys
import subprocess
from pathlib import Path


def resolver_command(start: Path) -> list[str] | None:
    """However we reach the engine, the engine is what answers.

    Mirrors engine_command's precedence for the same reason: in the engine's own
    repo the vendored working copy is the truth (a developer changing resolution
    must see their change take effect, and may not have the package installed at
    all); in a spec repo there is no vendored copy, so the pinned install answers.
    """
    for directory in (start, *start.parents):
        vendored = directory / "tools" / "nsm_context.py"
        if vendored.exists():
            return [sys.executable, str(vendored)]

    installed = shutil.which("nsm-context")
    return [installed] if installed else None


def universe_root(start: Path) -> Path | None:
    """Ask the engine where this repo's universes live (BR-G12).

    This used to search the edited file's path for a component literally named
    `universes`. That is the engine's default, not a law: a repo may declare its
    own root in .story-complete.toml, and against such a repo the old search
    returned None and the hook validated nothing — silently, which is the worst
    way for a validator to fail, because the author still believes they are covered.

    So the hook does not keep its own copy of the convention. It asks.
    """
    probe = start if start.is_dir() else start.parent

    resolver = resolver_command(probe)
    if not resolver:
        return None
    try:
        done = subprocess.run([*resolver, "root"], cwd=probe,
                              capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    if done.returncode != 0:
        # The repo declared a root the engine could not honour. That is a real
        # misconfiguration and the author needs to see it, not have it swallowed.
        print(f"[NSM] {done.stderr.strip()}")
        return None
    root = Path(done.stdout.strip())
    return root if root.is_dir() else None


def extract_universe(file_path: str, root: Path) -> str | None:
    """The universe is the first directory under the root. The layout beneath the
    root is fixed — only the root itself is configurable."""
    if not file_path.endswith(".md"):
        return None
    try:
        relative = Path(file_path).resolve().relative_to(root)
    except ValueError:
        return None  # Edited file is not inside the universe root at all.
    return relative.parts[0] if len(relative.parts) > 1 else None


def engine_command(project_root: Path) -> list[str] | None:
    """Prefer a vendored engine, fall back to the installed console script.

    In the engine's own repo, nsm/validate.py is the working copy and is what we
    want to run — a developer changing the validator must see their change take
    effect. In a spec repo there is no vendored engine, so we use the pinned
    version installed from the package.
    """
    vendored = project_root / "nsm" / "validate.py"
    if vendored.exists():
        return [sys.executable, str(vendored)]

    installed = shutil.which("nsm-validate")
    if installed:
        return [installed]

    return None


def main():
    # Windows stdout defaults to cp1252, which cannot encode the non-ASCII
    # characters in this hook's messages; print() would raise UnicodeEncodeError
    # and mask the real result behind an exit 1.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        sys.exit(0)

    tool_input = data.get("tool_input", {})
    file_path = tool_input.get("file_path", "")

    if not file_path:
        sys.exit(0)

    root = universe_root(Path(file_path))
    if not root:
        sys.exit(0)

    universe = extract_universe(file_path, root)
    if not universe:
        sys.exit(0)

    # Somewhere to look for a vendored engine, and the cwd the validator runs in.
    # It only has to be a directory the engine can resolve the root from again —
    # resolution walks up, so the universe root's parent always qualifies.
    project_root = root.parent

    command = engine_command(project_root)
    if not command:
        # Say so. A silent no-op here means the author edits nodes for an hour
        # believing they are being validated when nothing is running at all.
        print("[NSM] validator not found — install the engine to validate on edit:\n"
              "      pip install story-complete@git+https://github.com/marc-gardiner/"
              "story-complete@v0.3.0")
        sys.exit(0)

    result = subprocess.run(
        command + ["--universe", universe, "--format", "json"],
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
