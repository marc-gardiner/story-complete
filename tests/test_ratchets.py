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
# Matches the read whatever the local is called. It used to be anchored on the literal
# identifier `header`, and `_pass2` named its local `h` — four `h.get("status", "active")`
# sites sailed past it, and each returned None for `status: null` where `node_status`
# returns "active", so a null-status node silently escaped BR-DP2 (BUG-A10). A ratchet
# that a rename defeats is a ratchet on the author's spelling, not on the behaviour.
#
# The price of dropping the anchor is that unrelated dicts carrying a `status` key now
# match — a result row, the schema's enum registry, a story summary row. None of them
# is the node lifecycle, and the files that read them are named in
# `_RAW_STATUS_ALLOWED` below with the reason, instead of being exempted by a regex.
_RAW_STATUS_READ = re.compile(r'(?:\.get\(\s*|\[\s*)["\']status["\']')

# Three modules legitimately read a node's raw status, none of them to answer "is this
# node live?": _participation owns the predicate; _pass1 validates the field's value
# against the schema enum; _header writes it when stamping a stub.
_RAW_STATUS_ALLOWED = {
    "nsm/_participation.py",
    "nsm/_pass1.py",
    "nsm/_header.py",
    # Not node statuses — dicts that merely carry a `status` key:
    "nsm/_cli.py",            # a per-universe result row (pass/warn/fail)
    "nsm/_meta.py",           # the schema's `status` enum registry
    "tools/nsm_context.py",   # a story-summary row, and a taxonomy scene-type spec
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


# ─── Ratchet 2 — every entry point answers a broken root the same way ────────
# BR-G12 reserves exit 2 for "the engine is misconfigured", distinct from exit 1
# ("your repo has a problem"). Four entry points got that right by hand-copying the
# try/except, and three did not: nsm-context deferred the error into a variable it
# never read and then tracebacked on None (BUG-10); serialize.py resolved at module
# import with no guard, so even `--help` crashed and `--path` — documented to bypass
# root resolution — could not be reached (BUG-11); continuity_plan and eval_writer
# called it bare in main(). Seven CLIs, one rule, four copies of it.

_BROKEN_CONFIG = 'universes_root = "does-not-exist"\n'

# Every entry point that resolves a universe root, with an invocation that reaches
# the resolution. A new CLI belongs on this list; that is the point of the list.
_ROOT_RESOLVING_ENTRY_POINTS = [
    ("nsm-validate",   ["nsm/validate.py"]),
    ("nsm-context",    ["tools/nsm_context.py", "export", "--universe", "foo"]),
    ("nsm-serialize",  ["tools/serialize.py", "--universe", "foo"]),
    ("nsm-ratify",     ["nsm/_ratify.py", "scene.foo", "--by", "tester"]),
    ("nsm-rename",     ["nsm/_rename.py", "scene.foo", "scene.bar"]),
    ("continuity-plan", ["tools/continuity_plan.py", "--universe", "foo"]),
    ("backfill",       ["tools/backfill_outcome_ids.py", "--universe", "foo"]),
]


def _run_in_broken_repo(tmp_path: Path, argv: list[str]):
    import subprocess
    import sys
    (tmp_path / ".story-complete.toml").write_text(_BROKEN_CONFIG, encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(_ROOT / argv[0]), *argv[1:]],
        cwd=str(tmp_path), capture_output=True, text=True,
    )


@pytest.mark.parametrize("name,argv", _ROOT_RESOLVING_ENTRY_POINTS,
                         ids=[n for n, _ in _ROOT_RESOLVING_ENTRY_POINTS])
def test_every_entry_point_reports_a_broken_root_as_one_line(tmp_path, name, argv):
    proc = _run_in_broken_repo(tmp_path, argv)

    assert "Traceback" not in proc.stderr, (
        f"{name} raised the root error as a traceback instead of reporting it "
        f"(BUG-10, BUG-11):\n{proc.stderr}"
    )
    assert proc.returncode == 2, (
        f"{name} exited {proc.returncode}; BR-G12 reserves 2 for 'the engine is "
        f"misconfigured', which a caller must be able to tell from 1 ('your repo has a "
        f"problem'). stderr:\n{proc.stderr}"
    )
    assert "does-not-exist" in proc.stderr, (
        f"{name}'s error does not name the root that could not be resolved"
    )


def test_help_still_works_in_a_repo_with_a_broken_root(tmp_path):
    """`--help` must never need a universe root, and neither must `--path`.

    serialize.py resolved the root at module scope, so argparse never ran (BUG-11).
    """
    for argv in (["tools/serialize.py", "--help"], ["tools/nsm_context.py", "--help"],
                 ["nsm/validate.py", "--help"]):
        proc = _run_in_broken_repo(tmp_path, argv)
        assert proc.returncode == 0, f"{argv[0]} --help exited {proc.returncode}"
        assert "Traceback" not in proc.stderr


# ─── Ratchet 3 — every write path preserves line endings (BUG-06) ────────────
# BR-W3 removed line-ending translation from `_rename.py`, whose comment names both
# directions of it. The fix landed on the rename path and not on its siblings, so
# `nsm-ratify` — recording a one-line approval fact — still rewrote every line of a
# CRLF-authored file, turning a signature into a whole-file diff.
#
# Parametrised over the write paths so a fourth writer has to opt in.

_CRLF_NODE = (
    "```json\r\n"
    '{\r\n  "id": "scene.crlf-authored",\r\n  "type": "scene",\r\n'
    '  "version": "1.0",\r\n  "status": "active",\r\n  "owned_by": "test",\r\n'
    '  "expected_outcomes": [\r\n    {"id": "scene.crlf-authored/o9", '
    '"outcome": "the file keeps its endings"}\r\n  ]\r\n}\r\n'
    "```\r\n"
    "\r\n"
    "# Scene: CRLF Authored\r\n"
    "\r\n"
    "## Setup\r\n"
    "\r\n"
    "Prose an author wrote on Windows.\r\n"
)


def _ratify(path: Path) -> None:
    from nsm._ratify import sign
    sign(path, by="tester", on="2026-07-22")


def _unratify(path: Path) -> None:
    from nsm._ratify import sign, unsign
    sign(path, by="tester", on="2026-07-22")
    unsign(path)


def _backfill(path: Path) -> None:
    from tools.backfill_outcome_ids import backfill_scene
    result = backfill_scene(path, dry_run=False)
    assert not result.startswith("error:"), result


def _rename(path: Path) -> None:
    from nsm._rename import rename_node
    rename_node(path.parent.parent, "scene.crlf-authored", "scene.crlf-renamed",
                dry_run=False)


@pytest.mark.parametrize("write", [_ratify, _unratify, _backfill, _rename],
                         ids=["ratify", "unsign", "backfill", "rename"])
def test_every_write_path_preserves_the_files_line_endings(tmp_path, write):
    scenes = tmp_path / "universe" / "scenes"
    scenes.mkdir(parents=True)
    path = scenes / "scene.crlf-authored.md"
    path.write_bytes(_CRLF_NODE.encode("utf-8"))

    write(path)

    written = next(scenes.glob("*.md")).read_bytes()
    lone_lf = len(re.findall(rb"(?<!\r)\n", written))
    assert lone_lf == 0, (
        f"{lone_lf} line(s) were rewritten from CRLF to LF (BUG-06). The engine records "
        "a fact about a node; it must not rewrite every line of the author's file, "
        "which turns a one-line change into a whole-file diff (BR-W3)."
    )


def test_only_node_write_owns_newline_preserving_io():
    """One `read_node`/`write_node` pair, not one per writer.

    They lived in `_rename.py`, so `_node_write.rewrite_header` — the header rewriter
    every other write path calls — kept translating, and each caller inherited it.
    """
    from nsm import _node_write

    assert hasattr(_node_write, "read_node") and hasattr(_node_write, "write_node"), (
        "the newline-preserving IO pair must live beside the header rewriter that "
        "needs it, not in whichever module happened to fix its own bug first (BUG-06)"
    )
    # _rename must use that pair rather than keeping a private copy.
    rename_src = (_ROOT / "nsm" / "_rename.py").read_text(encoding="utf-8")
    assert "read_node" in rename_src and "write_node" in rename_src


@pytest.mark.parametrize("eol", ["\r\n", "\n"], ids=["crlf", "lf"])
def test_rewrite_header_returns_the_endings_it_was_given(eol):
    """The behavioural form of the rule above.

    Asserted on behaviour rather than on the absence of a `.replace` in the source,
    because the *correct* implementation does normalise internally — it has to, since
    the header fence regex is written against LF — and then restores what it was given.
    Forbidding the string would forbid the fix.
    """
    from nsm._node_write import rewrite_header

    raw = eol.join(['```json', '{', '  "id": "scene.x",', '  "type": "scene"', '}',
                    '```', '', '# Scene: X', '', 'Body.', ''])
    out = rewrite_header(raw, {"id": "scene.x", "type": "scene", "status": "active"})

    lone_lf = len(re.findall(r"(?<!\r)\n", out))
    assert lone_lf == (0 if eol == "\r\n" else out.count("\n")), (
        f"rewrite_header changed the file's line endings (BUG-06):\n{out!r}"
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


# ─── Ratchet — a list header field is read null-safe (BUG-A07) ───────────────
# `h.get("follows_from", [])` returns the default only when the key is *absent*. An
# author who writes `"follows_from": null` gets `None` back, and iterating it raised an
# uncaught TypeError — a traceback with no node or field named, from a merge gate. The
# rest of the codebase already read these fields as `.get(k) or []`; nineteen sites did
# not. The fix is the `or` form, and this ratchet stops a twentieth appearing.
#
# A `.get(<name>, [])` or `.get(<name>, {})` is flagged unless the call is itself the
# left operand of an `or`. The allow-list is for reads of things that are not node
# headers (exported JSON, schema YAML, CLI result dicts) where the producer, not an
# author, controls whether a null can appear.

_NULL_UNSAFE_ALLOWED = {
    # CLI result dicts and schema/registry YAML the engine itself produces
    ("nsm/_cli.py", "genre_overrides"),
    ("nsm/_meta.py", "genre_profiles"),
    ("nsm/_meta.py", "check_override_keys"),
    ("nsm/_meta.py", "events"),
    ("tools/nsm_context.py", "pass1_required"),
    ("tools/nsm_context.py", "pass1_warn_required"),
    ("tools/nsm_context.py", "node_types"),
    ("tools/nsm_context.py", "enum_values"),
    ("tools/nsm_context.py", "coverage_role"),
    # report / export JSON written by our own tools, not authored headers
    ("tools/continuity_check.py", "universe"),
    ("tools/continuity_plan.py", "universe"),
    ("tools/continuity_plan.py", "all_issues"),
    ("tools/eval_writer.py", "layers_run"),
    ("tools/visualize.py", "edges"),
    ("tools/visualize.py", "nodes"),
    ("tools/visualize.py", "header"),
    ("tools/visualize.py", "sections"),
    ("tools/visualize_radial.py", "edges"),
    ("tools/visualize_radial.py", "nodes"),
    ("tools/visualize_radial.py", "header"),
    ("tools/visualize_radial.py", "sections"),
}


_HEADER_RECEIVERS = {"h", "header", "meta", "conns", "connections"}


def _unguarded_empty_defaults(path: Path) -> list[tuple[int, str]]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    guarded: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.BoolOp) and isinstance(node.op, ast.Or):
            guarded.add(id(node.values[0]))
    found = []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "get" and len(node.args) == 2):
            continue
        key, default = node.args
        empty = (isinstance(default, ast.List) and not default.elts) or (
            isinstance(default, ast.Dict) and not default.keys)
        if not empty or id(node) in guarded:
            continue
        if isinstance(key, ast.Constant):
            found.append((node.lineno, key.value))
        elif ast.unparse(node.func.value).split(".")[-1] in _HEADER_RECEIVERS:
            # A variable key (`conns.get(conn_key, [])`) is the same read, and the first
            # version of this ratchet missed exactly that site. Only on a receiver that
            # is a header or connections dict: `by_type.get(node_type, {})` is an index
            # the engine builds, not something an author can null.
            found.append((node.lineno, ast.unparse(key)))
    return found


def test_list_header_fields_are_read_null_safe():
    offenders = [
        f"{_rel(path)}:{line_no}  .get({key!r}, ...)"
        for path in _python_sources()
        for line_no, key in _unguarded_empty_defaults(path)
        if (_rel(path), key) not in _NULL_UNSAFE_ALLOWED
    ]

    assert offenders == [], (
        "a header field is read with `.get(k, [])` and no `or []`:\n  "
        + "\n  ".join(offenders) + "\n"
        "That is BUG-A07: the default applies only when the key is absent, so an "
        "explicit `null` returns None and iterating it raises TypeError. Write "
        "`.get(k) or []` (or `or {}`)."
    )


# ─── Ratchet — "is this precondition typed?" has one definition ──────────────
# `_is_typed_precondition` in nsm/_header.py is the answer. tools/serialize.py carried a
# hand copy of the same expression, in the file BUG-07, BUG-08 and BUG-32 lived in; it
# agreed with the original, which is how a copy stays until the day the original changes.
_TYPED_PRECONDITION_COPY = re.compile(r'"source"\s+in\s+\w+\s+and\s+"outcome"\s+in\s+\w+')


def test_only_header_py_decides_whether_a_precondition_is_typed():
    offenders = [
        f"{_rel(path)}:{line_no}  {line.strip()}"
        for path in _python_sources()
        if _rel(path) != "nsm/_header.py"
        for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if not line.strip().startswith("#") and _TYPED_PRECONDITION_COPY.search(line)
    ]
    assert offenders == [], (
        "a module re-states what makes a precondition typed instead of calling "
        "nsm._header._is_typed_precondition:\n  " + "\n  ".join(offenders)
    )


# ─── Ratchet — `pass_threshold` is never read with a `.get` default (BUG-C01, D09) ──
# `scene.get("pass_threshold", 1.0)` returns None for an explicit `null`: the default
# applies only when the key is absent. BUG-C01 fixed one read in continuity_check; the
# branch BUG-A01 added fourteen lines above it reintroduced the same read and crashed on
# the same input (BUG-D09). AST, not text, so the comments explaining the rule are fine.

def _threshold_get_defaults(path: Path) -> list[int]:
    hits = []
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == "get" and len(node.args) == 2
                and isinstance(node.args[0], ast.Constant)
                and node.args[0].value == "pass_threshold"):
            hits.append(node.lineno)
    return hits


def test_pass_threshold_is_never_read_with_a_get_default():
    offenders = [f"{_rel(path)}:{line_no}" for path in _python_sources()
                 for line_no in _threshold_get_defaults(path)]
    assert offenders == [], (
        "`.get('pass_threshold', default)` returns None for an explicit null (BUG-C01, "
        "BUG-D09). Read it with `.get('pass_threshold')` and an explicit `is not None` "
        "check:\n  " + "\n  ".join(offenders)
    )
