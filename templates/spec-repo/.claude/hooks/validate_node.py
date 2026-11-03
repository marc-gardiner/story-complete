#!/usr/bin/env python3
"""
PostToolUse hook: runs the NSM validator after any edit to a universe node file.
Injects blocking violations and warnings into the next Claude turn.
Suppresses informs to avoid noise. Exits cleanly (no output) when the universe is valid.

**How the report reaches Claude.** Everything Claude must see goes to stderr with exit
code 2 (`tell_claude`). For a PostToolUse hook, Claude Code writes plain stdout from an
exit-0 hook to its debug log, not to the model — so a report printed that way reaches
nobody (BUG-D01). Exit 2 does not undo the edit (the tool already ran); it delivers stderr
to Claude next to the tool result. The only silent exit is "nothing to report".
"""
import json
import os
import shutil
import sys
import subprocess
from pathlib import Path


def tell_claude(text: str) -> None:
    """Deliver `text` to Claude and stop. The one channel this hook reports through."""
    print(text, file=sys.stderr)
    sys.exit(2)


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


_NOT_INSTALLED = (
    "[NSM] validator not found — install the engine to validate on edit:\n"
    "      pip install story-complete@git+https://github.com/marc-gardiner/"
    "story-complete@v0.3.0"
)


def resolution_dir(probe: Path) -> Path:
    """The directory to ask for the root from: the project, not the edited file's folder.

    Only the config-file lookup walks up; the default `universes/` lookup is relative to
    the directory asked from. Asking from `scenes/` therefore found no root at all in a
    repo using the default layout with no config file, and the hook validated nothing
    (BUG-D16). Claude Code sets CLAUDE_PROJECT_DIR for hooks; git's top level is the
    fallback; the edited file's folder is the last resort.
    """
    project = os.environ.get("CLAUDE_PROJECT_DIR")
    if project:
        base = Path(project).resolve()
        if base == probe.resolve() or base in probe.resolve().parents:
            return base
    try:
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=probe,
                             capture_output=True, text=True, timeout=10)
        if top.returncode == 0 and top.stdout.strip():
            return Path(top.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        pass
    return probe


def universe_root(start: Path) -> Path | None:
    """Ask the engine where this repo's universes live (BR-G12).

    This used to search the edited file's path for a component literally named
    `universes`. That is the engine's default, not a law: a repo may declare its
    own root in .story-complete.toml, and against such a repo the old search
    returned None and the hook validated nothing — silently, which is the worst
    way for a validator to fail, because the author still believes they are covered.

    So the hook does not keep its own copy of the convention. It asks. If it cannot
    ask (no engine) or the engine refuses (a broken declared root), Claude is told —
    neither is a reason to stay silent (BUG-D06).
    """
    probe = start if start.is_dir() else start.parent

    resolver = resolver_command(probe)
    if not resolver:
        if start.suffix == ".md":
            tell_claude(_NOT_INSTALLED)
        return None
    try:
        done = subprocess.run([*resolver, "root"], cwd=resolution_dir(probe),
                              capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as exc:
        tell_claude(f"[NSM] could not ask the engine for the universe root: {exc}")
    if done.returncode != 0:
        # The repo declared a root the engine could not honour. That is a real
        # misconfiguration and the author needs to see it, not have it swallowed.
        tell_claude(f"[NSM] {done.stderr.strip()}")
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


def _validator_failed(universe: str, result, why: str) -> None:
    """The validator ran and produced no usable report. That is not a pass (BUG-D06)."""
    tail = "\n".join((getattr(result, "stderr", "") or "").strip().splitlines()[-20:])
    tell_claude(
        f"[NSM] {universe} — the validator did not produce a report ({why}; "
        f"exit {getattr(result, 'returncode', '?')}). This edit was NOT validated."
        + (f"\n{tail}" if tail else "")
    )


def main():
    # Windows stdio defaults to cp1252, which cannot encode the non-ASCII characters
    # in this hook's messages; print() would raise UnicodeEncodeError and mask the
    # real result behind an exit 1.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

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
        tell_claude(_NOT_INSTALLED)

    result = subprocess.run(
        command + ["--universe", universe, "--format", "json"],
        capture_output=True,
        text=True,
        cwd=str(project_root),
    )

    # 0 = clean or warnings only, 1 = blocking findings. Anything else (2 = engine
    # misconfigured, a traceback, a kill) means there is no verdict to report.
    if getattr(result, "returncode", 0) not in (0, 1):
        _validator_failed(universe, result, "unexpected exit code")
    try:
        output = json.loads(result.stdout)
    except (json.JSONDecodeError, TypeError):
        _validator_failed(universe, result, "output was not JSON")

    universes = output.get("universes", []) if isinstance(output, dict) else []
    if not universes:
        _validator_failed(universe, result, "the report named no universe")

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

    tell_claude("\n".join(lines))


if __name__ == "__main__":
    main()
