"""Bug-hunt repro tests — 2026-08-28 sweep.

Each test asserts the **correct** behaviour of a defect that is live today, so each
FAILS while its bug is unfixed. That is what makes them evidence rather than opinion.
They are skipped unless `STORYCOMPLETE_BUGHUNT=1`, so the default suite stays green.

    STORYCOMPLETE_BUGHUNT=1 python -m pytest tests/test_bughunt_repro_2026_08_28.py -v
    python -m pytest tests/ -q          # repros skipped, suite green

**The fixer un-gates as they go.** Per bug: run its repro with the gate on and watch it
fail, apply the fix, watch it pass, then delete the `@bughunt` decorator from that test
only. It becomes a permanent regression test and the bug cannot come back silently.

Remediation document: docs/plans/bug-hunt-remediation-2026-08-28.md

Deliberately no module-level `BUSINESS_RULES` declaration: these tests are evidence of
defects, not covering fixtures for catalogued rules, and claiming BR coverage from here
would let a broken rule look covered (nsm/check_rule_coverage.py).
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

from tests.bughunt_gate import bughunt

_ROOT = Path(__file__).resolve().parent.parent


# ─── helpers ─────────────────────────────────────────────────────────────────

def _node(header: dict, prose: str = "\n# Node\n\n## Section\nBody.\n") -> str:
    return "```json\n" + json.dumps(header, indent=2) + "\n```\n" + prose


def _support() -> dict:
    """The three nodes every scene must reference, so a probe isolates one variable."""
    return {
        "character.c.md": _node({"id": "character.c", "type": "character",
                                 "version": "1.0", "status": "active", "owned_by": "t"}),
        "location.l.md": _node({"id": "location.l", "type": "location",
                                "version": "1.0", "status": "active", "owned_by": "t"}),
        "object.o.md": _node({"id": "object.o", "type": "object",
                              "version": "1.0", "status": "active", "owned_by": "t"}),
    }


def _scene(name: str, **extra) -> str:
    header = {"id": "scene." + name, "type": "scene", "version": "1.0",
              "status": "active", "owned_by": "t",
              "primary_character": "character.c", "location": "location.l",
              "object": "object.o"}
    header.update(extra)
    return _node(header)


def _validate(files: dict, **kwargs) -> dict:
    """Write a node set to a temp dir and run the whole validator over it."""
    from nsm._node_io import load_nodes
    from nsm.validate import validate_universe

    d = Path(tempfile.mkdtemp())
    try:
        for name, content in files.items():
            (d / name).write_text(content, encoding="utf-8")
        return validate_universe(load_nodes(d), **kwargs)
    finally:
        shutil.rmtree(d, ignore_errors=True)


def _reasons(result: dict, *severities: str) -> list:
    keys = {"block": "failures", "warn": "warnings", "inform": "informs"}
    out = []
    for sev in (severities or ("block", "warn", "inform")):
        out += [i.reason or "" for i in result[keys[sev]]]
    return out


def _cli(args: list, cwd: Path):
    """Run the validator CLI against the SOURCE tree, never a pip-installed copy —
    an installed engine can lag the working tree and silently answer for it."""
    env = dict(os.environ)
    env["PYTHONPATH"] = str(_ROOT)
    return subprocess.run(
        [sys.executable, "-c",
         "import sys; from nsm import _cli; sys.exit(_cli.main())", *args],
        cwd=str(cwd), capture_output=True, text=True, env=env,
    )


# ─── BUG-A01 · Continuity reports pass over evidence it never gathered ───────
# tools/continuity_check._layer_3 computes BR-CT8 only over `judged` — the covering
# tests that have an entry in results[]. When a scene's covering tests were all dropped
# from results[] (BUG-A02), `judged` is empty, BR-CT8 is skipped, every outcome resolves
# to "unknown", and the report still says result: pass with
# answered: ["coverage", "pass/fail"]. A conformance claim over evidence nobody gathered.

def test_conformance_never_claims_pass_over_unjudged_outcomes():
    from tools.continuity_check import check

    plan = {"universe": {"id": "universe.u"}, "tests": [
        {"scene": "scene.a", "status": "active", "pass_threshold": 1.0,
         "layer_3_ready": True, "adversarial": [], "nfr_checks": [],
         "assertions": [{"outcome_id": "scene.a/o1", "traceable": True}]},
        {"scene": "scene.b", "status": "active", "pass_threshold": 1.0,
         "layer_3_ready": True, "adversarial": [], "nfr_checks": [],
         "assertions": [{"outcome_id": "scene.b/o1", "traceable": True}]},
    ]}
    manifest = {
        "manifest_version": "1.0",
        "provenance": {"extractor": "x@1", "method": "runner-collection",
                       "collected_at": "2026-08-28T00:00:00+00:00",
                       "commit": "abc", "command": "pytest"},
        "tests": [
            {"test_id": "tests/t.py::test_a", "scene": "scene.a",
             "asserts": ["scene.a/o1"], "kind": "", "nfr_checks": []},
            {"test_id": "tests/t.py::TestG::test_b", "scene": "scene.b",
             "asserts": ["scene.b/o1"], "kind": "", "nfr_checks": []},
        ],
        # scene.b's covering test ran and FAILED, but its result never joined.
        "results": [{"test_id": "tests/t.py::test_a", "outcome": "pass",
                     "duration_ms": 1}],
    }

    report = check(plan, manifest)
    unjudged = set()
    for scene, outcomes in report["outcome_results"].items():
        if any(v == "unknown" for v in outcomes.values()):
            unjudged.add(scene)
    assert unjudged, "fixture no longer produces an unjudged outcome"
    # The invariant: a report carrying an unjudged outcome must not read as a clean
    # pass. Any of three honest answers satisfies it — a finding, a non-pass result,
    # or naming the scene in conformance_unknown.
    assert (
        report["result"] != "pass"
        or unjudged <= set(report["conformance_unknown"])
        or report["findings"]
    ), (
        "result=%r answered=%s over unjudged outcomes in %s, with "
        "conformance_unknown=%s and no findings"
        % (report["result"], report["answered"], sorted(unjudged),
           report["conformance_unknown"])
    )


# ─── BUG-A02 · the extractor builds a test_id that can never join ────────────
# run_suite() rebuilds a test_id from junit's dotted `classname`
# ("tests.test_x.TestG" -> "tests/test_x/TestG.py::test_b"), which is not the node id
# collect() reports ("tests/test_x.py::TestG::test_b"). build_manifest then filters
# results[] to ids present in tests[], so every class-based test's result is silently
# discarded — and that filter is what turns _check_results' loud ManifestError into
# silence.

def test_extractor_results_join_class_based_tests():
    from tools.extract_pytest import build_manifest, collect, run_suite

    proj = Path(tempfile.mkdtemp())
    try:
        (proj / "tests").mkdir()
        (proj / "tests" / "test_demo.py").write_text(
            '"""demo"""\n\n'
            'def test_module_level():\n'
            '    """scene.demo-one/o1 - module level."""\n'
            '    assert True\n\n\n'
            'class TestGrouped:\n'
            '    def test_in_a_class(self):\n'
            '        """scene.demo-two/o1 - class based."""\n'
            '        assert True\n',
            encoding="utf-8",
        )
        report = proj / ".junit.xml"
        results = run_suite(proj, [], report)
        report.unlink(missing_ok=True)
        collected, _ = collect(proj, [])
        manifest = build_manifest(proj, [], results)

        declared = {t["test_id"] for t in manifest["tests"]}
        joined = {r["test_id"] for r in manifest["results"]}
        class_based = [n for n in collected if n.count("::") >= 2]
        assert class_based, "fixture no longer collects a class-based test"

        # The invariant: a test the extractor declares and the runner judged carries
        # its result into the manifest. Nothing observed may be dropped in silence.
        assert declared <= joined, (
            "declared but unjoined: %s; run_suite produced ids %s"
            % (sorted(declared - joined), sorted(r["test_id"] for r in results))
        )
    finally:
        shutil.rmtree(proj, ignore_errors=True)


# ─── BUG-A03 · a named universe with no nodes reports PASS ──────────────────
# BR-G19 ("a run that validated nothing is not a pass") landed on the all-universes
# branch of _cli._main only. The --universe and --path branches load zero nodes and
# report Overall: PASS, exit 0. action.yml runs the --universe form.

@pytest.mark.parametrize("mode", ["universe", "path"])
def test_validating_an_empty_universe_is_not_a_pass(mode):
    repo = Path(tempfile.mkdtemp())
    try:
        (repo / "universes" / "hollow").mkdir(parents=True)
        args = (["--universe", "hollow"] if mode == "universe"
                else ["--path", "universes/hollow"])
        proc = _cli(args, repo)
        # The invariant is BR-G19's own words: a verdict must state the scope it
        # covered, and zero nodes is not a pass. Any non-zero exit satisfies it.
        assert proc.returncode != 0, (
            "nsm-validate %s over a directory holding no node files exited 0.\n"
            "stdout:\n%s\nstderr:\n%s" % (" ".join(args), proc.stdout, proc.stderr)
        )
    finally:
        shutil.rmtree(repo, ignore_errors=True)


# ─── BUG-A04 · an empty resolution_note unblocks a contradiction ─────────────
# _pass3_graph.py:106 tests `"resolution_note" not in node.header` — key presence, not
# a documented decision. `resolution_note: ""` or `: null` clears the block. Rule #4 in
# CLAUDE.md is non-negotiable and merge-blocking.

@pytest.mark.parametrize("note", ["", None, "   "])
def test_empty_resolution_note_does_not_resolve_a_contradiction(note):
    files = _support()
    files["scene.a.md"] = _scene("a", connections={"contradicts": ["scene.b"]},
                                 resolution_note=note)
    files["scene.b.md"] = _scene("b")
    result = _validate(files)
    assert any("contradict" in r for r in _reasons(result, "block")), (
        "resolution_note=%r cleared the merge block; pass_3_result=%s"
        % (note, result["pass_3_result"])
    )


# ─── BUG-A05 · a duplicate node id silently deletes a node ──────────────────
# load_nodes keys on header["id"] with no collision guard, so of two files declaring the
# same id the later path wins and the earlier node vanishes from the corpus entirely —
# no error, no warning. Pass 1 guards duplicate expected_outcomes[].id and the manifest
# layer guards duplicate test_id; the graph's own primary key is unguarded.

def test_duplicate_node_id_across_files_is_reported():
    from nsm._node_io import load_nodes
    from nsm._pass1 import run_pass1

    d = Path(tempfile.mkdtemp())
    try:
        for name, content in _support().items():
            (d / name).write_text(content, encoding="utf-8")
        (d / "scene.first.md").write_text(
            _scene("dup", world_change=[{"id": "from_first", "description": "d"}]),
            encoding="utf-8")
        (d / "scene.second.md").write_text(
            _scene("dup", world_change=[{"id": "from_second", "description": "d"}]),
            encoding="utf-8")

        nodes = load_nodes(d)
        issues = run_pass1(nodes)
        # The invariant: two files claiming one id must not pass in silence. Either the
        # loader keeps both, or something blocks — either is a correct fix.
        kept_both = len(nodes) == 5
        blocked = any(i.severity == "block" for i in issues)
        assert kept_both or blocked, (
            "two files declare id 'scene.dup'; the loader kept %s and Pass 1 raised "
            "no block — one node was discarded with no diagnostic" % sorted(nodes)
        )
    finally:
        shutil.rmtree(d, ignore_errors=True)


# ─── BUG-A06 · a scene with null bindings passes Pass 1 and Pass 2 ──────────
# _p1_check_required_fields tests `rf not in h` (presence, not value) and
# _p2_check_scene_refs skips a falsy ref (`if ref and ref not in nodes`). A scene whose
# primary_character, location and object are all null therefore validates clean — and
# silently drops out of object coverage, character coverage and focalization.

@pytest.mark.parametrize("empty", [None, ""])
def test_scene_with_empty_required_reference_is_reported(empty):
    files = _support()
    files["scene.hole.md"] = _scene("hole", primary_character=empty,
                                    location=empty, object=empty)
    result = _validate(files)
    about_scene = [i for i in result["failures"] + result["warnings"]
                   if i.node_id == "scene.hole"]
    assert about_scene, (
        "scene.hole declares primary_character/location/object = %r and neither pass "
        "said anything: pass_1=%s, pass_2=%s"
        % (empty, result["pass_1_result"], result["pass_2_result"])
    )


# ─── BUG-A07 · an explicit JSON null in a list field crashes the validator ───
# Nineteen call sites read a list-valued header field as `.get(key, [])` with no `or []`
# guard, so an author writing `"follows_from": null` gets an uncaught TypeError instead
# of a finding. The rest of the codebase uses the `or []` form.

@pytest.mark.parametrize("field,header_patch", [
    pytest.param("secondary_characters", {"secondary_characters": None},
                 id="secondary_characters"),
    pytest.param("connections.follows_from", {"connections": {"follows_from": None}},
                 id="follows_from"),
    pytest.param("connections.contradicts", {"connections": {"contradicts": None}},
                 id="contradicts"),
    pytest.param("connections.foreshadows", {"connections": {"foreshadows": None}},
                 id="foreshadows"),
])
def test_null_list_field_is_a_finding_not_a_traceback(field, header_patch):
    files = _support()
    files["scene.x.md"] = _scene("x", **header_patch)
    try:
        _validate(files)
    except TypeError as exc:
        pytest.fail(
            "an explicit null in %s raised %r instead of producing a finding — the "
            "merge gate dies with a traceback rather than telling the author what is "
            "wrong" % (field, exc)
        )


# ─── BUG-A08 · v1 and v1.0 are not the same milestone ───────────────────────
# _milestone_parts splits on [.-] and compares the resulting lists, so a shorter list is
# strictly less than a longer one that extends it. --as-of v1 therefore stubs out every
# node milestoned v1.0, and forward-coherence warns that a v1.0 source "ships after" a
# v1 consumer.

def test_equivalent_milestone_spellings_compare_equal():
    from nsm._header import _milestone_le

    assert _milestone_le("v1.0", "v1") and _milestone_le("v1", "v1.0"), (
        "v1 and v1.0 name the same milestone but do not compare equal — "
        "`--as-of v1` silently excludes every v1.0 node from validation"
    )


# ─── BUG-A09 · a release candidate sorts after its own release ──────────────
# "v2.0-rc1" -> [(0,2),(0,0),(1,'rc1')] which is GREATER than "v2.0" -> [(0,2),(0,0)].
# `--as-of v2.0` therefore stubs out the v2.0 release candidates.

def test_release_candidate_precedes_its_release():
    from nsm._header import _milestone_le

    assert _milestone_le("v2.0-rc1", "v2.0"), (
        "v2.0-rc1 compares as shipping after v2.0 — `--as-of v2.0` excludes its own "
        "release candidates"
    )


# ─── BUG-A10 · status: null silently disables BR-DP2 ────────────────────────
# Four sites in _pass2.py read `h.get("status", "active")`, which returns None for an
# explicit null, while _participation.node_status reads `... or "active"` and returns
# "active". BR-DP2's `if status != "active": return` then skips the retirement warning.
# The existing ratchet cannot see these sites: its regex is anchored on the identifier
# `header`, and _pass2 names the local `h`.

def test_explicit_null_status_still_reports_a_retired_reference():
    files = _support()
    files["character.old.md"] = _node({
        "id": "character.old", "type": "character", "version": "1.0",
        "status": "deprecated", "owned_by": "t"})
    files["scene.ref.md"] = _node({
        "id": "scene.ref", "type": "scene", "version": "1.0", "owned_by": "t",
        "status": None, "primary_character": "character.old",
        "location": "location.l", "object": "object.o"})
    # Asked of Pass 2 directly, not through the whole pipeline. Since BUG-A06 the full
    # run blocks a `status: null` at Pass 1 (BR-S1: a required field must hold a value)
    # and skips Pass 2 for that node, so the pipeline now reports the author's mistake
    # one pass earlier. Pass 2 documents itself as safe to call on its own (BUG-C06), and
    # its four reads of the field were still wrong — so that is where the regression is.
    from nsm._node_io import load_nodes
    from nsm._pass2 import run_pass2

    d = Path(tempfile.mkdtemp())
    try:
        for name, content in files.items():
            (d / name).write_text(content, encoding="utf-8")
        issues = run_pass2(load_nodes(d), [])
    finally:
        shutil.rmtree(d, ignore_errors=True)
    assert any(i.severity == "warn" and "retirement is not complete" in (i.reason or "")
               for i in issues), (
        "a node with an explicit null status is treated as active everywhere except "
        "BR-DP2, which silently skips it"
    )


# ─── BUG-A11 · a condition satisfied only by unauthored scenes passes ───────
# BR-I13 blocks on `satisfied_by: []` because "no scene produces this world state".
# A satisfied_by naming only stub or deprecated scenes says exactly the same thing —
# _participation is explicit that a non-participating node "does not satisfy [a check]
# for anything still live" — and it passes.

@pytest.mark.parametrize("status", ["stub", "deprecated"])
def test_condition_satisfied_only_by_nonparticipating_scenes_is_unreachable(status):
    files = _support()
    files["scene.dead.md"] = _scene("dead", status=status)
    files["condition.k.md"] = _node({
        "id": "condition.k", "type": "condition", "version": "1.0",
        "status": "active", "owned_by": "t", "assertion": "the thing holds",
        "satisfied_by": ["scene.dead"]})
    result = _validate(files)
    assert any(i.node_id == "condition.k" and i.severity == "block"
               for i in result["failures"]), (
        "condition.k is satisfied only by a %s scene — no live scene produces this "
        "world state — and Pass 3 did not block (pass_3_result=%s)"
        % (status, result["pass_3_result"])
    )


# ─── BUG-A12 · Pass 4 silently skips an assertion whose subject is missing ──
# Every assertion type guards with `if subj_node is None: continue`. A subject that was
# renamed, deleted, or typed wrong makes the assertion a no-op and Pass 4 reports pass.
# This is the same defect test_fixture_contract.py was written for one layer up, where
# three declared assertions were dead and the fixture still reported green.

def test_pass4_assertion_with_an_unresolvable_subject_is_reported():
    files = _support()
    files["scene.real.md"] = _scene(
        "real", world_change=[{"id": "real_outcome", "description": "d"}])
    files["universe.u.md"] = _node({
        "id": "universe.u", "type": "universe", "version": "1.0", "status": "active",
        "owned_by": "t", "genre": "product-spec", "universe_role": "standard",
        "assertions": [{"id": "assert.typo", "type": "outcome_exists",
                        "subject": "scene.typoed", "outcome": "whatever"}]})
    result = _validate(files)
    assert any(i.pass_num == 4 for i in result["failures"] + result["warnings"]), (
        "assert.typo names a subject that does not exist; the assertion never ran and "
        "pass_4_result=%s" % result["pass_4_result"]
    )


# ─── BUG-A13 · Pass 4 silently ignores an unrecognised assertion type ───────
# The dispatch is an if/elif chain with no else, so a misspelled `type` is a no-op and
# the universe reports pass over an assertion nobody evaluated.

def test_pass4_unrecognised_assertion_type_is_reported():
    files = _support()
    files["scene.real.md"] = _scene(
        "real", world_change=[{"id": "real_outcome", "description": "d"}])
    files["universe.u.md"] = _node({
        "id": "universe.u", "type": "universe", "version": "1.0", "status": "active",
        "owned_by": "t", "genre": "product-spec", "universe_role": "standard",
        "assertions": [{"id": "assert.misspelled", "type": "outcome_exsits",
                        "subject": "scene.real", "outcome": "nope"}]})
    result = _validate(files)
    # Any pass will do. The fix registers the type vocabulary (BR-S17), so Pass 1 now
    # blocks the misspelling and Pass 4 never runs; the invariant is that the assertion
    # is not skipped in silence, not which pass says so.
    assert any("outcome_exsits" in (i.reason or "") and i.severity == "block"
               for i in result["failures"]), (
        "assert.misspelled declares type 'outcome_exsits', which no branch handles; "
        "it was silently skipped and pass_4_result=%s" % result["pass_4_result"]
    )


# ─── BUG-A14 · moving text across the header fence keeps the signature valid ─
# canonicalize() builds the body as `norm[:fence.start] + norm[fence.end:]` — two
# regions concatenated with no separator. Relocating content from above the header to
# below it therefore produces an identical content hash, and BR-S19 does not notice.
# The docstring states the preamble is covered precisely so "an edit [cannot] land in
# front of a signed header without rotting the signature".

@bughunt
def test_moving_body_text_across_the_header_fence_rots_the_signature():
    from nsm._canonical import content_hash

    fence = '```json\n{\n  "id": "scene.x",\n  "type": "scene"\n}\n```'
    above = "\nAPPROVED BY LEGAL\n" + fence + "\nBody text\n"
    below = fence + "\nAPPROVED BY LEGAL\n\nBody text\n"
    assert content_hash(above) != content_hash(below), (
        "moving a line from above the header fence to below it leaves the content "
        "hash unchanged — a signed node's visible content can be rearranged without "
        "invalidating its signature"
    )


# ─── BUG-A15 · an empty milestone means two different things ────────────────
# _p3_check_milestone_boundary_report gates on `sm is None`, so a scene declaring
# `milestone: ""` falls through to _milestone_le("", m) — which is False for every
# numeric milestone, because "" parses to [(1, "")] and type-tag 1 sorts after 0. Pass
# 3.13 and apply_milestone_filter both treat an empty milestone as evergreen.

def test_empty_milestone_is_evergreen_everywhere():
    from nsm._header import _milestone_le

    assert _milestone_le("", "v1"), (
        'a scene with milestone: "" is treated as evergreen by the forward-coherence '
        'check and by --as-of, but as later-than-everything by the milestone boundary '
        'report — its world changes are excluded from every milestone'
    )


# ─── BUG-A16 · the pre-commit hook is blind to deletions ────────────────────
# templates/spec-repo/pre-commit filters staged paths with `--diff-filter=ACM`, which
# excludes D. A commit that only deletes node files stages nothing the hook can see, so
# `$universes` is empty and it exits 0 — while deleting a referenced scene is exactly
# what breaks the graph.

@bughunt
def test_pre_commit_hook_sees_deleted_nodes():
    hook = (_ROOT / "templates" / "spec-repo" / "pre-commit").read_text(encoding="utf-8")
    assert "--diff-filter=ACMD" in hook or "--diff-filter=ACMRD" in hook, (
        "the hook uses --diff-filter=ACM, so a commit that only deletes node files "
        "stages nothing it can see and exits 0 without validating — deleting a "
        "referenced scene passes the gate silently"
    )


# ─── BUG-A17 · the hook's root resolution is GNU-only ───────────────────────
# `realpath --relative-to=` does not exist in BSD realpath (macOS), so the `|| echo
# "universes"` fallback fires and the hook filters staged paths against the hardcoded
# default prefix. That is verbatim the defect the comment above it says was fixed: a
# repo declaring `universes_root = "universe"` matches nothing and the hook exits green.

@bughunt
def test_pre_commit_root_prefix_has_no_silent_platform_fallback():
    hook = (_ROOT / "templates" / "spec-repo" / "pre-commit").read_text(encoding="utf-8")
    if "realpath --relative-to" not in hook:
        return  # rewritten portably — the defect is gone
    pytest.fail(
        "the hook derives its path prefix with `realpath --relative-to=`, which BSD "
        "realpath (macOS) does not support, and falls back to `echo \"universes\"`. "
        "On macOS a repo with a declared universes_root matches no staged path and "
        "the hook exits 0 having validated nothing — the exact failure its own "
        "comment says it fixed."
    )


# ─── BUG-A18 · the fixture corpus can shrink in silence ─────────────────────
# run_test_mode discovers fixtures by globbing for directories containing expected.yaml
# and prints "{passed}/{total}" over whatever it found. Nothing pins the expected count,
# so deleting a fixture directory — or renaming its expected.yaml — removes it from the
# pre-PR gate and the run still reports "All fixtures passed."

def test_fixture_corpus_size_is_pinned():
    import yaml

    manifest = yaml.safe_load(
        (_ROOT / "nsm" / "test" / "CORPUS.yaml").read_text(encoding="utf-8")) or {}
    present = sum(
        1 for d in (_ROOT / "nsm" / "test").iterdir()
        if d.is_dir() and (d / "expected.yaml").exists()
    )
    pinned = manifest.get("fixture_count")
    assert pinned is not None, (
        "nsm/test/CORPUS.yaml pins no fixture_count; %d fixtures are present and a "
        "deleted one would leave `--test` reporting 'All fixtures passed.' over a "
        "smaller corpus" % present
    )
    assert pinned == present, (
        "CORPUS.yaml pins %s fixtures; %d present" % (pinned, present)
    )
