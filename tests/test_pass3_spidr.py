"""Unit tests for nsm/_pass3_spidr.py — SPIDR decomposition gate checks."""
from pathlib import Path
from nsm._node_io import Issue, NodeFile
from nsm._pass3_spidr import _p3_check_spidr


def _make_node(node_id, node_type="scene", extra=None):
    h = {"id": node_id, "type": node_type, "version": "1.0", "status": "active"}
    if extra:
        h.update(extra)
    return NodeFile(path=Path(f"{node_id}.md"), node_id=node_id,
                    node_type=node_type, header=h, filename=f"{node_id}.md", prose="")


def _story_with_scenes(story_id, scene_ids):
    return _make_node(story_id, node_type="story",
                      extra={"story_type": "core-journey", "scenes": scene_ids})


def _run(story, scenes, extra_nodes=None):
    all_nodes = dict(scenes)
    if extra_nodes:
        all_nodes.update(extra_nodes)
    all_nodes[story.node_id] = story
    issues = []
    _p3_check_spidr(all_nodes, {story.node_id: story}, issues)
    return issues


# ─── gate ─────────────────────────────────────────────────────────────────────

def test_no_story_type_skipped():
    s = _make_node("story.a", node_type="story")
    issues = []
    _p3_check_spidr({"story.a": s}, {"story.a": s}, issues)
    assert issues == []


def test_empty_scenes_skipped():
    s = _story_with_scenes("story.a", [])
    issues = []
    _p3_check_spidr({"story.a": s}, {"story.a": s}, issues)
    assert issues == []


# ─── D dimension: > 3 preconditions ──────────────────────────────────────────

def test_d_dimension_more_than_3_preconditions_informs():
    scene = _make_node("scene.a", extra={
        "preconditions": [
            {"field": "f1", "value": True},
            {"field": "f2", "value": True},
            {"field": "f3", "value": True},
            {"field": "f4", "value": True},
        ]
    })
    s = _story_with_scenes("story.a", ["scene.a"])
    issues = _run(s, {"scene.a": scene})
    assert any("D dimension" in i.reason for i in issues)


# ─── R dimension: > 2 rules_in_effect ─────────────────────────────────────────

def test_r_dimension_more_than_2_rules_informs():
    scene = _make_node("scene.a", extra={
        "connections": {"rules_in_effect": ["rule.a", "rule.b", "rule.c"]}
    })
    s = _story_with_scenes("story.a", ["scene.a"])
    issues = _run(s, {"scene.a": scene})
    assert any("R dimension" in i.reason for i in issues)


# ─── aggregate: 1 dimension → inform ─────────────────────────────────────────

def test_one_dimension_emits_story_inform():
    scene = _make_node("scene.a", extra={
        "connections": {"rules_in_effect": ["rule.a", "rule.b", "rule.c"]}
    })
    s = _story_with_scenes("story.a", ["scene.a"])
    issues = _run(s, {"scene.a": scene})
    story_issues = [i for i in issues if i.node_id == "story.a"]
    assert any(i.severity == "inform" for i in story_issues)


# ─── aggregate: 2 dimensions → warn ──────────────────────────────────────────

def test_two_dimensions_emits_story_warn():
    scene = _make_node("scene.a", extra={
        "preconditions": [
            {"field": "f1", "value": True},
            {"field": "f2", "value": True},
            {"field": "f3", "value": True},
            {"field": "f4", "value": True},
        ],
        "connections": {"rules_in_effect": ["rule.a", "rule.b", "rule.c"]}
    })
    s = _story_with_scenes("story.a", ["scene.a"])
    issues = _run(s, {"scene.a": scene})
    story_issues = [i for i in issues if i.node_id == "story.a"]
    assert any(i.severity == "warn" for i in story_issues)


# ─── I dimension: object with depends_on ─────────────────────────────────────

def test_i_dimension_object_with_depends_on_informs():
    obj = _make_node("object.foo", node_type="object",
                     extra={"connections": {"depends_on": ["object.dep"]}})
    scene = _make_node("scene.a", extra={"object": "object.foo"})
    s = _story_with_scenes("story.a", ["scene.a"])
    issues = _run(s, {"scene.a": scene}, extra_nodes={"object.foo": obj})
    assert any("I dimension" in i.reason for i in issues)
