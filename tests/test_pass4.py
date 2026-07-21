"""Unit tests for nsm/_pass4.py — universe fixture assertions.

Pass 4 had no Python tests. It was exercised only indirectly, through the fixture
corpus in `nsm/test/`, which asserts *outcomes* of whole validation runs rather than
the behaviour of the assertion evaluator itself. Found by tagging the suite against
`scene.universe-fixture-passes`, which claimed coverage nothing provided.

The spec is `scene.universe-fixture-passes`; its `## Expected Outcomes` are the
assertions below.
"""
from pathlib import Path

import pytest

from nsm._node_io import NodeFile
from nsm._pass4 import run_pass_4


def _node(node_id, node_type="scene", extra=None):
    h = {"id": node_id, "type": node_type, "version": "1.0", "status": "active"}
    if extra:
        h.update(extra)
    return NodeFile(path=Path(f"{node_id}.md"), node_id=node_id, node_type=node_type,
                    header=h, filename=f"{node_id}.md", prose="")


def _universe(assertions):
    return _node("universe.t", "universe", {
        "genre": "product-spec", "universe_role": "test-fixture",
        "owned_by": "t", "assertions": assertions,
    })


# ─── o1 — every declared invariant holds against the current node files ───────

@pytest.mark.scene("scene.universe-fixture-passes",
                   asserts=["scene.universe-fixture-passes/o1"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary", "rule.invest-gate"])
def test_satisfied_assertions_produce_no_findings():
    """Pass 4 reports PASS when every declared invariant holds."""
    scene = _node("scene.a", extra={"connections": {"rules_in_effect": ["rule.r"]}})
    nodes = {
        "scene.a": scene,
        "universe.t": _universe([{
            "id": "A1", "type": "all_reference", "subjects": ["scene.a"],
            "field": "connections.rules_in_effect", "target": "rule.r",
        }]),
    }
    assert run_pass_4(nodes) == []


def test_no_universe_node_passes_silently():
    """A universe with no governance node declares no invariants, so none can fail."""
    assert run_pass_4({"scene.a": _node("scene.a")}) == []


def test_an_absent_subject_is_skipped_not_invented():
    """An assertion naming a node that does not exist reports nothing here.

    Pass 2 owns unresolvable references. Reporting it again at Pass 4 would give the
    same defect two IDs and make the count of real invariant failures unreadable.
    """
    nodes = {"universe.t": _universe([{
        "id": "A1", "type": "all_reference", "subjects": ["scene.missing"],
        "field": "connections.rules_in_effect", "target": "rule.r",
    }])}
    assert run_pass_4(nodes) == []


# ─── o2 — failures name the assertion, the node, the field and the value ──────

@pytest.mark.scene("scene.universe-fixture-passes",
                   asserts=["scene.universe-fixture-passes/o2"], kind="adversarial",
                   nfr_checks=["rule.determinism-boundary"])
def test_a_failure_names_the_assertion_the_node_and_the_field():
    """A failure a reader cannot act on is a failure they will learn to skip."""
    scene = _node("scene.a", extra={"connections": {"rules_in_effect": []}})
    nodes = {"scene.a": scene, "universe.t": _universe([{
        "id": "A1", "type": "all_reference", "subjects": ["scene.a"],
        "field": "connections.rules_in_effect", "target": "rule.r",
    }])}

    issues = run_pass_4(nodes)
    assert len(issues) == 1
    issue = issues[0]
    assert issue.severity == "block" and issue.pass_num == 4
    assert issue.node_id == "scene.a"
    assert issue.field == "assertion.A1"
    assert "A1" in issue.reason and "rule.r" in issue.reason


# ─── o3 — an assertion that cannot fail is not an assertion ───────────────────

@pytest.mark.scene("scene.universe-fixture-passes",
                   asserts=["scene.universe-fixture-passes/o3"], kind="adversarial",
                   nfr_checks=["rule.invest-gate"])
def test_each_assertion_type_can_actually_fail():
    """Every supported assertion type catches the drift it exists to catch.

    `scene.universe-fixture-passes/o3` says an assertion that always passes
    regardless of universe content is not a useful assertion. The evaluator's side of
    that promise is that each type has a reachable failure path.
    """
    def fails(assertion, extra_nodes):
        nodes = dict(extra_nodes)
        nodes["universe.t"] = _universe([assertion])
        return [i for i in run_pass_4(nodes) if i.severity == "block"]

    # field_unique — two nodes sharing a value that must be unique
    assert fails(
        {"id": "U1", "type": "field_unique", "subjects": ["scene.a", "scene.b"],
         "field": "pass_threshold"},
        {"scene.a": _node("scene.a", extra={"pass_threshold": 0.9}),
         "scene.b": _node("scene.b", extra={"pass_threshold": 0.9})},
    )

    # field_ordered — a value that does not strictly ascend
    assert fails(
        {"id": "O1", "type": "field_ordered", "subjects": ["scene.a", "scene.b"],
         "field": "pass_threshold"},
        {"scene.a": _node("scene.a", extra={"pass_threshold": 0.9}),
         "scene.b": _node("scene.b", extra={"pass_threshold": 0.5})},
    )

    # outcome_exists — a declared outcome that is not there
    assert fails(
        {"id": "E1", "type": "outcome_exists", "subject": "scene.a",
         "outcome": "never-declared"},
        {"scene.a": _node("scene.a", extra={"world_change": [{"id": "other"}]})},
    )

    # outcome_absent — an outcome that must not be there and is
    assert fails(
        {"id": "N1", "type": "outcome_absent", "subject": "scene.a",
         "outcome": "present"},
        {"scene.a": _node("scene.a", extra={"world_change": [{"id": "present"}]})},
    )

    # mutual_exclusion — a story containing scenes that must never co-occur
    assert fails(
        {"id": "M1", "type": "mutual_exclusion", "nodes": ["scene.a", "scene.b"]},
        {"story.s": _node("story.s", "story",
                          {"scenes": ["scene.a", "scene.b"], "character": "character.c"})},
    )

    # complete_cluster — a member that does not reference its siblings
    assert fails(
        {"id": "C1", "type": "complete_cluster", "subjects": ["scene.a", "scene.b"],
         "via": "connections.contrasts_with"},
        {"scene.a": _node("scene.a", extra={"connections": {"contrasts_with": []}}),
         "scene.b": _node("scene.b", extra={"connections": {"contrasts_with": ["scene.a"]}})},
    )


def test_an_unknown_assertion_type_is_ignored_rather_than_crashing():
    """Forward compatibility: a universe pinned to a newer schema than the engine.

    Silence is the right answer only because Pass 1 enforces the vocabulary — this is
    the second line, not the first.
    """
    nodes = {"scene.a": _node("scene.a"),
             "universe.t": _universe([{"id": "X1", "type": "not-a-real-type"}])}
    assert run_pass_4(nodes) == []


def test_a_malformed_assertion_entry_is_skipped():
    """A list of assertions containing a bare string must not take down the pass."""
    nodes = {"scene.a": _node("scene.a"),
             "universe.t": _universe(["not-a-dict", {"id": "A1", "type": "all_reference",
                                                     "subjects": [], "field": "x",
                                                     "target": "y"}])}
    assert run_pass_4(nodes) == []
