#!/usr/bin/env python3
"""
PreToolUse hook: blocks edits to protected meta files.
Protected files are the authoritative sources for all business rules in Story Complete.
Any change to these files requires explicit per-file approval from the project owner.

Watches `Edit` and `Write` (by `file_path`) and `Bash` / `PowerShell` (by reading the
command for a write to a protected path — BUG-D15: the edit tools were the only door
watched, and a `sed -i` walked straight past). The shell check reads text, so it is a
speed bump, not a wall; see `bash_writes` for what it does and does not catch.

Exit code 2 = blocked. The reason goes to STDERR: for an exit-2 PreToolUse block, Claude
Code shows the model the hook's stderr, so a reason printed to stdout reached nobody and
Claude saw a bare block with no instructions (BUG-D07).
"""
import json
import re
import sys
from pathlib import Path

# Protected files — relative to the project root.
# These are the authoritative sources for all business rules.
# Edit this list only with explicit approval; the list itself is protected.
PROTECTED = {
    "nsm/meta.schema.yaml",
    "nsm/meta.invest-gate.yaml",
    "nsm/meta.spidr-gate.yaml",
    "nsm/meta.connection-types.yaml",
    "nsm/meta.story-taxonomy.yaml",
    "nsm/meta.genre-profiles.yaml",
    "nsm/meta.reasoning-modules.yaml",
    "nsm/meta.variable-injection.yaml",
    "nsm/meta.domain-vocabulary.yaml",
    "nsm/meta.scalability-constraints.yaml",
    "nsm/meta.emotion-vocabulary.yaml",
    "docs/PRINCIPLES.md",
    "docs/BUSINESS-RULES.md",
    ".claude/hooks/protect_files.py",
    ".claude/hooks/validate_node.py",
}

SHELL_TOOLS = {"Bash", "PowerShell"}


def project_root() -> Path | None:
    """The repo root, derived from this script's own location.

    This file lives at <root>/.claude/hooks/protect_files.py, so the root is three
    levels up. Anchoring to __file__ rather than walking up from the edited file
    means the fence resolves identically no matter which directory the session was
    started in — the cwd-dependent lookup this replaced silently found nothing when
    a session started in a subdirectory, and the fence then passed every edit.

    Returns None if the derived root is not a Story Complete checkout, which means
    this script has been copied somewhere it cannot vouch for. Per BR-G12, an
    unresolvable root is a blocking failure, never a silent fallback.
    """
    root = Path(__file__).resolve().parent.parent.parent
    return root if (root / "nsm" / "validate.py").exists() else None


def _require_root() -> Path:
    root = project_root()
    if root is None:
        raise RuntimeError(
            f"cannot locate the Story Complete root from {Path(__file__).resolve()}"
        )
    return root


def is_protected(file_path: str) -> tuple[bool, str]:
    """Return (is_protected, matched_rule) for the given absolute file path."""
    path = Path(file_path)
    root = _require_root()

    try:
        rel = path.resolve().relative_to(root)
    except ValueError:
        # Outside this checkout entirely — not ours to fence.
        return False, ""

    # Normalise separators for comparison
    rel_str = rel.as_posix()
    for protected in PROTECTED:
        if rel_str == protected:
            return True, protected

    return False, ""


# ─── Shell commands (BUG-D15) ────────────────────────────────────────────────
#
# A command is blocked when it NAMES a protected path and WRITES: either a redirect
# lands on that path, or a write command appears anywhere in the line. Reading is left
# alone — `cat`, `grep`, `git diff` on a protected file are how anyone reviews one.
#
# What this misses, deliberately stated: a command that `cd`s into nsm/ and names only
# `meta.schema.yaml`; a path assembled from variables; a script file that does the
# write. What it over-blocks: copying a protected file *out* (`cp docs/X.md /tmp`).
# Text matching cannot be exact about a shell. Git history and PR review catch the rest.

_WRITE_VERBS = re.compile(
    r"\b(?:sed|perl)\s+(?:-\S+\s+)*-i"           # in-place edit
    r"|\btee\b|\btruncate\b|\bdd\b"
    r"|(?:^|[\s;&|(])(?:mv|cp|rm|ln|install|patch)\s"
    r"|\b(?:set-content|add-content|out-file|clear-content|remove-item|move-item"
    r"|copy-item|new-item|rename-item)\b"
    r"|write_text|write_bytes|\.write\(|open\([^)]*[\"'][wax+]"
    r"|\bgit\s+(?:checkout|restore|mv|rm|apply|reset)\b",
    re.IGNORECASE,
)

# What may sit immediately before a path for it to count as *this* path, not the tail
# of a longer one (`templates/spec-repo/.claude/hooks/validate_node.py` must not match
# `.claude/hooks/validate_node.py`).
_BEFORE = r"(?:^|(?<=[\s\"'=>(<]))(?:\./)?"
_AFTER = r"(?=$|[\s\"';|&)<>,])"


def _normalise(command: str, root: Path) -> str:
    """Lowercase, forward slashes, and the repo root (in any spelling) stripped to a
    space — so an absolute path to a protected file reads like the relative one."""
    text = command.replace("\\", "/")
    root_posix = root.as_posix()
    spellings = {root_posix, "$claude_project_dir", "${claude_project_dir}",
                 "$env:claude_project_dir"}
    if len(root_posix) > 1 and root_posix[1] == ":":  # C:/x -> /c/x (Git Bash)
        spellings.add("/" + root_posix[0].lower() + root_posix[2:])
    text = text.lower()
    for spelling in sorted(spellings, key=len, reverse=True):
        text = text.replace(spelling.lower() + "/", " ")
        text = text.replace('"' + spelling.lower() + '"/', " ")
    return text


# A heredoc body is data unless the command it feeds is an interpreter. A commit
# message that mentions `sed -i` beside a `git add` of a protected file is not a write;
# `python - <<EOF` with `open('docs/X.md', 'w')` in the body is.
_HEREDOC = re.compile(
    r"(?P<line>[^\n]*<<-?\s*(?P<q>['\"]?)(?P<tag>\w+)(?P=q)[^\n]*)\n(?P<body>.*?)\n(?P=tag)[ \t]*(?=\n|$)",
    re.DOTALL,
)
# A command word, not a file extension: `test_x.py` on the line must not read as `py`.
_INTERPRETER = re.compile(
    r"(?:^|[\s;&|(/\\])(?:python3?|py|node|deno|bash|sh|zsh|perl|ruby|php|pwsh|powershell)"
    r"(?:\.exe)?(?=[\s\"']|$)",
    re.IGNORECASE,
)


def _drop_data_heredocs(command: str) -> str:
    def keep_or_drop(m: re.Match) -> str:
        if _INTERPRETER.search(m.group("line")):
            return m.group(0)
        return m.group("line")
    return _HEREDOC.sub(keep_or_drop, command)


def bash_writes(command: str, root: Path) -> list[str]:
    """The protected paths `command` writes to (best effort; see the note above)."""
    text = _normalise(_drop_data_heredocs(command), root)
    verb = bool(_WRITE_VERBS.search(text))
    hits = []
    for protected in sorted(PROTECTED):
        target = re.escape(protected.lower())
        if not re.search(_BEFORE + target + _AFTER, text):
            continue
        redirected = re.search(r">{1,2}\s*[\"']?(?:\./)?" + target + _AFTER, text)
        if verb or redirected:
            hits.append(protected)
    return hits


def _block(lines: str) -> None:
    print(lines, file=sys.stderr)
    sys.exit(2)


def _protected_message(matched: str, how: str = "") -> str:
    return (
        f"🔒 PROTECTED FILE — edit blocked.\n"
        f"\n"
        f"  File:  {matched}\n"
        + (f"  Via:   {how}\n" if how else "")
        + f"\n"
        f"This file is an authoritative source for Story Complete business rules.\n"
        f"Changes to it must cascade to: validator code, documentation, reference\n"
        f"universes, and test fixtures (see docs/BUSINESS-RULES.md § Protected File Fence).\n"
        f"\n"
        f"To proceed:\n"
        f"  1. State the specific rule being changed (BR-ID from docs/BUSINESS-RULES.md)\n"
        f"  2. State the before/after condition\n"
        f"  3. Name the downstream files that will be updated in the same PR\n"
        f"  4. Confirm the test fixture that will validate the change\n"
        f"\n"
        f"Then ask the project owner for explicit approval of this file.\n"
    )


def main():
    # The block messages below contain non-ASCII characters. On Windows the standard
    # streams default to cp1252, which cannot encode them: print() then raises
    # UnicodeEncodeError and the process exits 1 instead of 2 — a non-blocking error,
    # so the edit goes through and the fence silently fails open.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        sys.exit(0)

    tool_input = data.get("tool_input", {}) or {}

    try:
        if data.get("tool_name") in SHELL_TOOLS:
            command = tool_input.get("command", "") or ""
            hits = bash_writes(command, _require_root()) if command else []
            if hits:
                _block(_protected_message(", ".join(hits), "a shell command that writes to it"))
            sys.exit(0)

        file_path = tool_input.get("file_path", "")
        if not file_path:
            sys.exit(0)
        protected, matched = is_protected(file_path)
    except RuntimeError as exc:
        # Fail closed: a fence that cannot check is not a fence.
        _block(
            f"🔒 PROTECTED FILE CHECK FAILED — edit blocked.\n"
            f"\n"
            f"  Reason: {exc}\n"
            f"\n"
            f"The protected-file fence could not determine which repository it is\n"
            f"guarding, so it cannot tell whether this edit targets an authoritative\n"
            f"business-rule source. Blocking rather than passing.\n"
            f"\n"
            f"Fix the hook installation (see .claude/settings.json) and retry.\n"
        )

    if not protected:
        sys.exit(0)

    _block(_protected_message(matched))


if __name__ == "__main__":
    main()
