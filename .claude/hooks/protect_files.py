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


def is_protected(file_path: str) -> tuple[bool, str]:
    """Return (is_protected, matched_rule) for the given absolute file path."""
    path = Path(file_path)
    root = find_project_root(path)
    if root is None:
        return False, ""

    try:
        rel = path.relative_to(root)
    except ValueError:
        return False, ""

    # Normalise separators for comparison
    rel_str = rel.as_posix()
    for protected in PROTECTED:
        if rel_str == protected:
            return True, protected

    return False, ""


def main():
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, EOFError):
        sys.exit(0)

    tool_input = data.get("tool_input", {})
    file_path = tool_input.get("file_path", "")

    if not file_path:
        sys.exit(0)

    protected, matched = is_protected(file_path)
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
