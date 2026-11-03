"""Bug-hunt repro tests — 2026-11-03 sweep.

Each test asserts the **correct** behaviour of a defect that is live today, so each
FAILS while its bug is unfixed. That is what makes them evidence rather than opinion.
They are skipped unless `STORYCOMPLETE_BUGHUNT=1`, so the default suite stays green.

    STORYCOMPLETE_BUGHUNT=1 python -m pytest tests/test_bughunt_repro_2026_11_03.py -v
    python -m pytest tests/ -q          # repros skipped, suite green

**The fixer un-gates as they go.** Per bug: run its repro with the gate on and watch it
fail, apply the fix, watch it pass, then delete the `@bughunt` decorator from that test
only. It becomes a permanent regression test and the bug cannot come back silently.

Remediation document: docs/plans/bug-hunt-remediation-2026-11-03.md

Deliberately no module-level `BUSINESS_RULES` declaration (see the 2026-08-28 file):
these tests are evidence of defects, not covering fixtures for catalogued rules.

This sweep aimed at what the four earlier hunts did not reach: the hooks and merge-gate
wiring (`.claude/hooks/`, `templates/spec-repo/`), `tools/backfill_outcome_ids.py`, and
sibling gaps beside fixes merged since 2026-09-26.
"""

import io
import json
import subprocess
import sys
from pathlib import Path

import pytest

from tests.bughunt_gate import bughunt
from tests.test_bughunt_repro_2026_08_28 import _node, _scene, _support, _validate

_ROOT = Path(__file__).resolve().parent.parent
_HOOKS = _ROOT / "templates" / "spec-repo" / ".claude" / "hooks"


# ─── Shared: what a Claude Code hook's output actually delivers to Claude ─────
#
# From the Claude Code hooks reference (code.claude.com/docs/en/hooks), verbatim:
#   "For most events, Claude Code writes stdout to the debug log and doesn't show it in
#    the transcript. The exceptions are UserPromptSubmit, UserPromptExpansion,
#    SessionStart, and PostModelSwitch ..."
#   "To surface a warning to Claude from a PostToolUse or PostToolUseFailure hook, exit 2
#    instead so Claude sees the stderr even though the tool already ran."
#   (exit 2, blocking events) "The message that comes with the block is your hook's stderr."
# The JSON routes (hookSpecificOutput.additionalContext; decision/reason; PreToolUse
# permissionDecision + permissionDecisionReason) are also documented channels. Any of them
# is a correct fix; plain stdout on exit 0 is not.

def _text_claude_sees(code: int, stdout: str, stderr: str) -> str:
    """The text that reaches the model through any documented channel, or ''."""
    if code == 2:
        return stderr
    if code == 0 and stdout.strip():
        try:
            payload = json.loads(stdout)
        except json.JSONDecodeError:
            return ""  # plain stdout on exit 0 goes to the debug log only
        if not isinstance(payload, dict):
            return ""
        hso = payload.get("hookSpecificOutput") or {}
        parts = [
            hso.get("additionalContext") or "",
            hso.get("permissionDecisionReason") or "",
            payload.get("reason") or "",
        ]
        return "\n".join(p for p in parts if p)
    return ""


def _load_editor_hook():
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "validate_node_bughunt", _HOOKS / "validate_node.py")
    hook = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hook)
    return hook


def _drive_editor_hook(tmp_path, monkeypatch, capsys, validator_stdout: str,
                       validator_returncode: int = 0, validator_stderr: str = ""):
    """Run validate_node.main() over one edited node, with the validator's reply faked.

    Everything from reading stdin to reporting runs for real; only the subprocess that
    runs the engine is intercepted, exactly as tests/test_universes_root_config.py does.
    """
    hook = _load_editor_hook()
    root = tmp_path / "universes"
    node = root / "demo" / "scenes" / "scene.x.md"
    node.parent.mkdir(parents=True)
    node.write_text("x", encoding="utf-8")

    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(
        {"tool_input": {"file_path": str(node)}})))
    monkeypatch.setattr(hook, "universe_root", lambda _p: root)
    monkeypatch.setattr(hook, "engine_command", lambda _r: ["nsm-validate"])

    class _Done:
        stdout = validator_stdout
        stderr = validator_stderr
        returncode = validator_returncode

    monkeypatch.setattr(hook.subprocess, "run", lambda *a, **k: _Done())

    code = 0
    try:
        hook.main()
    except SystemExit as exc:
        code = exc.code or 0
    out = capsys.readouterr()
    return code, out.out, out.err


# ─── BUG-D01 · the editor hook's findings never reach Claude ─────────────────
# templates/spec-repo/.claude/hooks/validate_node.py:171 (and the identical copy in
# .claude/hooks/) prints the BLOCKING/WARNINGS report with print() and falls off the end
# of main() — exit 0, plain text on stdout. For a PostToolUse hook that is the one
# channel Claude Code does NOT show the model: it goes to the debug log. So an edit that
# introduces a blocking finding is reported to nobody. The hook's own docstring says it
# "Injects blocking violations and warnings into the next Claude turn"; the spec-repo
# README says it "feeds blocking findings straight back into the session"; ROADMAP says
# "The local tier enforces in Claude Code only, because a PostToolUse hook runs". The
# hook runs; its result goes nowhere.

def test_editor_hook_delivers_blocking_findings_to_claude(tmp_path, monkeypatch, capsys):
    report = {"universes": [{"overall": "fail", "issues": [{
        "node_id": "scene.x", "field": "location", "severity": "block",
        "reason": "references location.ghost which does not exist"}]}]}
    code, out, err = _drive_editor_hook(tmp_path, monkeypatch, capsys, json.dumps(report))
    seen = _text_claude_sees(code, out, err)
    assert "location.ghost" in seen, (
        "a blocking finding from the PostToolUse hook must reach Claude through a "
        "documented channel (exit 2 + stderr, or JSON additionalContext/decision). "
        f"Got exit {code}, stdout={out!r}, stderr={err!r} — plain stdout on exit 0 is "
        "written to the debug log only, so Claude never sees the finding"
    )


# ─── BUG-D06 · a validator crash is a silent pass in the editor hook ──────────
# validate_node.py:138-141: if the validator's stdout is not JSON — it crashed with a
# traceback, ran out of memory, was killed — the hook does `sys.exit(0)` with no output.
# The hook's own comment at :124 says a silent no-op is the worst failure ("the author
# edits nodes for an hour believing they are being validated"); this path is that, for
# the case where the validator itself broke. Same for `universes: []` at :143-145.

def test_editor_hook_reports_a_validator_crash_instead_of_passing(tmp_path, monkeypatch, capsys):
    code, out, err = _drive_editor_hook(
        tmp_path, monkeypatch, capsys, validator_stdout="", validator_returncode=1,
        validator_stderr="Traceback (most recent call last):\n  ...\nKeyError: 'x'\n")
    seen = _text_claude_sees(code, out, err)
    assert seen.strip(), (
        "the validator produced no report (it crashed), and the hook exited "
        f"{code} with nothing Claude can see (stdout={out!r}, stderr={err!r}). A "
        "validator that could not run must be reported, not read as a pass"
    )


# ─── BUG-D07 · the protected-file fence's reason never reaches Claude ────────
# .claude/hooks/protect_files.py:99-110 and :115-132 print the block explanation to
# STDOUT and exit 2. The exit code blocks the edit (that part works), but for an exit-2
# block "the message that comes with the block is your hook's stderr" — which is empty.
# Claude sees a bare block with no reason, so the four-step approval protocol the message
# spells out ("State the specific rule being changed (BR-ID) ... say 'approved'") is never
# delivered. The fence holds; its instructions vanish.

@bughunt
def test_protected_file_block_reason_reaches_claude():
    target = _ROOT / "nsm" / "meta.schema.yaml"
    proc = subprocess.run(
        [sys.executable, str(_ROOT / ".claude" / "hooks" / "protect_files.py")],
        input=json.dumps({"tool_input": {"file_path": str(target)}}),
        capture_output=True, text=True, encoding="utf-8",
    )
    seen = _text_claude_sees(proc.returncode, proc.stdout, proc.stderr)
    blocked = proc.returncode == 2 or "deny" in proc.stdout
    assert blocked, f"the fence must still block (exit {proc.returncode})"
    assert "meta.schema.yaml" in seen, (
        "an exit-2 block shows Claude the hook's stderr; the reason (which file, and the "
        "approval protocol) was written to stdout and is lost. "
        f"stdout={proc.stdout[:120]!r}, stderr={proc.stderr!r}"
    )


# ─── Pre-commit hook harness (reused from tests/test_pre_commit_hook.py) ─────

from tests.test_pre_commit_hook import _BASH, _git, _repo, _run_hook  # noqa: E402

_needs_bash = pytest.mark.skipif(
    not _BASH, reason="needs bash and git")


# ─── BUG-D03 · moving a node out of a universe leaves that universe unchecked ─
# templates/spec-repo/pre-commit:55 lists staged paths with
# `git diff --cached --name-only --diff-filter=ACMRD`. `git diff` detects renames by
# default, and for a rename `--name-only` prints only the NEW path. So `git mv`ing a node
# from universe A to universe B stages one line naming B; A — which just lost a node its
# other nodes reference — is never validated, and the hook exits 0. This is BUG-A16
# (delete-only commits) through the sibling door: A16 added `D` to the filter, but a
# cross-universe move is not reported as a delete at all.

@bughunt
@_needs_bash
def test_moving_a_referenced_node_to_another_universe_validates_the_source(tmp_path):
    repo = _repo(tmp_path, "universes", toml=False)
    (repo / "universes" / "other" / "objects").mkdir(parents=True)
    _git(repo, "mv", "universes/demo/objects/object.o.md",
         "universes/other/objects/object.o.md")
    proc = _run_hook(repo, tmp_path)
    assert "validating universe: demo" in proc.stdout, (
        "scene.s in universe demo references object.o, which this commit moved to "
        "another universe; demo was never validated because --name-only reports only the "
        f"rename's destination.\n{proc.stdout}\n{proc.stderr}"
    )
    assert proc.returncode != 0, "a dangling reference was committed past the hook"


# ─── BUG-D04 · the hook validates the working tree, not what is being committed ─
# pre-commit:72 runs `nsm-validate --universe "$u"`, which reads files on disk. The commit
# contains the INDEX. Stage a broken node, then fix it in the editor without re-staging:
# the hook validates the fixed file, passes, and the broken version is committed. The
# hook's header says it is "the last check that runs on the author's machine"; it checks
# something other than what is being committed.

@bughunt
@_needs_bash
def test_the_hook_validates_the_staged_content_not_the_working_tree(tmp_path):
    repo = _repo(tmp_path, "universes", toml=False)
    scene = repo / "universes" / "demo" / "scenes" / "scene.s.md"
    good = scene.read_text(encoding="utf-8")
    scene.write_text(good.replace('"object.o"', '"object.missing"'), encoding="utf-8")
    _git(repo, "add", "-A")                      # the broken version is staged
    scene.write_text(good, encoding="utf-8")     # working tree repaired, not staged
    staged = _git(repo, "show", ":universes/demo/scenes/scene.s.md").stdout
    assert "object.missing" in staged, "fixture: the index must hold the broken node"
    proc = _run_hook(repo, tmp_path)
    assert proc.returncode != 0, (
        "the index (what this commit records) references object.missing, but the hook "
        "validated the repaired working-tree copy and let the commit through.\n"
        f"{proc.stdout}\n{proc.stderr}"
    )


# ─── BUG-D08 · a universe root containing regex characters matches nothing ────
# pre-commit:56 builds `grep -E "^${match_prefix}[^/]+/.*\.md$"` with the root pasted in
# unescaped. A root named `spec+v2/universes` becomes the pattern `spec+v2` — "spe", one or
# more "c", "v2" — which does not match the literal `spec+v2/`. No staged path matches,
# `$universes` is empty, and the hook exits 0 having validated nothing: the BR-G12
# silent-green failure, via a directory name the config loader accepts.

@bughunt
@_needs_bash
def test_a_root_with_regex_characters_is_still_validated(tmp_path):
    root = "spec+v2/universes"
    repo = _repo(tmp_path, root, toml=True)
    scene = repo / root / "demo" / "scenes" / "scene.s.md"
    scene.write_text(scene.read_text(encoding="utf-8")
                     .replace('"object.o"', '"object.missing"'), encoding="utf-8")
    _git(repo, "add", "-A")
    proc = _run_hook(repo, tmp_path)
    assert "validating universe: demo" in proc.stdout, (
        f"root {root!r} was pasted into a regex unescaped and matched no staged path.\n"
        f"{proc.stdout}\n{proc.stderr}"
    )
    assert proc.returncode != 0, "a dangling reference was committed past the hook"


# ─── BUG-D02 · the backfill renumbers stable outcome IDs ──────────────────────
# tools/backfill_outcome_ids.py:230-247 restamps every entry to `{scene-id}/o{n}` BY
# ARRAY POSITION. BR-S20 and meta.schema.yaml (scene.expected_outcomes.id) say the
# opposite: "the ID is stable under reordering and deletion" / "deleting a bullet does
# not renumber the survivors". Delete o1 from [o1, o2, o3] and re-run the tool (its
# docstring says re-running is a safe no-op): o2 becomes o1 and o3 becomes o2. Every test
# manifest and eval_result keyed on those IDs now points at a different outcome — a
# conformance claim silently re-attached to the wrong requirement.

@bughunt
def test_backfill_keeps_existing_outcome_ids_after_a_deletion(tmp_path):
    from tools.backfill_outcome_ids import backfill_scene

    path = tmp_path / "scene.x.md"
    path.write_text(_node({
        "id": "scene.x", "type": "scene", "version": "1.0", "status": "active",
        "owned_by": "t", "primary_character": "character.c", "location": "location.l",
        "object": "object.o",
        "expected_outcomes": [
            {"id": "scene.x/o2", "outcome": "second outcome"},
            {"id": "scene.x/o3", "outcome": "third outcome"},
        ],
        "connections": {},
    }), encoding="utf-8")

    backfill_scene(path, dry_run=False)

    import re
    header = json.loads(re.search(r"```json\s*\n(.*?)\n```", path.read_text(encoding="utf-8"),
                                  re.DOTALL).group(1))
    ids = {e["outcome"]: e["id"] for e in header["expected_outcomes"]}
    assert ids == {"second outcome": "scene.x/o2", "third outcome": "scene.x/o3"}, (
        "well-formed outcome IDs are stable under deletion (BR-S20); the backfill "
        f"renumbered the survivors by position: {ids}"
    )


# ─── BUG-D05 · story entry conditions are never resolved ──────────────────────
# A story's `entry_conditions[]` takes the same typed `{source, outcome}` shape a scene
# precondition does (the schema calls it "equivalent to a scene precondition applied to
# the whole journey", and curriculum-unit uses it). For scenes, BR-I1/BR-I8 check that the
# source exists and declares the outcome. For stories nothing does: Pass 2 never reads
# entry_conditions, Pass 3 reads only `condition_id` (3.11a) and whether any `source` key
# exists (3.11b). A typo'd outcome or a deleted source validates clean.

def _story(sid: str, scenes: list, **extra) -> str:
    h = {"id": sid, "type": "story", "version": "1.0", "status": "active",
         "owned_by": "t", "character": "character.c", "scenes": scenes}
    h.update(extra)
    return _node(h)


@bughunt
@pytest.mark.parametrize("entry", [
    {"source": "scene.ghost", "outcome": "done"},        # source is not a node
    {"source": "scene.a", "outcome": "typo-not-declared"},  # source never produces it
], ids=["missing-source", "undeclared-outcome"])
def test_a_typed_story_entry_condition_must_resolve(entry):
    files = {
        **_support(),
        "scene.a.md": _scene("a", world_change=[{"id": "done", "description": "d"}]),
        "scene.b.md": _scene("b"),
        "story.p.md": _story("story.p", ["scene.a"], connections={"leads_to": ["story.s"]}),
        "story.s.md": _story("story.s", ["scene.b"], entry_conditions=[entry]),
    }
    result = _validate(files)
    hits = [i for i in result["failures"] + result["warnings"]
            if i.node_id == "story.s" and "entry_conditions" in (i.field or "")]
    assert hits, (
        f"story.s requires {entry} to begin, which nothing in the graph can produce, "
        "and the validator reported nothing about it (a scene precondition with the same "
        "shape is blocked by BR-I1/BR-I8)"
    )


# ─── BUG-D09 · the BUG-A01 branch reintroduced the BUG-C01 crash ──────────────
# tools/continuity_check.py:237 — the branch added for BUG-A01 ("the suite ran, but none
# of this scene's covering tests has a result") reads
# `threshold = scene.get("pass_threshold", 1.0)` and formats it with `:.2f`. The sibling
# branch fourteen lines below carries the BUG-C01 fix and its comment explaining exactly
# why `.get(..., 1.0)` is wrong: an explicit null keeps the key, so the default never
# applies. A plan scene with `pass_threshold: null` whose covering test has no result
# crashes the conformance run with TypeError instead of reporting BR-CT8.

@bughunt
def test_null_threshold_on_an_unjudged_scene_is_a_finding_not_a_traceback():
    from tools.continuity_check import check

    def scene(name, threshold):
        return {"scene": f"scene.{name}", "status": "active", "pass_threshold": threshold,
                "layer_3_ready": True, "adversarial": [], "nfr_checks": [],
                "assertions": [{"outcome_id": f"scene.{name}/o1", "traceable": True}]}

    plan = {"universe": {"id": "universe.u"},
            "tests": [scene("a", None), scene("b", 1.0)]}
    manifest = {
        "manifest_version": "1.0",
        "provenance": {"extractor": "x@1", "method": "runner-collection",
                       "collected_at": "2026-11-03T00:00:00Z"},
        "tests": [
            {"test_id": "tests/t.py::test_a", "scene": "scene.a",
             "asserts": ["scene.a/o1"], "kind": "", "nfr_checks": []},
            {"test_id": "tests/t.py::test_b", "scene": "scene.b",
             "asserts": ["scene.b/o1"], "kind": "", "nfr_checks": []},
        ],
        # The suite ran (results present) but test_a has no result.
        "results": [{"test_id": "tests/t.py::test_b", "outcome": "pass", "duration_ms": 1}],
    }
    from tools.continuity_manifest import ManifestError

    try:
        report = check(plan, manifest)
    except ManifestError:
        return  # also correct: refusing the malformed plan with a named error
    except TypeError as exc:
        pytest.fail(f"pass_threshold: null crashed the BUG-A01 branch: {exc!r} — the "
                    "sibling branch already handles null (BUG-C01)")
    assert any(f.get("rule") == "BR-CT8" and f.get("scene") == "scene.a"
               for f in report["findings"]), report["findings"]


# ─── BUG-D10 · trailing spaces on a final line without a newline rot the hash ─
# nsm/_canonical.py:100-113 strips trailing whitespace with `[ \t]+\n` — only on lines
# that END in a newline — and only afterwards normalises the final newline. A body whose
# last line is `text   ` with no newline keeps its spaces; add the newline (an
# end-of-file-fixer, editor-on-save, git) and they are stripped. So hash(body) !=
# hash(body + "\n") whenever the last line has trailing whitespace: exactly the BUG-14
# false-stale that ADR 0006's correction removed, surviving in one sub-case. Applies to
# both the body and the preamble region.

@bughunt
def test_adding_a_final_newline_after_trailing_spaces_does_not_change_the_hash():
    from nsm._canonical import content_hash

    header = '```json\n{"id": "scene.x", "type": "scene"}\n```\n'
    without = header + "\n# Scene\n\nLast line with trailing spaces   "
    assert content_hash(without) == content_hash(without + "\n"), (
        "the canonical form strips trailing whitespace per line and normalises the final "
        "newline; a file that differs only by an added final newline must hash the same"
    )


# ─── BUG-D11 · backfill over a misspelled universe reports success ───────────
# tools/backfill_outcome_ids.py:276-278: `--universe nope` globs a directory that does not
# exist, finds zero scenes, prints "0 changed ... (across 0 scene files)" and exits 0.
# Every other entry point refuses a zero-node scope (BR-G12/BR-G19,
# tests/test_universes_root_config.py::test_every_entry_point_refuses_a_zero_node_scope);
# this one was not in that list.

@bughunt
def test_backfill_refuses_a_universe_that_does_not_exist():
    proc = subprocess.run(
        [sys.executable, str(_ROOT / "tools" / "backfill_outcome_ids.py"),
         "--universe", "no-such-universe-bughunt", "--dry-run"],
        cwd=_ROOT, capture_output=True, text=True, encoding="utf-8",
    )
    assert proc.returncode != 0, (
        "a misspelled --universe processed zero scenes and exited 0:\n" + proc.stdout
    )


# ─── BUG-D16 · the editor hook validates nothing in a default-layout spec repo ─
# Found while verifying the D01 fix against a real repo. validate_node.universe_root()
# runs `nsm-context root` with cwd = the edited file's directory. Only the config-file
# lookup walks up from there; the default `universes/` lookup is cwd-only
# (nsm/_root.py resolve_universes_dir, step 2). So in a spec repo using the default
# layout with no .story-complete.toml — the README's primary setup — the engine answers
# `<scenes-dir>/universes`, which does not exist, the hook returns None and exits 0. It
# validated nothing, silently. Hidden in this repo by the beside-the-engine fallback and
# in Chronium by its config file.

def test_editor_hook_validates_a_default_layout_spec_repo(tmp_path, monkeypatch, capsys):
    hook = _load_editor_hook()
    repo = tmp_path / "spec"
    universe = repo / "universes" / "demo"
    folders = {"character": "characters", "location": "locations",
               "object": "objects", "scene": "scenes"}
    files = {**_support(),
             "scene.s.md": _scene("s").replace('"location.l"', '"location.ghost"')}
    for name, text in files.items():
        folder = universe / folders[name.split(".")[0]]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text, encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=repo, capture_output=True)
    node = universe / "scenes" / "scene.s.md"

    # The source tree's engine, not whatever is installed on this machine.
    monkeypatch.setattr(hook, "resolver_command",
                        lambda _p: [sys.executable, str(_ROOT / "tools" / "nsm_context.py")])
    monkeypatch.setattr(hook, "engine_command",
                        lambda _p: [sys.executable, str(_ROOT / "nsm" / "validate.py")])
    monkeypatch.setenv("CLAUDE_PROJECT_DIR", str(repo))
    monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(
        {"tool_input": {"file_path": str(node)}})))

    code = 0
    try:
        hook.main()
    except SystemExit as exc:
        code = exc.code or 0
    out = capsys.readouterr()
    assert "location.ghost" in _text_claude_sees(code, out.out, out.err), (
        "an edit introducing a dangling reference in universes/demo of a spec repo with "
        f"no config file was not reported (exit {code}, stdout={out.out!r}, "
        f"stderr={out.err[:300]!r}) — the hook resolved the root from the scenes/ "
        "directory, found no universes/ there, and validated nothing"
    )
