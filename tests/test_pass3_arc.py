"""Unit tests for nsm/_pass3_arc.py — DEEP arc health checks."""
from pathlib import Path
from nsm._graph import UniverseGraph
from nsm._node_io import Issue, NodeFile
from nsm._pass3_arc import (
    _p3_check_deep_d_stub_at_top,
    _p3_check_deep_e_unestimateable_arc,
    _p3_check_deep_p_no_ordering,
)


def _make_node(node_id, node_type="story", extra=None):
    h = {"id": node_id, "type": node_type, "version": "1.0", "status": "active"}
    if extra:
        h.update(extra)
    return NodeFile(path=Path(f"{node_id}.md"), node_id=node_id,
                    node_type=node_type, header=h, filename=f"{node_id}.md", prose="")


def _arc(arc_id, story_ids):
    return _make_node(arc_id, node_type="arc", extra={"stories": story_ids})


# ─── D1: stub at top ──────────────────────────────────────────────────────────

def test_d1_stub_at_top_triggers_warn():
    arc = _arc("arc.a", ["story.x", "story.y"])
    nodes = {
        "story.x": _make_node("story.x", extra={"status": "stub"}),
        "story.y": _make_node("story.y"),
    }
    issues = []
    _p3_check_deep_d_stub_at_top({"arc.a": arc}, nodes, issues)
    assert any(i.severity == "warn" for i in issues)


def test_d1_no_stub_no_warn():
    arc = _arc("arc.a", ["story.x", "story.y"])
    nodes = {
        "story.x": _make_node("story.x"),
        "story.y": _make_node("story.y"),
    }
    issues = []
    _p3_check_deep_d_stub_at_top({"arc.a": arc}, nodes, issues)
    assert issues == []


def test_d1_fewer_than_two_stories_skipped():
    arc = _arc("arc.a", ["story.x"])
    nodes = {"story.x": _make_node("story.x", extra={"status": "stub"})}
    issues = []
    _p3_check_deep_d_stub_at_top({"arc.a": arc}, nodes, issues)
    assert issues == []


# ─── D2: unestimateable arc ───────────────────────────────────────────────────

def test_d2_all_stories_lack_world_effects_warns():
    arc = _arc("arc.a", ["story.x", "story.y"])
    nodes = {
        "arc.a": arc,
        "story.x": _make_node("story.x"),
        "story.y": _make_node("story.y"),
    }
    graph = UniverseGraph.build(nodes)
    issues = []
    _p3_check_deep_e_unestimateable_arc({"arc.a": arc}, graph, issues)
    assert any(i.severity == "warn" for i in issues)


def test_d2_one_story_has_world_effects_no_warn():
    arc = _arc("arc.a", ["story.x", "story.y"])
    nodes = {
        "arc.a": arc,
        "story.x": _make_node("story.x", extra={"world_effects": ["state.set"]}),
        "story.y": _make_node("story.y"),
    }
    graph = UniverseGraph.build(nodes)
    issues = []
    _p3_check_deep_e_unestimateable_arc({"arc.a": arc}, graph, issues)
    assert issues == []


def test_d2_no_present_stories_skipped():
    arc = _arc("arc.a", ["story.missing"])
    graph = UniverseGraph.build({"arc.a": arc})
    issues = []
    _p3_check_deep_e_unestimateable_arc({"arc.a": arc}, graph, issues)
    assert issues == []


def test_d2_ignores_a_retired_storys_stale_world_effects():
    """BUG-C11: a non-participating story's stale world_effects must not mask
    DEEP-E on the arc's one live story, which declares none."""
    arc = _arc("arc.a", ["story.retired", "story.live"])
    nodes = {
        "arc.a": arc,
        "story.retired": _make_node(
            "story.retired",
            extra={"status": "deprecated", "world_effects": ["a stale effect"]},
        ),
        "story.live": _make_node("story.live"),
    }
    graph = UniverseGraph.build(nodes)
    issues = []
    _p3_check_deep_e_unestimateable_arc({"arc.a": arc}, graph, issues)
    assert any(i.severity == "warn" for i in issues)


# ─── D3: no ordering ─────────────────────────────────────────────────────────

def test_d3_no_follows_from_ordering_warns():
    arc = _arc("arc.a", ["story.x", "story.y"])
    nodes = {
        "story.x": _make_node("story.x"),
        "story.y": _make_node("story.y"),
    }
    issues = []
    _p3_check_deep_p_no_ordering({"arc.a": arc}, nodes, issues)
    assert any(i.severity == "warn" for i in issues)


def test_d3_has_ordering_no_warn():
    arc = _arc("arc.a", ["story.x", "story.y"])
    nodes = {
        "story.x": _make_node("story.x", extra={"connections": {"follows_from": ["story.y"]}}),
        "story.y": _make_node("story.y"),
    }
    issues = []
    _p3_check_deep_p_no_ordering({"arc.a": arc}, nodes, issues)
    assert issues == []


def test_d3_single_story_skipped():
    arc = _arc("arc.a", ["story.x"])
    nodes = {"story.x": _make_node("story.x")}
    issues = []
    _p3_check_deep_p_no_ordering({"arc.a": arc}, nodes, issues)
    assert issues == []
