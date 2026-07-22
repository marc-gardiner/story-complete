"""Ratchets — rules that stop a fixed defect coming back on a sibling branch.

Five of the seventeen verified bugs in the 2026-07-21 sweep were **a correct fix that
landed on one branch and not its sibling**. BR-W3 fixed line-ending translation in
`_rename.py` and not in `_node_write.py`. `_check_tests` rejected duplicate IDs and
`_check_results` did not. Pass 3 normalised hyphens on both sides of an outcome
comparison and the serializer did not. `validate.py` reported a deferred root error and
`nsm_context.py` never read its own.

Each is the same shape: a rule stated in one place and *transcribed* into others, where
the copies drift silently because nothing compares them. Vigilance does not fix that —
it is what failed. These tests do, by making the second copy fail the build.

Every failure message names the BUG id, so the next hunt inherits the analysis instead
of re-deriving it.
"""

import ast
import re
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parent.parent
_SOURCE_DIRS = (_ROOT / "nsm", _ROOT / "tools")


def _python_sources() -> list[Path]:
    return sorted(
        p for d in _SOURCE_DIRS for p in d.rglob("*.py")
        if "__pycache__" not in p.parts and "/test/" not in p.as_posix()
    )


def _rel(path: Path) -> str:
    return path.relative_to(_ROOT).as_posix()


# ─── Ratchet 1 — one outcome-ID normaliser (BUG-07, BUG-08) ──────────────────
# `_norm = lambda s: str(s).replace("-", "_")` was defined identically in three files.
# The serializer's copy normalised only the lookup key and then indexed a dict whose
# keys were raw, so every kebab-case object outcome serialized `resolved: null` while
# passing Pass 3 clean. Three copies of a two-sided rule, one of which applied it to
# one side.

def test_no_module_defines_a_local_outcome_normaliser():
    offenders: list[str] = []
    for path in _python_sources():
        for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"^\s*_norm\s*=", line):
                offenders.append(f"{_rel(path)}:{line_no}")

    assert offenders == [], (
        "a module defines its own outcome normaliser instead of importing "
        "`normalize_outcome_id` from nsm._header:\n  " + "\n  ".join(offenders) + "\n"
        "Three identical copies drifted into BUG-07 and BUG-08: the validator "
        "normalised both sides of the comparison and the serializer normalised only "
        "the key it looked up."
    )


def test_the_normaliser_is_imported_wherever_outcomes_are_compared():
    """The rule is only single-sourced if the comparison sites actually import it."""
    from nsm._header import normalize_outcome_id

    assert normalize_outcome_id("house-built") == normalize_outcome_id("house_built")

    for module in ("nsm/_pass3_graph.py", "nsm/_pass3_narrative.py", "tools/serialize.py"):
        body = (_ROOT / module).read_text(encoding="utf-8")
        assert "normalize_outcome_id" in body, (
            f"{module} compares outcome IDs but does not import the shared normaliser "
            "(BUG-07, BUG-08)"
        )


# ─── Ratchet 4 — participation is asked, never restated (BUG-01, BUG-24) ─────
# `nsm/_participation.py` exists because this rule had been hand-transcribed into 28
# places and disagreed in several. nsm_context.py was the 29th the BR-DP1 fix missed,
# and its copy told an authoring agent that retired nodes were satisfiable world state.

# The shape that caused the drift is reading the raw field off a node and inventing a
# predicate from it: `node.header.get("status") == "stub"`. Branching on a status a
# module has already obtained through a sanctioned accessor is per-status *policy* —
# Pass 2's stub-target rules name one status because the rule is about that status —
# and `_participation` exposes `is_stub` / `is_retired` / `is_unauthored` for exactly
# those. So the ratchet is on the raw read.
#
# Anchored on `header` so it catches a *node's* status and nothing else. Plenty of
# unrelated things in this repo carry a `status` key — a genre-report row, a scene-type
# spec in the taxonomy, a gaps-table cell — and none of them is the node lifecycle.
_RAW_STATUS_READ = re.compile(
    r'header(?:\s*\)?)?\s*(?:\.get\(\s*["\']status["\']|\[\s*["\']status["\'])'
)

# Three modules legitimately read a node's raw status, none of them to answer "is this
# node live?": _participation owns the predicate; _pass1 validates the field's value
# against the schema enum; _header writes it when stamping a stub.
_RAW_STATUS_ALLOWED = {
    "nsm/_participation.py",
    "nsm/_pass1.py",
    "nsm/_header.py",
}


def test_only_participation_py_reads_a_nodes_status_field():
    offenders: list[str] = []
    for path in _python_sources():
        if _rel(path) in _RAW_STATUS_ALLOWED:
            continue
        for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            stripped = line.strip()
            if stripped.startswith("#"):
                continue  # a comment may quote the old predicate to explain why it went
            # The Continuity tools read `status` off serialized JSON dicts, not
            # NodeFiles, so `participates()` does not apply to them as written. They
            # keep their own frozenset — see the note below this test.
            if _rel(path).startswith("tools/continuity_"):
                continue
            if _RAW_STATUS_READ.search(line):
                offenders.append(f"{_rel(path)}:{line_no}  {stripped}")

    assert offenders == [], (
        "a module reads a node's `status` field directly instead of asking "
        "nsm._participation:\n  " + "\n  ".join(offenders) + "\n"
        "That is BUG-01 and BUG-24: the export filtered on `status == \"stub\"` while "
        "the validator excluded stub, draft AND deprecated, so the export offered world "
        "state Pass 3 then rejected. `participates` / `is_unauthored` / `is_stub` / "
        "`is_retired` are the four questions; pick the one you mean."
    )


def test_the_continuity_tools_state_their_status_set_once():
    """The known exemption above, pinned so it cannot quietly grow.

    `continuity_check` and `continuity_plan` share `_UNTESTABLE_STATUSES` — a fifth
    answer to the participation question, and one that disagrees with `participates`
    by *including* draft scenes. That divergence is deliberate on the plan side and
    documented there; this test exists so the set stays a single stated value in each
    module rather than becoming an inline literal in a third place.
    """
    import tools.continuity_check as check
    import tools.continuity_plan as plan

    assert check._UNTESTABLE_STATUSES == plan._UNTESTABLE_STATUSES, (
        "the checker and the generator disagree about which scenes are testable; the "
        "checker must not reintroduce a scene the generator deliberately left out"
    )


# ─── Ratchet 5 — one path-confinement helper (BUG-03, BUG-19) ────────────────

def test_confinement_refuses_absolute_paths_and_traversals(tmp_path):
    from nsm._root import PathEscapeError, confine

    (tmp_path / "inside").mkdir()
    assert confine(tmp_path, "inside/file.md") == (tmp_path / "inside" / "file.md").resolve()

    for hostile in (str(tmp_path.parent / "escaped.md"), "../escaped.md",
                    "inside/../../escaped.md", "", "."):
        with pytest.raises(PathEscapeError):
            confine(tmp_path, hostile)


def test_no_module_joins_external_input_onto_a_base_without_confining_it():
    """`tmp_path / rel_path` reads as a join and is not one — pathlib discards the left
    operand when the right is absolute. Every such join in the MCP tool surface, the
    one place caller-supplied strings become paths, must go through `confine`."""
    body = (_ROOT / "tools" / "mcp_server.py").read_text(encoding="utf-8")
    tree = ast.parse(body)

    unconfined: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.BinOp) or not isinstance(node.op, ast.Div):
            continue
        # A join whose right operand is a plain name is the risky shape; a literal
        # ("nsm" / "meta.schema.yaml") is authored here and cannot come from a caller.
        if isinstance(node.right, ast.Name) and node.right.id in {
            "rel_path", "schema_file", "universe", "rel", "path", "name"
        }:
            unconfined.append(f"tools/mcp_server.py:{node.lineno}")

    assert unconfined == [], (
        "a caller-supplied name is joined onto a base path without confinement "
        "(BUG-03, BUG-19):\n  " + "\n  ".join(unconfined) + "\n"
        "Use nsm._root.confine(base, rel)."
    )
