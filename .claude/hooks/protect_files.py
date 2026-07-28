#!/usr/bin/env python3
"""
PreToolUse hook: blocks Write and Edit calls targeting protected meta files.
Protected files are the authoritative sources for all business rules in Story Complete.
Any change to these files requires explicit per-file approval from the project owner.

Exit code 2 = blocked (Claude Code interprets non-zero as block).
Prints the block reason to stdout for display.
"""
import json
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


def is_protected(file_path: str) -> tuple[bool, str]:
    """Return (is_protected, matched_rule) for the given absolute file path."""
    path = Path(file_path)
    root = project_root()
    if root is None:
        raise RuntimeError(
            f"cannot locate the Story Complete root from {Path(__file__).resolve()}"
        )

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


def main():
    # The block messages below contain non-ASCII characters. On Windows stdout
    # defaults to cp1252, which cannot encode them: print() then raises
    # UnicodeEncodeError and the process exits 1 instead of 2 — a non-blocking
    # error, so the edit goes through and the fence silently fails open.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        sys.exit(0)

    tool_input = data.get("tool_input", {})
    file_path = tool_input.get("file_path", "")

    if not file_path:
        sys.exit(0)

    try:
        protected, matched = is_protected(file_path)
    except RuntimeError as exc:
        # Fail closed: a fence that cannot check is not a fence.
        print(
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
        sys.exit(2)

    if not protected:
        sys.exit(0)

    print(
        f"🔒 PROTECTED FILE — edit blocked.\n"
        f"\n"
        f"  File:  {matched}\n"
        f"\n"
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
        f"Once confirmed, say 'approved' and I will proceed with the edit.\n"
    )
    sys.exit(2)


if __name__ == "__main__":
    main()
