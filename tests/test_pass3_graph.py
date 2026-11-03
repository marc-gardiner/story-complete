"""Unit tests for nsm/_pass3_graph.py — graph integrity checks."""
from pathlib import Path

import pytest

from nsm._node_io import Issue, NodeFile
from nsm._pass3_graph import (
    _p3_check_circular_follows_from,
    _p3_check_unresolved_contradictions,
    _p3_check_typed_precondition_outcomes,
)


def _make_scene(scene_id, extra=None):
    h = {"id": scene_id, "type": "scene", "version": "1.0", "status": "active"}
    if extra:
        h.update(extra)
    return NodeFile(
        path=Path(f"{scene_id}.md"),
        node_id=scene_id,
        node_type="scene",
        header=h,
        filename=f"{scene_id}.md",
        prose="",
    )


# ── _p3_check_circular_follows_from ──────────────────────────────────────────

def test_circular_follows_from_detected():
    scene_a = _make_scene("scene.a", {"connections": {"follows_from": ["scene.b"]}})
    scene_b = _make_scene("scene.b", {"connections": {"follows_from": ["scene.a"]}})
    issues = []
    _p3_check_circular_follows_from({"scene.a": scene_a, "scene.b": scene_b}, issues)
    assert any(i.severity == "block" for i in issues)


def test_no_circular_follows_from():
    scene_a = _make_scene("scene.a", {"connections": {"follows_from": ["scene.b"]}})
    scene_b = _make_scene("scene.b")
    issues = []
    _p3_check_circular_follows_from({"scene.a": scene_a, "scene.b": scene_b}, issues)
    assert issues == []


def test_three_node_cycle_detected():
    scene_a = _make_scene("scene.a", {"connections": {"follows_from": ["scene.b"]}})
    scene_b = _make_scene("scene.b", {"connections": {"follows_from": ["scene.c"]}})
    scene_c = _make_scene("scene.c", {"connections": {"follows_from": ["scene.a"]}})
    issues = []
    _p3_check_circular_follows_from(
        {"scene.a": scene_a, "scene.b": scene_b, "scene.c": scene_c}, issues
    )
    assert any(i.severity == "block" for i in issues)


def test_no_connections_no_issue():
    issues = []
    _p3_check_circular_follows_from({"scene.a": _make_scene("scene.a")}, issues)
    assert issues == []


# ── _p3_check_unresolved_contradictions ──────────────────────────────────────

@pytest.mark.scene("scene.contradiction-flagged",
                   asserts=["scene.contradiction-flagged/o1"], kind="adversarial",
                   nfr_checks=["rule.contradiction-must-resolve"])
def test_unresolved_contradiction_emits_warn():
    scene = _make_scene("scene.a", {"connections": {"contradicts": ["scene.b"]}})
    issues = []
    _p3_check_unresolved_contradictions({"scene.a": scene}, "warn", issues)
    assert len(issues) == 1
    assert issues[0].severity == "warn"
    assert "scene.b" in issues[0].reason


def test_resolved_contradiction_no_issue():
    a = _make_scene("scene.a", {
        "connections": {"contradicts": ["scene.b"]},
        "resolution_note": "scene.b removed — design decision documented",
    })
    b = _make_scene("scene.b", {"resolution_note": "see scene.a"})
    issues = []
    _p3_check_unresolved_contradictions({"scene.a": a, "scene.b": b}, "warn", issues)
    assert issues == []


@pytest.mark.parametrize("note", ["", "   ", None])
def test_blank_resolution_note_on_either_endpoint_still_blocks(note):
    good = "design decision documented"
    for a_note, b_note in [(note, good), (good, note)]:
        a = _make_scene("scene.a", {"connections": {"contradicts": ["scene.b"]},
                                    "resolution_note": a_note})
        b = _make_scene("scene.b", {"resolution_note": b_note})
        issues = []
        _p3_check_unresolved_contradictions({"scene.a": a, "scene.b": b}, "block", issues)
        assert len(issues) == 1, (a_note, b_note)


def test_contradiction_suppressed_when_override_none():
    scene = _make_scene("scene.a", {"connections": {"contradicts": ["scene.b"]}})
    issues = []
    _p3_check_unresolved_contradictions({"scene.a": scene}, None, issues)
    assert issues == []


@pytest.mark.scene("scene.contradiction-flagged",
                   asserts=["scene.contradiction-flagged/o2"], kind="adversarial",
                   nfr_checks=["rule.contradiction-must-resolve", "rule.determinism-boundary"])
def test_contradiction_can_block():
    scene = _make_scene("scene.a", {"connections": {"contradicts": ["scene.b"]}})
    issues = []
    _p3_check_unresolved_contradictions({"scene.a": scene}, "block", issues)
    assert issues[0].severity == "block"


# ── _p3_check_typed_precondition_outcomes ────────────────────────────────────

def test_typed_precondition_missing_outcome_emits():
    source = _make_scene("scene.src", {
        "world_change": [{"id": "event-happened", "outcome_type": "state_change"}],
    })
    dependent = _make_scene("scene.dep", {
        "preconditions": [{"source": "scene.src", "outcome": "other-outcome"}],
    })
    nodes = {"scene.src": source, "scene.dep": dependent}
    issues = []
    _p3_check_typed_precondition_outcomes(nodes, {"scene.dep": dependent}, "warn", issues)
    assert any("other-outcome" in i.reason for i in issues)


@pytest.mark.scene("scene.pass2-passed", asserts=["scene.pass2-passed/o2"],
                   kind="happy-path", nfr_checks=["rule.meta-file-authority"])
def test_typed_precondition_declared_outcome_ok():
    source = _make_scene("scene.src", {
        "world_change": [{"id": "event-happened", "outcome_type": "state_change"}],
    })
    dependent = _make_scene("scene.dep", {
        "preconditions": [{"source": "scene.src", "outcome": "event-happened"}],
    })
    nodes = {"scene.src": source, "scene.dep": dependent}
    issues = []
    _p3_check_typed_precondition_outcomes(nodes, {"scene.dep": dependent}, "warn", issues)
    assert issues == []


def test_typed_precondition_stub_source_skipped():
    source = _make_scene("scene.src", {"status": "stub"})
    dependent = _make_scene("scene.dep", {
        "preconditions": [{"source": "scene.src", "outcome": "anything"}],
    })
    nodes = {"scene.src": source, "scene.dep": dependent}
    issues = []
    _p3_check_typed_precondition_outcomes(nodes, {"scene.dep": dependent}, "warn", issues)
    assert issues == []


def test_typed_precondition_suppressed_when_override_none():
    source = _make_scene("scene.src", {
        "world_change": [{"id": "event-happened", "outcome_type": "state_change"}],
    })
    dependent = _make_scene("scene.dep", {
        "preconditions": [{"source": "scene.src", "outcome": "missing-outcome"}],
    })
    nodes = {"scene.src": source, "scene.dep": dependent}
    issues = []
    _p3_check_typed_precondition_outcomes(nodes, {"scene.dep": dependent}, None, issues)
    assert issues == []


def test_story_cycle_detected():
    """BR-I2 covers stories as well as scenes; the check is node-type agnostic."""
    def _story(sid, ff):
        h = {"id": sid, "type": "story", "version": "1.0", "status": "active",
             "connections": {"follows_from": ff}}
        return NodeFile(path=Path(f"{sid}.md"), node_id=sid, node_type="story",
                        header=h, filename=f"{sid}.md", prose="")
    stories = {"story.a": _story("story.a", ["story.b"]),
               "story.b": _story("story.b", ["story.a"])}
    issues = []
    _p3_check_circular_follows_from(stories, issues)
    assert [i.node_id for i in issues] == ["story.a"]
    assert issues[0].severity == "block"
