"""Unit tests for nsm/_pass3_coverage.py — object/character/rule coverage checks."""
from pathlib import Path

import pytest
from nsm._graph import UniverseGraph
from nsm._node_io import Issue, NodeFile
from nsm._pass3_coverage import (
    _p3_check_object_coverage,
    _p3_check_character_coverage,
    _p3_check_rule_coverage,
    _p3_check_object_adversarial_coverage,
)


def _make_node(node_id, node_type="scene", extra=None):
    h = {"id": node_id, "type": node_type, "version": "1.0", "status": "active"}
    if extra:
        h.update(extra)
    return NodeFile(path=Path(f"{node_id}.md"), node_id=node_id,
                    node_type=node_type, header=h, filename=f"{node_id}.md", prose="")


def _graph(*nodes):
    """Build a real graph from these nodes — object coverage reads `exercises` edges.

    The check takes a graph rather than a scene dict since slice 3; constructing one
    here keeps the unit test exercising the same path the validator does, instead of a
    hand-built stand-in that could drift from it.
    """
    return UniverseGraph.build({n.node_id: n for n in nodes})


# ─── object coverage ─────────────────────────────────────────────────────────

def test_object_without_scene_blocks_when_stories_active():
    obj = _make_node("object.foo", node_type="object")
    issues = []
    _p3_check_object_coverage(_graph(obj), {"object.foo": obj},
                              has_active_stories=True, issues=issues)
    assert any(i.severity == "block" for i in issues)


def test_object_without_scene_warns_when_no_stories():
    obj = _make_node("object.foo", node_type="object")
    issues = []
    _p3_check_object_coverage(_graph(obj), {"object.foo": obj},
                              has_active_stories=False, issues=issues)
    assert any(i.severity == "warn" for i in issues)


@pytest.mark.scene("scene.pass3-passed", asserts=["scene.pass3-passed/o4"],
                   kind="happy-path", nfr_checks=["rule.determinism-boundary"])
def test_object_exercised_by_scene_no_issue():
    scene = _make_node("scene.a", extra={"object": "object.foo"})
    obj = _make_node("object.foo", node_type="object")
    issues = []
    _p3_check_object_coverage(_graph(scene, obj), {"object.foo": obj},
                               has_active_stories=True, issues=issues)
    assert issues == []


def test_dependency_object_excluded():
    dep = _make_node("object.dep", node_type="object")
    top = _make_node("object.top", node_type="object",
                     extra={"connections": {"depends_on": ["object.dep"]}})
    issues = []
    _p3_check_object_coverage(_graph(dep, top), {"object.dep": dep, "object.top": top},
                               has_active_stories=True, issues=issues)
    ids = [i.node_id for i in issues]
    assert "object.dep" not in ids
    assert "object.top" in ids


# ─── character coverage ───────────────────────────────────────────────────────

def test_uncovered_character_warns():
    char = _make_node("character.alice", node_type="character")
    issues = []
    _p3_check_character_coverage({}, {}, {"character.alice": char}, issues)
    assert any(i.node_id == "character.alice" for i in issues)


@pytest.mark.scene("scene.pass3-passed", asserts=["scene.pass3-passed/o4"],
                   kind="happy-path", nfr_checks=["rule.determinism-boundary"])
def test_character_covered_via_story():
    char = _make_node("character.alice", node_type="character")
    story = _make_node("story.onboarding", node_type="story",
                       extra={"character": "character.alice"})
    issues = []
    _p3_check_character_coverage({}, {"story.onboarding": story},
                                  {"character.alice": char}, issues)
    assert issues == []


def test_character_covered_via_secondary():
    char = _make_node("character.bob", node_type="character")
    scene = _make_node("scene.a",
                       extra={"secondary_characters": ["character.bob"]})
    issues = []
    _p3_check_character_coverage({"scene.a": scene}, {},
                                  {"character.bob": char}, issues)
    assert issues == []


# ─── rule coverage ────────────────────────────────────────────────────────────

def test_uncovered_rule_warns():
    rule = _make_node("rule.privacy", node_type="rule")
    issues = []
    _p3_check_rule_coverage({}, {"rule.privacy": rule}, genre_rule_ids=None, issues=issues)
    assert any(i.node_id == "rule.privacy" for i in issues)


@pytest.mark.scene("scene.pass3-passed", asserts=["scene.pass3-passed/o4"],
                   kind="happy-path", nfr_checks=["rule.determinism-boundary"])
def test_covered_rule_no_warn():
    rule = _make_node("rule.privacy", node_type="rule")
    scene = _make_node("scene.a",
                       extra={"connections": {"rules_in_effect": ["rule.privacy"]}})
    issues = []
    _p3_check_rule_coverage({"scene.a": scene}, {"rule.privacy": rule},
                             genre_rule_ids=None, issues=issues)
    assert issues == []


# ─── adversarial coverage ─────────────────────────────────────────────────────

def test_object_without_adversarial_scene_warns():
    obj = _make_node("object.foo", node_type="object")
    issues = []
    _p3_check_object_adversarial_coverage({}, {"object.foo": obj}, issues)
    assert any(i.node_id == "object.foo" for i in issues)


def test_object_with_adversarial_scene_no_warn():
    obj = _make_node("object.foo", node_type="object")
    scene = _make_node("scene.a",
                       extra={"object": "object.foo",
                              "scene_type": ["adversarial"]})
    issues = []
    _p3_check_object_adversarial_coverage({"scene.a": scene}, {"object.foo": obj}, issues)
    assert issues == []
