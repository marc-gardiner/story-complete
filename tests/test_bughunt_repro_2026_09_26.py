"""Bug-hunt repro tests — 2026-09-26 sweep.

Each test asserts the **correct** behaviour of a defect that is live today, so each
FAILS while its bug is unfixed. That is what makes them evidence rather than opinion.
They are skipped unless `STORYCOMPLETE_BUGHUNT=1`, so the default suite stays green.

    STORYCOMPLETE_BUGHUNT=1 python -m pytest tests/test_bughunt_repro_2026_09_26.py -v
    python -m pytest tests/ -q          # repros skipped, suite green

**The fixer un-gates as they go.** Per bug: run its repro with the gate on and watch it
fail, apply the fix, watch it pass, then delete the `@bughunt` decorator from that test
only. It becomes a permanent regression test and the bug cannot come back silently.

Remediation document: docs/plans/bug-hunt-remediation-2026-09-26.md

Deliberately no module-level `BUSINESS_RULES` declaration (see the 2026-08-28 file):
these tests are evidence of defects, not covering fixtures for catalogued rules, and
claiming BR coverage from here would let a broken rule look covered
(nsm/check_rule_coverage.py).

Every finding here was verified by direct reproduction against the live code (not just
read), and cross-checked against tests/test_ratchets.py and every prior
tests/test_bughunt_repro*.py to confirm it is not already known/gated/fixed.
"""

import json
import tempfile
from pathlib import Path

import pytest

from tests.bughunt_gate import bughunt
from tests.test_bughunt_repro_2026_08_28 import _node, _scene, _support, _validate


# ─── BUG-C01 · pass_threshold: null crashes Continuity Layer 3 ───────────────
# tools/continuity_plan.py:265 does `header.get("pass_threshold", 1.0)`. A default only
# applies when the key is ABSENT; a scene declaring `pass_threshold: null` keeps the key,
# so this returns None, not 1.0 — the exact shape nsm/_pass1.py's own
# `_p1_check_pass_threshold` (`if pt is not None:`) treats as equivalent to absent, so
# Pass 1 raises no finding and the plan is built with a null threshold. That null then
# reaches tools/continuity_check.py:230-231 (`threshold = scene.get("pass_threshold",
# 1.0)`, then `if rate < threshold:`), which crashes the whole Continuity conformance
# run with a raw TypeError the moment any covering test has actually been judged —
# the merge-relevant "does this scene pass?" check dies instead of reporting a finding.

@bughunt
def test_null_pass_threshold_is_a_finding_not_a_traceback():
    from tools.continuity_check import check

    plan = {"universe": {"id": "universe.u"}, "tests": [
        {"scene": "scene.a", "status": "active", "pass_threshold": None,
         "layer_3_ready": True, "adversarial": [], "nfr_checks": [],
         "assertions": [{"outcome_id": "scene.a/o1", "traceable": True}]},
    ]}
    manifest = {
        "manifest_version": "1.0",
        "provenance": {"extractor": "x@1", "method": "runner-collection",
                       "collected_at": "2026-09-26T00:00:00Z"},
        "tests": [{"test_id": "tests/t.py::test_a", "scene": "scene.a",
                   "asserts": ["scene.a/o1"], "kind": "", "nfr_checks": []}],
        "results": [{"test_id": "tests/t.py::test_a", "outcome": "pass",
                     "duration_ms": 1}],
    }
    try:
        check(plan, manifest)
    except TypeError as exc:
        pytest.fail(
            f"pass_threshold: null raised {exc!r} instead of producing a finding — "
            "the Continuity conformance run (the merge-relevant pass/fail check) dies "
            "with a traceback rather than telling the author the threshold is invalid. "
            "nsm/_pass1.py treats an explicit null the same as absent, so Pass 1 lets "
            "it through; continuity_plan.py's `header.get('pass_threshold', 1.0)` then "
            "returns None (the key IS present), and continuity_check.py compares "
            "`rate < None`."
        )


# ─── BUG-C02 · an unhashable test_id crashes manifest parsing ────────────────
# tools/continuity_manifest.py:136-142 and :188 do `if test_id in seen:` on the RAW
# `test_id` value read straight off the manifest with no shape check. `parse_manifest`
# is the Layer 0/1 gate whose entire job is to REFUSE a malformed manifest with a
# ManifestError rather than let it reach the comparison layers — every other malformed
# shape in this file (non-dict entry, non-list `asserts`, unknown `kind`, unknown
# `outcome`) is turned into a ManifestError. A `test_id` that is a list or dict is not:
# it raises a raw, unhandled TypeError out of the one module whose docstring says its
# job is to "refuse it when it is not what it claims to be."

@bughunt
@pytest.mark.parametrize("bad_id", [["not", "a", "string"], {"nested": "id"}])
def test_unhashable_test_id_is_a_manifest_error_not_a_traceback(bad_id):
    from tools.continuity_manifest import ManifestError, parse_manifest

    manifest = {
        "manifest_version": "1.0",
        "provenance": {"extractor": "x", "method": "runner-collection",
                       "collected_at": "2026-09-26T00:00:00Z"},
        "tests": [{"test_id": bad_id, "scene": "scene.x", "asserts": []}],
    }
    try:
        parse_manifest(manifest)
    except ManifestError:
        pass  # correct: refused as an unusable manifest
    except TypeError as exc:
        pytest.fail(
            f"tests[0].test_id={bad_id!r} raised {exc!r} instead of a ManifestError. "
            "parse_manifest's whole job is to refuse a manifest that is not what it "
            "claims to be; every other malformed shape in this file is refused with "
            "ManifestError, this one crashes the process instead."
        )


# ─── BUG-C03 · a stub scene's broken connections are never checked ───────────
# nsm/_pass2.py's run_pass2 does, per scene:
#     if status in ("stub", "draft"):
#         continue
#     _p2_check_scene_refs(...)
# The `continue` skips the REST OF THE LOOP BODY for that node — including the generic
# `_p2_check_connection_refs` call a few lines below, which is gated only on
# `status != "draft"` and therefore DOES run for a stub node of every other type
# (character, location, object, story, rule, condition all still get their
# follows_from/contradicts/foreshadows/etc. checked while stub). A stub SCENE is the
# one node type+status combination whose connections block is never examined for a
# reference to a node that does not exist — silently, since stub is the normal,
# expected status for an early-authored scene (CLAUDE.md: "Stub nodes ... are a
# lagging indicator", not an exemption from graph integrity).

@bughunt
def test_stub_scene_broken_connection_reference_is_reported():
    files = _support()
    files["scene.stub.md"] = _scene(
        "stub", status="stub",
        connections={"follows_from": ["scene.does-not-exist"]},
    )
    result = _validate(files)
    about_connection = [
        i for i in result["failures"] + result["warnings"]
        if i.node_id == "scene.stub" and "follows_from" in i.field
    ]
    assert about_connection, (
        "scene.stub declares connections.follows_from: ['scene.does-not-exist'] and "
        "nothing flagged that broken reference (the only issue reported for scene.stub "
        "is the unrelated 'status: stub' warning every stub node gets). A stub "
        "OBJECT/CHARACTER/LOCATION with the same broken connection is blocked "
        "(_p2_check_connection_refs runs for every status except draft); a stub SCENE "
        "skips that call entirely because run_pass2's per-scene `continue` for "
        "stub/draft exits before reaching it."
    )


# ─── BUG-C04 · a tag_filter can defeat BR-S22's duplicate-id detection ───────
# nsm/_node_io.py's load_nodes computes `duplicate_of` (BR-S22) BEFORE the tag filter,
# by design ("a duplicate is a fact about the universe on disk, not about the slice
# being loaded") — but then does `if tag_filter and tag_filter not in tags: continue`
# and only AFTER that stores the node under `nodes[node.duplicate_of[1]]`. When the
# later of two same-id files lacks the requested tag, that `continue` fires first, so
# the file recording the collision never enters `nodes` at all — the fact computed
# "before the tag filter" is discarded by it a few lines later. The surviving file
# (the first one) carries no `duplicate_of`, so it looks like a perfectly ordinary,
# un-duplicated node: this is exactly BUG-A05's silent-loss shape, reappearing on the
# one code path (`--test`'s per-fixture `tag_filter` in expected.yaml) that the BR-S22
# fix did not exercise.

@bughunt
def test_duplicate_node_id_is_not_silently_dropped_by_a_tag_filter():
    from nsm._node_io import load_nodes

    d = Path(tempfile.mkdtemp())
    (d / "scene.dup-a.md").write_text(
        _node({"id": "scene.dup", "type": "scene", "version": "1.0", "status": "active",
               "owned_by": "t", "tags": ["keep"],
               "world_change": [{"id": "from_a", "description": "d"}]}),
        encoding="utf-8",
    )
    (d / "scene.dup-b.md").write_text(
        _node({"id": "scene.dup", "type": "scene", "version": "1.0", "status": "active",
               "owned_by": "t", "tags": ["other"],
               "world_change": [{"id": "from_b", "description": "d"}]}),
        encoding="utf-8",
    )

    nodes = load_nodes(d, tag_filter="keep")
    kept_both = len(nodes) == 2
    flagged = any(n.duplicate_of for n in nodes.values())
    assert kept_both or flagged, (
        f"two files declare id 'scene.dup'; load_nodes(tag_filter='keep') returned "
        f"{sorted(nodes)} with no duplicate_of marker on any node. The collision was "
        f"computed before the tag filter was applied and then discarded when the OTHER "
        f"file (scene.dup-b.md, tagged 'other') was excluded by it — BR-S22's guarantee "
        f"that two files claiming one id cannot pass in silence does not hold here."
    )


# ─── BUG-C05 · resolve_variables silently ignores scopes Pass 2 validates ────
# nsm/meta.variable-injection.yaml § scope_extension and § validation_integration
# document that a `context_refs` alias, or any top-level JSON header field, is a valid
# variable scope, and nsm/_variables.py's `_check_variable_injection` (the Pass 2
# validator) implements both (`elif scope in crefs:` / `elif scope in h:`). But
# tools/serialize.py's `resolve_variables` — the function that actually performs
# substitution for the serialized export and for continuity_plan.py's test-plan
# assertion/adversarial text — has no such branches; its `scope_map` covers only the
# eight built-in names. A token Pass 2 validated as resolvable is therefore never
# substituted and survives verbatim into the serialized graph and the Continuity plan.
# The same meta file states plainly: "Raw variable tokens in user-facing output are a
# rendering failure, not a formatting convention."

@bughunt
def test_resolve_variables_honours_context_refs_like_pass_2_does():
    from tools.serialize import resolve_variables

    headers = {"rule.response-latency": {"id": "rule.response-latency",
                                         "assertion": "p95 < 200ms"}}
    header = {"id": "story.x", "context_refs": {"latency_rule": "rule.response-latency"}}

    out = resolve_variables("Per {{latency_rule.assertion}}.", header, headers)
    assert out == "Per p95 < 200ms.", (
        f"got {out!r}. Pass 2 (_check_variable_injection) accepts a context_refs alias "
        "as a valid scope and reports no warning for this header+token combination, but "
        "resolve_variables — used by tools/serialize.py's export and by "
        "tools/continuity_plan.py's assertion text — does not implement context_refs at "
        "all, so the token is left as a literal '{{latency_rule.assertion}}' in output "
        "meta.variable-injection.yaml calls a rendering failure."
    )


# ─── BUG-C06 · non-string story.character / eval_result.scene_id crash Pass 2 ─
# BR-S23 (nsm/_pass1.py `_p1_check_reference_shapes`) was added specifically to stop a
# non-string reference field from reaching Pass 2's `ref not in nodes` (unhashable-type
# TypeError) — but it only checks scene fields (primary_character/location/object/
# secondary_characters) and context_refs. `story.character` (_pass2.py:151-152) and
# `eval_result.scene_id` (_pass2.py:247-249) are the same "index a dict with a raw
# header value" idiom, on two required fields (meta.schema.yaml pass1_required) BR-S23
# never reached.

@bughunt
def test_non_string_story_character_is_a_finding_not_a_traceback():
    files = _support()
    files["story.x.md"] = _node({
        "id": "story.x", "type": "story", "version": "1.0", "status": "active",
        "owned_by": "t", "character": ["character.c"], "scenes": [],
    })
    try:
        _validate(files)
    except TypeError as exc:
        pytest.fail(
            f"story.character=['character.c'] raised {exc!r} instead of a finding. "
            "_p1_check_reference_shapes (BR-S23) validates scene reference fields and "
            "context_refs but not story.character, which _p2_check_story_refs indexes "
            "into `nodes` exactly the same unguarded way BR-S23 was written to fix."
        )


@bughunt
def test_non_string_eval_result_scene_id_is_a_finding_not_a_traceback():
    from nsm._node_io import NodeFile
    from nsm._pass2 import _p2_check_eval_result_refs

    node = NodeFile(
        path=Path("eval_result.x.md"), node_id="eval_result.x", node_type="eval_result",
        filename="eval_result.x.md",
        header={"id": "eval_result.x", "type": "eval_result",
                "scene_id": ["scene.does-not-exist"]},
    )
    issues = []
    try:
        _p2_check_eval_result_refs(node.node_id, node.header, {}, issues)
    except TypeError as exc:
        pytest.fail(
            f"eval_result.scene_id=['scene.does-not-exist'] raised {exc!r} instead of "
            "a finding — the same BR-S23 gap as story.character, on the sibling field "
            "_p2_check_eval_result_refs indexes the same way."
        )


# ─── BUG-C07 · a non-dict connections field crashes Pass 2 ───────────────────
# nsm/_header.py's `_get_connections` does `h.get("connections", {}) or {}` with no
# type check, and nothing in Pass 1 validates that `connections` is an object before
# Pass 2's `_p2_check_connection_refs` calls `.get()` on whatever it got back. A scene
# declaring `"connections": ["not", "a", "dict"]` — a plausible authoring slip, not an
# exotic input — crashes with AttributeError instead of a finding. (Pass 1's
# `_p1_check_connection_keys` does not catch it either: it just iterates the list's
# elements as if they were dict keys, emitting nonsense warnings rather than a shape
# violation, and does not stop Pass 2 from being reached.)

@bughunt
def test_non_dict_connections_is_a_finding_not_a_traceback():
    files = _support()
    files["scene.x.md"] = _scene("x", connections=["not", "a", "dict"])
    try:
        _validate(files)
    except AttributeError as exc:
        pytest.fail(
            f"connections=['not', 'a', 'dict'] raised {exc!r} instead of a finding. "
            "_get_connections passes a non-dict connections value straight through, "
            "and _p2_check_connection_refs calls .get() on it with no shape check "
            "anywhere upstream."
        )


# ─── BUG-C08 · secondary_characters as a non-list skips its own shape check ──
# nsm/_pass1.py:486-492 gates its secondary_characters shape check behind
# `if isinstance(secondary, list):` — unlike the scalar ref fields two lines above,
# which check `isinstance(ref, str)` regardless of what they got. A non-list value
# (a bare string, in particular) skips the check entirely and passes Pass 1 clean.
# nsm/_pass2.py:140 then does `for ref in h.get("secondary_characters", []):`, and
# iterating a Python string yields its individual characters — each looked up as if
# it were a node ID. The result is not a crash but a spray of nonsense findings that
# bury the one real problem (secondary_characters must be a list) under noise.

@bughunt
def test_string_secondary_characters_is_one_shape_finding_not_many_bogus_ones():
    files = _support()
    files["scene.x.md"] = _scene("x", secondary_characters="character.c")
    result = _validate(files)

    bogus = [i for i in result["failures"]
             if i.field == "secondary_characters" and len(i.reason) < 80
             and "does not exist" in i.reason]
    assert len(bogus) <= 1, (
        f"secondary_characters='character.c' (a string, not a list) produced "
        f"{len(bogus)} separate 'referenced node does not exist' findings — one per "
        f"character of the string — instead of a single shape-violation finding. "
        f"_p1_check_reference_shapes only checks secondary_characters when it is "
        f"`isinstance(secondary, list)`, so a bare string skips the check Pass 1 "
        f"exists to give it, and Pass 2 iterates the string's letters as node IDs."
    )


# ─── BUG-C09 · Proppian B3b/B3c bypass the canonical scene-list accessor ─────
# nsm/_pass3_propp.py imports `_get_story_scenes` (line 27) but B3b
# (_p3_check_propp_location_transition, line 111) and B3c
# (_p3_check_propp_acquisition_outcome, line 173) both read
# `story_node.header.get("scenes") or []` directly instead of calling it. Every other
# Pass 3 check that needs a story's scene list uses `_get_story_scenes`, which falls
# back to `connections.scenes` when the top-level `scenes` key is empty — a real,
# exercised authoring convention (nsm/test/test.spidr-story-soft-block and
# -hard-block both declare `"scenes": []` with the real list under
# `connections.scenes`). A core-journey story authored that way has its signal-outcome
# scene invisible to B3c, which reports a FALSE POSITIVE ("no scene declares a signal
# outcome") on a story that manifestly has one — the sibling check B4
# (signal-reaction-symmetry, which does use _get_story_scenes) sees the same scene
# correctly in the same run. Symmetrically, B3b would never fire for such a story
# (false negative): a real backward location transition goes unreported.

@bughunt
def test_propp_acquisition_outcome_sees_scenes_under_connections_scenes():
    from nsm._node_io import NodeFile
    from nsm._graph import UniverseGraph
    from nsm._pass3_propp import _p3_check_propp_acquisition_outcome

    scene = NodeFile(
        path=Path("scene.s1.md"), node_id="scene.s1", node_type="scene",
        filename="scene.s1.md",
        header={"id": "scene.s1", "type": "scene",
                "world_change": [{"id": "x", "outcome_type": "signal"}]},
    )
    story = NodeFile(
        path=Path("story.s.md"), node_id="story.s", node_type="story",
        filename="story.s.md",
        header={"id": "story.s", "type": "story", "story_type": "core-journey",
                "scenes": [], "connections": {"scenes": ["scene.s1"]}},
    )
    nodes = {"scene.s1": scene, "story.s": story}
    graph = UniverseGraph.build(nodes)
    issues = []
    _p3_check_propp_acquisition_outcome(graph, {"story.s": story}, "warn", issues)

    assert issues == [], (
        f"story.s declares its scene list under connections.scenes (not the top-level "
        f"scenes[] field) and its one scene DOES declare a signal outcome, yet B3c "
        f"reported: {[i.reason for i in issues]}. _p3_check_propp_acquisition_outcome "
        f"reads `story_node.header.get('scenes')` directly instead of calling "
        f"_get_story_scenes (imported but unused in this module), so it never sees a "
        f"scene list declared the connections.scenes way."
    )


# ─── BUG-C10 · INVEST T's contrasts_with fallback ignores participation ─────
# nsm/_pass3_invest.py:62-64 checks a contrasts_with target only for truthiness
# (`if cnode and ...`), never `participates(cnode)` — unlike the direct-role branch
# three lines above it (`if participates(sn):`), and unlike every other Pass 3 check
# this codebase's own _participation.py docstring holds to the same standard: "a
# non-participating node ... does not satisfy [a check] for anything still live." A
# deprecated/stub/draft scene referenced via contrasts_with with
# coverage_role: adversarial silently satisfies invest.t-no-adversarial for a live
# story whose only real coverage is happy-path.

@bughunt
@pytest.mark.parametrize("status", ["deprecated", "stub", "draft"])
def test_invest_adversarial_via_contrasts_with_requires_participation(status):
    from nsm._node_io import NodeFile
    from nsm._graph import UniverseGraph
    from nsm._pass3_invest import _p3_check_invest

    happy = NodeFile(
        path=Path("scene.happy.md"), node_id="scene.happy", node_type="scene",
        filename="scene.happy.md",
        header={"id": "scene.happy", "type": "scene", "coverage_role": "happy-path",
                "connections": {"contrasts_with": ["scene.dead"]}},
    )
    dead = NodeFile(
        path=Path("scene.dead.md"), node_id="scene.dead", node_type="scene",
        filename="scene.dead.md",
        header={"id": "scene.dead", "type": "scene", "status": status,
                "coverage_role": "adversarial"},
    )
    story = NodeFile(
        path=Path("story.s.md"), node_id="story.s", node_type="story",
        filename="story.s.md",
        header={"id": "story.s", "type": "story", "story_type": "core-journey",
                "scenes": ["scene.happy"]},
    )
    nodes = {"scene.happy": happy, "scene.dead": dead, "story.s": story}
    graph = UniverseGraph.build(nodes)
    issues = []
    _p3_check_invest(graph, {"story.s": story}, override_adversarial="warn",
                     issues=issues)

    assert any(i.rule_id == "invest.t-no-adversarial" for i in issues), (
        f"story.s's only adversarial coverage comes from scene.dead (status: "
        f"{status}) via contrasts_with, and invest.t-no-adversarial did not fire. "
        f"The contrasts_with fallback checks `if cnode and ...` with no "
        f"participates(cnode) guard, so a non-participating scene satisfies "
        f"testability for a story with no real adversarial coverage."
    )


# ─── BUG-C11 · DEEP-E doesn't filter non-participating stories ──────────────
# nsm/_pass3_arc.py:66 (_p3_check_deep_e_unestimateable_arc) does
# `present = [graph[sid] for sid in story_ids if sid in graph]` with no participation
# filter — unlike D1 (_p3_check_deep_d_stub_at_top), which deliberately checks status
# via is_stub() for its own narrower purpose. A deprecated story's stale
# world_effects therefore counts toward "does some story in this arc declare
# world_effects?", masking the case where every LIVE story in the arc has none.

@bughunt
def test_deep_e_ignores_a_retired_storys_stale_world_effects():
    from nsm._node_io import NodeFile
    from nsm._graph import UniverseGraph
    from nsm._pass3_arc import _p3_check_deep_e_unestimateable_arc

    retired = NodeFile(
        path=Path("story.retired.md"), node_id="story.retired", node_type="story",
        filename="story.retired.md",
        header={"id": "story.retired", "type": "story", "status": "deprecated",
                "world_effects": ["a stale effect from before this story retired"]},
    )
    live = NodeFile(
        path=Path("story.live.md"), node_id="story.live", node_type="story",
        filename="story.live.md",
        header={"id": "story.live", "type": "story", "status": "active"},
    )
    arc = NodeFile(
        path=Path("arc.a.md"), node_id="arc.a", node_type="arc",
        filename="arc.a.md",
        header={"id": "arc.a", "type": "arc", "stories": ["story.retired", "story.live"]},
    )
    nodes = {"story.retired": retired, "story.live": live, "arc.a": arc}
    graph = UniverseGraph.build(nodes)
    issues = []
    _p3_check_deep_e_unestimateable_arc({"arc.a": arc}, graph, issues)

    assert issues, (
        "arc.a's only live story (story.live) declares no world_effects, and DEEP-E "
        "did not warn — the deprecated story.retired's stale world_effects satisfied "
        "the `all(not ... for n in present)` check because _p3_check_deep_e_"
        "unestimateable_arc includes every story `sid in graph` with no "
        "participates() filter, unlike D1's deliberate is_stub() check."
    )
