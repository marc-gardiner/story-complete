"""Bug-hunt repro tests — 2026-09-26 sweep (extended).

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

BUG-C01 through BUG-C11 were the original 2026-09-26 sweep (13 findings). The sweep was
then extended in place (same day, same file) to BUG-C12 through BUG-C28 (17 more
findings, 30 total) rather than forking a second same-date file.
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


# ─── BUG-C12 · a typed precondition sourcing an empty world_change is unchecked ─
# nsm/_pass3_graph.py's _p3_check_typed_precondition_outcomes does
# `wc = source_h.get("world_change") or []`; `if wc: <check world_change ids> else:
# <check outcomes{} instead>`. A SCENE source with `world_change: []` (or no
# world_change at all) falls into the `else` branch, which checks `outcomes{}` — a
# field only OBJECT nodes carry. A scene has no `outcomes{}`, so `obj_outcomes` is
# always empty there too, and `if obj_outcomes and ...` is false — no finding is ever
# raised. A typed precondition referencing a made-up outcome from a source scene with
# an empty world_change therefore validates clean, even though BR-I9 (a sibling WARN
# check) already flags that such a source "cannot produce any named outcome."

@bughunt
def test_precondition_outcome_from_an_empty_world_change_is_a_block():
    files = _support()
    files["scene.source.md"] = _scene("source", world_change=[])
    files["scene.consumer.md"] = _scene(
        "consumer",
        preconditions=[{"source": "scene.source", "outcome": "nonexistent-outcome"}],
    )
    result = _validate(files)
    about = [i for i in result["failures"]
             if i.node_id == "scene.consumer" and "nonexistent-outcome" in i.reason]
    assert about, (
        "scene.consumer's typed precondition references outcome "
        "'nonexistent-outcome' from scene.source, whose world_change is [] — the "
        "outcome plainly does not exist, yet Pass 3 raised no block. The check's "
        "`if wc: ... else: check outcomes{}` falls into the object-shaped branch for "
        "an empty-world_change SCENE, and scenes have no outcomes{} field, so the "
        "check is a no-op. (Compare: the identical precondition against a source "
        "with a NON-empty, wrong world_change list correctly blocks.)"
    )


# ─── BUG-C13 · circular-follows_from detection crashes on a long chain ──────────
# nsm/_pass3_graph.py's _p3_check_circular_follows_from defines its OWN nested,
# recursive `find_cycle` function (line 61) using real Python call-stack recursion —
# it does NOT call nsm._graph.UniverseGraph.find_cycle, the iterative cycle detector
# that was rewritten with an explicit stack specifically because "a plain recursive
# DFS... raises RecursionError out of the validator — rather than reporting a
# finding — on a consuming repo whose follows_from chain runs past ~1000 hops
# (BUG-27). The engine is sold to repos larger than this one, and the failure mode is
# the worst available: a crash where the answer was 'no cycle'." That exact fix
# never reached the one caller that most needs it: scene-level circular follows_from
# detection still recurses natively and crashes with RecursionError on a chain
# longer than Python's default recursion limit (1000).

@bughunt
def test_circular_follows_from_does_not_crash_on_a_long_chain():
    from nsm._node_io import NodeFile
    from nsm._pass3_graph import _p3_check_circular_follows_from

    n = 3000
    scenes = {}
    for i in range(n):
        sid = f"scene.s{i:05d}"
        follows = [f"scene.s{i + 1:05d}"] if i < n - 1 else []
        scenes[sid] = NodeFile(
            path=Path(f"{sid}.md"), node_id=sid, node_type="scene",
            filename=f"{sid}.md",
            header={"id": sid, "type": "scene",
                    "connections": {"follows_from": follows}},
        )
    issues = []
    try:
        _p3_check_circular_follows_from(scenes, issues)
    except RecursionError:
        pytest.fail(
            f"a non-circular follows_from chain of {n} scenes crashed Pass 3 with "
            "RecursionError instead of reporting 'no cycle' (or nothing at all). "
            "_p3_check_circular_follows_from's nested find_cycle() recurses natively "
            "per scene instead of calling nsm._graph.UniverseGraph.find_cycle, the "
            "iterative rewrite BUG-27 already fixed for exactly this reason."
        )


# ─── BUG-C14 · SPIDR's P/I dimensions ignore node participation ─────────────────
# nsm/_pass3_spidr.py's P-dimension check (`rule_node = graph.get(rule_ref); if
# rule_node and "escalation_threshold" in rule_node.header:`) and I-dimension check
# (`obj_node = graph.get(obj_ref); if obj_node: ...`) both resolve straight off the
# raw graph with no participates() guard — unlike sibling Pass 3 checks that resolve
# a referenced rule/object (e.g. nsm/_pass3_graph.py:133-134's typed-precondition
# check: "a stub/draft/retired source cannot satisfy a typed precondition"). A
# deprecated rule or object still counts toward the SPIDR dimension tally, which can
# push a story from `inform` (1 dimension) toward the `block` severity at 3+
# dimensions on the strength of retired content alone.

@bughunt
def test_spidr_p_dimension_requires_a_participating_rule():
    from nsm._node_io import NodeFile
    from nsm._graph import UniverseGraph
    from nsm._pass3_spidr import _p3_check_spidr

    story = NodeFile(
        path=Path("story.s1.md"), node_id="story.s1", node_type="story",
        filename="story.s1.md",
        header={"id": "story.s1", "type": "story", "story_type": "feature",
                "scenes": ["scene.a"]},
    )
    scene = NodeFile(
        path=Path("scene.a.md"), node_id="scene.a", node_type="scene",
        filename="scene.a.md",
        header={"id": "scene.a", "type": "scene",
                "connections": {"rules_in_effect": ["rule.retired"]}},
    )
    rule = NodeFile(
        path=Path("rule.retired.md"), node_id="rule.retired", node_type="rule",
        filename="rule.retired.md",
        header={"id": "rule.retired", "type": "rule", "status": "deprecated",
                "escalation_threshold": 5},
    )
    nodes = {"story.s1": story, "scene.a": scene, "rule.retired": rule}
    graph = UniverseGraph.build(nodes)
    issues = []
    _p3_check_spidr(graph, {"story.s1": story}, issues)

    assert not any(i.rule_id == "spidr.p-quantitative-rule" for i in issues), (
        f"a deprecated rule (rule.retired) triggered the SPIDR P dimension: "
        f"{[i.reason for i in issues]}. The P-dimension check resolves the "
        f"referenced rule with no participates() guard, unlike sibling Pass 3 "
        f"checks that treat a retired reference as unable to satisfy anything live."
    )


# ─── BUG-C15 · branching-outcomes-required misses forks declared by siblings ────
# nsm/_pass3_narrative.py's B6 check reads `conns.get("leads_to", [])` — the scene's
# OWN raw header field — to decide whether it is a decision fork. But
# nsm/_graph.py's build_edges computes the canonical `leads_to` adjacency from TWO
# sources: a scene's own connections.leads_to, AND the inverse of every other
# scene's connections.follows_from. A scene that is a fork purely because two other
# scenes declare `follows_from: [this_scene]` has an empty raw leads_to field, so B6
# never sees the fork — `graph.targets(scene_id, "leads_to")` would, and does, see it.

@bughunt
def test_branching_outcomes_required_sees_forks_declared_via_follows_from():
    from nsm._node_io import NodeFile
    from nsm._graph import UniverseGraph
    from nsm._pass3_narrative import _p3_check_branching_outcomes_required

    a = NodeFile(
        path=Path("scene.a.md"), node_id="scene.a", node_type="scene",
        filename="scene.a.md",
        header={"id": "scene.a", "type": "scene",
                "world_change": [{"id": "wc1", "outcome_type": "x"}]},
    )
    b = NodeFile(
        path=Path("scene.b.md"), node_id="scene.b", node_type="scene",
        filename="scene.b.md",
        header={"id": "scene.b", "type": "scene",
                "connections": {"follows_from": ["scene.a"]}},
    )
    c = NodeFile(
        path=Path("scene.c.md"), node_id="scene.c", node_type="scene",
        filename="scene.c.md",
        header={"id": "scene.c", "type": "scene",
                "connections": {"follows_from": ["scene.a"]}},
    )
    nodes = {"scene.a": a, "scene.b": b, "scene.c": c}
    graph = UniverseGraph.build(nodes)
    assert graph.targets("scene.a", "leads_to") == ["scene.b", "scene.c"]

    issues = []
    _p3_check_branching_outcomes_required(graph, {"scene.a": a}, "warn", issues)
    assert issues, (
        "scene.a is a real decision fork (two other scenes declare follows_from: "
        "[scene.a], so graph.targets('scene.a', 'leads_to') == ['scene.b', "
        "'scene.c']) with only 1 world_change outcome, and B6 raised nothing. It "
        "reads the scene's own raw connections.leads_to field instead of the "
        "graph's computed adjacency, so a fork declared entirely by its "
        "successors' follows_from is invisible to it."
    )


# ─── BUG-C16 · Genette focalization (B5) ignores participation ─────────────────
# nsm/_pass3_narrative.py's B5 check resolves a precondition's object source
# (`source_obj = graph.get(source_id)`) with no participates() guard, unlike the
# structurally identical typed-precondition-outcome check in nsm/_pass3_graph.py
# (3.3), which explicitly excludes a non-participating source: "a stub/draft/
# retired source cannot satisfy a typed precondition." A precondition sourcing a
# DEPRECATED object gets flagged by B5 purely because the retired object's stale
# `exposes` list doesn't happen to list the referenced outcome — noise on a node
# nothing else in Pass 3 still holds accountable.

@bughunt
def test_genette_focalization_requires_a_participating_source():
    from nsm._node_io import NodeFile
    from nsm._graph import UniverseGraph
    from nsm._pass3_narrative import _p3_check_genette_focalization

    scene = NodeFile(
        path=Path("scene.a.md"), node_id="scene.a", node_type="scene",
        filename="scene.a.md",
        header={"id": "scene.a", "type": "scene",
                "preconditions": [{"source": "object.retired", "outcome": "unlocked"}]},
    )
    obj = NodeFile(
        path=Path("object.retired.md"), node_id="object.retired", node_type="object",
        filename="object.retired.md",
        header={"id": "object.retired", "type": "object", "status": "deprecated",
                "exposes": ["locked"]},
    )
    nodes = {"scene.a": scene, "object.retired": obj}
    graph = UniverseGraph.build(nodes)
    issues = []
    _p3_check_genette_focalization(graph, {"scene.a": scene}, issues)

    assert issues == [], (
        f"a precondition sourcing a DEPRECATED object triggered "
        f"genette.focalization-violation: {[i.reason for i in issues]}. B5 has no "
        f"participates() guard on the resolved source, unlike the sibling typed-"
        f"precondition-outcome check (3.3) in _pass3_graph.py, which explicitly "
        f"excludes retired sources."
    )


# ─── BUG-C17 · visualize.py crashes on any node type outside a hardcoded list ──
# tools/visualize.py's assign_positions() only assigns x/y to nodes of type "scene"
# or one of ("universe", "arc", "story", "character", "condition", "object",
# "location", "rule") — nine of the schema's ten node types. "eval_result" — a real,
# currently-shipping node type that tools/eval_writer.py writes as part of the
# Continuity write-back this repo ships — is missing. Any universe containing even
# one eval_result node crashes visualize.py's main() with KeyError('x') the moment
# it tries `max(n["x"] for n in nodes)`.

@bughunt
def test_visualize_positions_every_shipped_node_type():
    from tools.visualize import assign_positions

    nodes = [
        {"id": "scene.a", "type": "scene"},
        {"id": "eval_result.a-2026-01-01-001", "type": "eval_result"},
    ]
    out = assign_positions(nodes, [])
    missing = [n["id"] for n in out if "x" not in n or "y" not in n]
    assert not missing, (
        f"assign_positions left {missing} with no x/y — main() then crashes with "
        f"KeyError('x') computing canvas bounds over every node. eval_result is "
        f"absent from the hardcoded type tuple this function iterates."
    )


# ─── BUG-C18 · nsm_context.py's character-state export shreds a string field ────
# tools/nsm_context.py's _character_state_map does `for sc in
# h.get("secondary_characters", []): if isinstance(sc, str): chars.append(sc)` — the
# isinstance check guards each ELEMENT, not the field's own type. A scene header
# with `"secondary_characters": "character.carol"` (a single string instead of a
# one-item list — a plausible authoring slip) has Python iterate the string
# character-by-character; every character is itself a str, so each one is appended
# as a fabricated "character" id. This is Section 1 of the authoring-context
# export — the ground truth an authoring LLM is handed about character
# continuity.

@bughunt
def test_character_state_map_does_not_shred_a_string_field():
    from nsm._node_io import NodeFile
    import tools.nsm_context as ctx

    scene = NodeFile(
        path=Path("scene.x.md"), node_id="scene.x", node_type="scene",
        filename="scene.x.md",
        header={"id": "scene.x", "type": "scene",
                "primary_character": "character.alice",
                "secondary_characters": "character.carol"},
    )
    nodes = {"scene.x": scene}
    result = ctx._character_state_map(nodes)

    bogus = [k for k in result if k != "character.alice" and len(k) <= 2]
    assert not bogus, (
        f"secondary_characters='character.carol' (a string, not a list) produced "
        f"fabricated single-character entries in the character-state export: "
        f"{sorted(result.keys())}. The isinstance(sc, str) check guards each "
        f"character OF the string once it is iterated, not the field's own shape."
    )


# ─── BUG-C19 · Section 1 of the context export skips the escaping Section 2 has ─
# tools/nsm_context.py's _render_markdown interpolates character_state /
# character_state_after strings into a markdown table via _fmt_state, which does no
# pipe-escaping or newline-collapsing. Section 2 (world state) was fixed for this
# exact corruption (BUG-15: "a description containing `|` splits the row into extra
# cells... a newline ends the row mid-table") by routing every interpolated value
# through _oneline() first. That fix was applied only to Section 2 — Section 1's
# _fmt_state calls were never touched.

@bughunt
def test_character_state_table_survives_an_awkward_state_string():
    from nsm._node_io import NodeFile
    import tools.nsm_context as ctx
    import re

    scene = NodeFile(
        path=Path("scene.a.md"), node_id="scene.a", node_type="scene",
        filename="scene.a.md",
        header={"id": "scene.a", "type": "scene",
                "primary_character": "character.alice",
                "character_state": "calm",
                "character_state_after": "shattered | secretly relieved\nand hiding it"},
    )
    story = NodeFile(
        path=Path("story.s1.md"), node_id="story.s1", node_type="story",
        filename="story.s1.md",
        header={"id": "story.s1", "type": "story", "scenes": ["scene.a"]},
    )
    nodes = {"scene.a": scene, "story.s1": story}
    char_map = ctx._character_state_map(nodes)
    md = ctx._render_markdown(
        "u", nodes, char_map, ctx._world_state_map(nodes), ctx._graph_gaps(nodes),
    )

    # The embedded newline must not survive into the rendered table: if it does,
    # "shattered" and "and hiding it" land on two different output lines, and the
    # row that started with "| scene.a" never reaches its closing "|".
    lines_with_shattered = [ln for ln in md.splitlines() if "shattered" in ln]
    assert lines_with_shattered and "hiding it" in lines_with_shattered[0], (
        f"the character-state row's exit_state value contains a literal newline "
        f"that was not collapsed: {md.splitlines()[md.splitlines().index(lines_with_shattered[0]):][:2]!r}\n"
        f"character_state_after is interpolated straight into the row via "
        f"_fmt_state, which does not escape pipes or collapse newlines the way "
        f"Section 2's world-state table (fixed for BUG-15) does via _oneline()."
    )


# ─── BUG-C20 · mermaid_graph.py crashes on a non-dict connections field ─────────
# tools/mermaid_graph.py's build_mermaid does `connections: dict = data.get(
# "connections", {})` with no type check, then `for conn_type, targets in
# connections.items():` a few lines later. A node whose connections field is a list
# (a plausible pre-Pass-1 authoring slip — this is a diagram tool meant to run on a
# repo before or independent of validation) crashes the whole diagram generation
# with AttributeError instead of skipping the malformed node.

@bughunt
def test_mermaid_graph_tolerates_a_non_dict_connections_field():
    from tools.mermaid_graph import build_mermaid

    nodes = {
        "scene.foo": {"id": "scene.foo", "type": "scene",
                      "connections": ["not", "a", "dict"]},
    }
    try:
        build_mermaid(nodes)
    except AttributeError as exc:
        pytest.fail(
            f"connections=['not', 'a', 'dict'] raised {exc!r} instead of being "
            "skipped or reported — build_mermaid calls .items() on the raw "
            "connections value with no isinstance(dict) check."
        )


# ─── BUG-C21 · mermaid_graph.py drops a scalar scenes[]/rules[] silently ────────
# tools/mermaid_graph.py's structural-edge loop for `connections` normalises a
# scalar to a one-item list before iterating (`if not isinstance(targets, list):
# targets = [targets]`), but the two structural-field loops right below it
# (`data.get("scenes", [])` for objects, `data.get("rules", [])` for objects) do
# not. A scalar string value for either field (`"scenes": "scene.bar"` instead of
# `["scene.bar"]`) is iterated character-by-character by Python, none of which match
# a real node id, so the edge is silently dropped — no crash, no warning, just a
# missing edge, inconsistent with how the connections loop treats the same shape.

@bughunt
def test_mermaid_structural_edges_accept_a_scalar_like_connections_does():
    from tools.mermaid_graph import build_mermaid

    nodes = {
        "object.o": {"id": "object.o", "type": "object", "scenes": "scene.bar"},
        "scene.bar": {"id": "scene.bar", "type": "scene"},
    }
    out = build_mermaid(nodes)
    assert "exercises" in out, (
        "object.o declares scenes: 'scene.bar' (a scalar, not a list) and no "
        "'exercises' edge was drawn. The connections loop normalises a scalar to "
        "a one-item list before iterating; the scenes[]/rules[] structural-edge "
        "loops do not, so Python iterates the string's characters instead and the "
        "edge is silently dropped."
    )


# ─── BUG-C22 · a non-dict outcomes{} field crashes serialize.py and nsm_context.py ─
# Both tools/serialize.py's _resolve_preconditions (object-outcome branch) and
# tools/nsm_context.py's _world_state_map do `(source_node.header.get("outcomes") or
# {}).items()` / `(node.header.get("outcomes", {}) or {}).items()`. `X or {}` only
# substitutes when X is FALSY — it does nothing to correct a wrong type. An object
# node with `"outcomes": ["opened", "jammed"]` (a list, the plausible authoring
# mistake for what should be a dict) crashes both call sites with AttributeError,
# not just degrades — exactly the "a header field may hold any type at all" case
# nsm_context.py's own BUG-25 fix comment names as the reason these tools must not
# assume Pass 1 has already cleaned the input.

@bughunt
def test_resolve_preconditions_is_a_finding_not_a_traceback_on_list_outcomes():
    from nsm._node_io import NodeFile
    from tools.serialize import _resolve_preconditions

    obj = NodeFile(
        path=Path("object.lockbox.md"), node_id="object.lockbox", node_type="object",
        filename="object.lockbox.md",
        header={"id": "object.lockbox", "type": "object", "status": "active",
                "outcomes": ["opened", "jammed"]},
    )
    scene_header = {"id": "scene.x",
                    "preconditions": [{"source": "object.lockbox", "outcome": "opened"}]}
    try:
        _resolve_preconditions(scene_header, {"object.lockbox": obj})
    except AttributeError as exc:
        pytest.fail(
            f"object.lockbox declares outcomes as a list, not a dict, and "
            f"_resolve_preconditions raised {exc!r} instead of treating the "
            f"precondition as unresolved."
        )


@bughunt
def test_world_state_map_is_a_finding_not_a_traceback_on_list_outcomes():
    from nsm._node_io import NodeFile
    import tools.nsm_context as ctx

    obj = NodeFile(
        path=Path("object.lockbox.md"), node_id="object.lockbox", node_type="object",
        filename="object.lockbox.md",
        header={"id": "object.lockbox", "type": "object", "status": "active",
                "outcomes": ["opened", "jammed"]},
    )
    try:
        ctx._world_state_map({"object.lockbox": obj})
    except AttributeError as exc:
        pytest.fail(
            f"object.lockbox declares outcomes as a list, not a dict, and "
            f"_world_state_map raised {exc!r} instead of skipping the malformed "
            f"node."
        )


# ─── BUG-C23 · resolve_variables and Pass 2 disagree about {{character.*}} ──────
# tools/serialize.py's resolve_variables resolves the "character" scope as
# `self_header.get("character") or self_header.get("primary_character")` (character
# first); nsm/_variables.py's Pass 2 validator (_check_variable_injection) resolves
# it as `h.get("primary_character") or h.get("character")` (primary_character
# first). resolve_variables's own docstring says the two must "share one
# implementation... because a variable that resolves in the export but not in the
# test plan is the kind of divergence this repo treats as a defect" — here both
# resolve, but to DIFFERENT nodes, so a {{character.name}} token Pass 2 validated
# against one character silently renders a different character's name.

@bughunt
def test_resolve_variables_character_scope_matches_pass_2_priority():
    from tools.serialize import resolve_variables

    headers = {
        "character.alice": {"id": "character.alice", "name": "Alice"},
        "character.bob": {"id": "character.bob", "name": "Bob"},
    }
    header = {"id": "story.x", "character": "character.alice",
              "primary_character": "character.bob"}

    out = resolve_variables("Hello {{character.name}}", header, headers)
    pass_2_ref = header.get("primary_character") or header.get("character")
    expected = headers[pass_2_ref]["name"]
    assert out == f"Hello {expected}", (
        f"got {out!r}, expected {'Hello ' + expected!r}. resolve_variables picks "
        f"'character' before 'primary_character'; Pass 2's _check_variable_"
        f"injection picks 'primary_character' first — the two disagree about which "
        f"node a header carrying both fields resolves {{character.*}} against."
    )


# ─── BUG-C24 · mermaid's adversarial styling misses the modern coverage_role field ─
# tools/mermaid_graph.py's class-assignment pass checks only the LEGACY
# `scene_type: adversarial` compound convention to decide whether a scene gets the
# adversarial CSS class — it never checks `coverage_role`, the field schema v1.10
# introduced as the primary way to declare this (nsm/_header.py's
# _get_coverage_roles honours both, precisely so callers don't have to pick one).
# Every adversarial scene in this repo's own reference universes (career-compass)
# uses coverage_role exclusively — zero use the legacy scene_type convention — so
# this check currently never fires for a single real adversarial scene in that
# universe's generated diagram.

@bughunt
def test_mermaid_adversarial_class_honours_coverage_role():
    from tools.mermaid_graph import build_mermaid

    nodes = {
        "scene.wrong-input": {"id": "scene.wrong-input",
                              "type": "scene", "coverage_role": "adversarial"},
    }
    out = build_mermaid(nodes)
    row = next(line for line in out.splitlines()
              if line.strip().startswith("class scene_wrong_input"))
    css_class = row.strip().split()[-1]
    assert css_class == "adversarial", (
        f"got css class {css_class!r} (full line: {row!r}). A scene declaring "
        f"coverage_role: adversarial (the modern, schema v1.10 field, and the "
        f"ONLY field real corpus scenes use for this) is not styled as "
        f"adversarial — the check reads only the legacy scene_type compound "
        f"convention, which the corpus does not use at all."
    )


# ─── BUG-C25 · mermaid renders "governs" and "appears in" edges backwards ───────
# tools/mermaid_graph.py's REVERSED_CONNECTIONS set omits "rules"/"rules_in_effect"
# (so `scene ==>|governs| rule` / `object ==>|governs| rule` are drawn — backwards;
# the RULE governs the scene/object, confirmed by real corpus data e.g.
# universes/career-compass/objects/object.job-matching.md's connections.rules, and
# by this file's own dead structural-edge code for the same relationship, which
# draws `rule ==>|governs| object` — correctly — but reads the top-level `rules`
# field real data never uses, so it never fires) and INCLUDES "appears_in" (so
# `story --> character` is drawn for a character declaring `connections.appears_in:
# [story]` — backwards; nsm/_meta.py's own comment confirms "appears_in # character
# -> story/scene" is the correct reading).

@bughunt
def test_mermaid_rules_edge_points_from_the_rule():
    from tools.mermaid_graph import build_mermaid

    nodes = {
        "scene.x": {"id": "scene.x", "type": "scene",
                   "connections": {"rules_in_effect": ["rule.privacy"]}},
        "rule.privacy": {"id": "rule.privacy", "type": "rule"},
    }
    out = build_mermaid(nodes)
    edge = next(line for line in out.splitlines() if "governs" in line and "==>" in line)
    assert edge.strip().startswith("rule_privacy"), (
        f"got {edge!r}. A rule governs the scene it applies to, not the reverse — "
        f"'rules_in_effect' is absent from REVERSED_CONNECTIONS, so the edge is "
        f"drawn scene ==> rule instead of rule ==> scene."
    )


@bughunt
def test_mermaid_appears_in_edge_points_from_the_character():
    from tools.mermaid_graph import build_mermaid

    nodes = {
        "character.alice": {"id": "character.alice", "type": "character",
                            "connections": {"appears_in": ["story.s1"]}},
        "story.s1": {"id": "story.s1", "type": "story"},
    }
    out = build_mermaid(nodes)
    edge = next(line for line in out.splitlines() if "appears in" in line)
    assert edge.strip().startswith("character_alice"), (
        f"got {edge!r}. A character appears in a story, not the reverse — "
        f"nsm/_meta.py's own comment on CONNECTION_NON_GRAPH_KEYS documents "
        f"'appears_in' as 'character -> story/scene', but it is listed in "
        f"REVERSED_CONNECTIONS, so the edge is drawn story --> character instead."
    )


# ─── BUG-C26 · nsm-ratify silently signs the wrong node when an id repeats ──────
# nsm/_ratify.py's _find_node walks the WHOLE root with rglob("*.md") and returns
# the first path in sort order matching a node id, with no universe scoping and no
# ambiguity check — despite the function's own docstring: "signing the wrong node is
# worse than signing none, so there is no fuzzy lookup." nsm/_rename.py, the sibling
# write path, explicitly treats a node id as unique only WITHIN one universe
# (_universe_of() + a --universe flag) for exactly this reason. Node ids are only
# guaranteed unique per-universe, so a root with two universes that happen to reuse
# an id has nsm-ratify silently sign whichever file sorts first, with no warning
# that a second same-id node exists elsewhere.

@bughunt
def test_ratify_refuses_an_ambiguous_node_id_across_universes():
    from nsm._ratify import _find_node

    root = Path(tempfile.mkdtemp())
    (root / "universe-a" / "characters").mkdir(parents=True)
    (root / "universe-b" / "characters").mkdir(parents=True)
    (root / "universe-a" / "characters" / "character.dup.md").write_text(
        _node({"id": "character.dup", "type": "character", "version": "1.0",
               "status": "active", "owned_by": "team-a", "name": "Alice"}),
        encoding="utf-8",
    )
    (root / "universe-b" / "characters" / "character.dup.md").write_text(
        _node({"id": "character.dup", "type": "character", "version": "1.0",
               "status": "active", "owned_by": "team-b", "name": "Bob"}),
        encoding="utf-8",
    )

    found = _find_node(root, "character.dup")
    assert found is None, (
        f"_find_node silently returned {found} for an id that TWO different "
        f"universes declare (universe-a/Alice and universe-b/Bob), with no error "
        f"and no indication a second candidate exists. nsm-ratify would sign "
        f"whichever file sorts first — exactly the 'signing the wrong node' "
        f"failure the function's own docstring says must never happen. Correct "
        f"behaviour: refuse the ambiguous id (return None / raise), the same way "
        f"nsm-rename requires --universe to disambiguate."
    )


# ─── BUG-C27 · --telemetry-gaps is silently a no-op without --universe/--path ──
# nsm/_cli.py's all-universes branch checks `if genre_report or perspective:
# print("Error: ... require --universe or --path"); return 1` — but NOT
# `show_gaps` (the `--telemetry-gaps` flag), despite its own help text reading
# "Requires --universe or --path", the same restriction as its two siblings. In the
# all-universes branch, `show_gaps` is read into a local variable and then never
# used again: no _print_telemetry_gaps call, no telemetry_gaps_by_universe in the
# JSON output. `nsm-validate --telemetry-gaps` (a very plausible top-level
# invocation) silently runs a completely normal full validation and exits 0, with
# no sign the flag was dropped — the "accepted but not enforced" input shape this
# codebase treats as a rule violation (BR-G21) everywhere else it appears.

@bughunt
def test_telemetry_gaps_without_scope_is_refused_like_its_siblings():
    import subprocess
    import sys

    root = Path(__file__).resolve().parent.parent
    refused = subprocess.run(
        [sys.executable, str(root / "nsm" / "validate.py"), "--genre-report"],
        cwd=str(root), capture_output=True, text=True,
    )
    assert refused.returncode == 1, "sanity check: --genre-report must refuse unscoped"

    proc = subprocess.run(
        [sys.executable, str(root / "nsm" / "validate.py"), "--telemetry-gaps"],
        cwd=str(root), capture_output=True, text=True,
    )
    assert proc.returncode == 1 and "require --universe or --path" in proc.stderr, (
        f"--telemetry-gaps with no --universe/--path exited {proc.returncode} and "
        f"ran a full silent validation instead of being refused like its siblings "
        f"--genre-report/--perspective (which correctly print 'Error: ... require "
        f"--universe or --path' and exit 1). --telemetry-gaps's own help text "
        f"claims the same requirement; nothing enforces it."
    )


# ─── BUG-C28 · check_rule_coverage.py's --verbose flag is dead code ─────────────
# nsm/check_rule_coverage.py's main() calls
# `check_coverage(catalog, test_dir, verbose=args.verbose or True)`. `X or True` is
# `True` regardless of `X`, so the CLI's own `--verbose`/`-v` argparse flag has no
# effect whatsoever — verbose output (the PASS summary line) is always printed,
# with or without the flag.

@bughunt
def test_verbose_flag_actually_changes_coverage_output(capsys, monkeypatch):
    from nsm import check_rule_coverage as crc

    monkeypatch.chdir(Path(__file__).resolve().parent.parent)

    crc.main([])
    quiet_out = capsys.readouterr().out

    crc.main(["--verbose"])
    verbose_out = capsys.readouterr().out

    assert quiet_out != verbose_out, (
        "`check_rule_coverage.py` and `check_rule_coverage.py --verbose` produced "
        "identical stdout. main() calls check_coverage with "
        "`verbose=args.verbose or True`, which evaluates to True regardless of "
        "args.verbose — the --verbose/-v CLI flag has no effect."
    )
