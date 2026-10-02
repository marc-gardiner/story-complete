"""Unit tests for nsm/_pass2.py — reference resolution checks."""
from pathlib import Path

import pytest

from nsm._node_io import Issue, NodeFile
from nsm._pass2 import (
    _p2_missing,
    _p2_check_scene_refs,
    _p2_check_story_refs,
    _p2_check_connection_refs,
    _p2_check_object_refs,
    _p2_check_condition_refs,
    _p2_check_eval_result_refs,
    run_pass2,
)


def _make_node(node_id, node_type, header, filename=None):
    return NodeFile(
        path=Path(filename or f"{node_id}.md"),
        node_id=node_id,
        node_type=node_type,
        header=header,
        filename=filename or f"{node_id}.md",
        prose="",
    )


def _stub(node_id, node_type):
    return _make_node(node_id, node_type, {
        "id": node_id, "type": node_type, "version": "1.0", "status": "stub",
    })


def _active(node_id, node_type, extra=None):
    h = {"id": node_id, "type": node_type, "version": "1.0", "status": "active"}
    if extra:
        h.update(extra)
    return _make_node(node_id, node_type, h)


# ─── _p2_missing ────────────────────────────────────────────────────────────

def test_p2_missing_appends_block():
    issues = []
    _p2_missing(issues, "scene.missing", "scene.caller", "connections.follows_from")
    assert len(issues) == 1
    assert issues[0].severity == "block"
    assert "scene.missing" in issues[0].reason
    assert issues[0].node_id == "scene.caller"
    assert issues[0].field == "connections.follows_from"


# ─── _p2_check_scene_refs ───────────────────────────────────────────────────

def test_scene_refs_all_present():
    nodes = {
        "character.x": _active("character.x", "character"),
        "location.y": _active("location.y", "location"),
        "object.z": _active("object.z", "object"),
    }
    issues = []
    h = {"primary_character": "character.x", "location": "location.y", "object": "object.z"}
    _p2_check_scene_refs("scene.test", h, nodes, issues)
    assert issues == []


def test_scene_refs_missing_primary_character():
    nodes = {
        "location.y": _active("location.y", "location"),
        "object.z": _active("object.z", "object"),
    }
    issues = []
    h = {"primary_character": "character.missing", "location": "location.y", "object": "object.z"}
    _p2_check_scene_refs("scene.test", h, nodes, issues)
    assert any(i.field == "primary_character" and i.severity == "block" for i in issues)


def test_scene_refs_missing_location():
    nodes = {
        "character.x": _active("character.x", "character"),
        "object.z": _active("object.z", "object"),
    }
    issues = []
    h = {"primary_character": "character.x", "location": "location.missing", "object": "object.z"}
    _p2_check_scene_refs("scene.test", h, nodes, issues)
    assert any(i.field == "location" and i.severity == "block" for i in issues)


def test_scene_refs_missing_object():
    nodes = {
        "character.x": _active("character.x", "character"),
        "location.y": _active("location.y", "location"),
    }
    issues = []
    h = {"primary_character": "character.x", "location": "location.y", "object": "object.missing"}
    _p2_check_scene_refs("scene.test", h, nodes, issues)
    assert any(i.field == "object" and i.severity == "block" for i in issues)


def test_scene_refs_secondary_characters_missing():
    nodes = {}
    issues = []
    h = {"secondary_characters": ["character.missing"]}
    _p2_check_scene_refs("scene.test", h, nodes, issues)
    assert any(i.field == "secondary_characters" and i.severity == "block" for i in issues)


def test_scene_refs_secondary_characters_all_present():
    nodes = {"character.a": _active("character.a", "character")}
    issues = []
    h = {"secondary_characters": ["character.a"]}
    _p2_check_scene_refs("scene.test", h, nodes, issues)
    assert issues == []


# ─── _p2_check_story_refs ───────────────────────────────────────────────────

def test_story_refs_character_missing():
    issues = []
    _p2_check_story_refs("story.x", {"character": "character.missing"}, "active", {}, issues)
    assert any(i.field == "character" and i.severity == "block" for i in issues)


def test_story_refs_character_present():
    char = _active("character.x", "character")
    issues = []
    _p2_check_story_refs("story.x", {"character": "character.x"}, "active", {"character.x": char}, issues)
    assert issues == []


@pytest.mark.scene("scene.pass2-passed", asserts=["scene.pass2-passed/o3"],
                   kind="adversarial", nfr_checks=["rule.meta-file-authority"])
def test_story_refs_stub_scene_in_active_story_blocks():
    scene_stub = _stub("scene.stub", "scene")
    issues = []
    _p2_check_story_refs("story.x", {"scenes": ["scene.stub"]}, "active", {"scene.stub": scene_stub}, issues)
    assert any(i.severity == "block" for i in issues)


def test_story_refs_stub_scene_in_draft_story_warns():
    scene_stub = _stub("scene.stub", "scene")
    issues = []
    _p2_check_story_refs("story.x", {"scenes": ["scene.stub"]}, "draft", {"scene.stub": scene_stub}, issues)
    assert any(i.severity == "warn" for i in issues)
    assert all(i.severity != "block" for i in issues)


def test_story_refs_missing_scene_blocks():
    issues = []
    _p2_check_story_refs("story.x", {"scenes": ["scene.missing"]}, "active", {}, issues)
    assert any(i.severity == "block" for i in issues)


def test_story_refs_active_scene_clean():
    scene = _active("scene.foo", "scene")
    char = _active("character.x", "character")
    nodes = {"scene.foo": scene, "character.x": char}
    issues = []
    _p2_check_story_refs("story.x",
                          {"character": "character.x", "scenes": ["scene.foo"]},
                          "active", nodes, issues)
    assert issues == []


# ─── _p2_check_connection_refs ──────────────────────────────────────────────

def test_connection_refs_follows_from_missing():
    issues = []
    _p2_check_connection_refs("scene.x", {"follows_from": ["scene.missing"]}, {}, issues)
    assert any(i.severity == "block" for i in issues)


def test_connection_refs_follows_from_present():
    target = _active("scene.target", "scene")
    issues = []
    _p2_check_connection_refs("scene.x", {"follows_from": ["scene.target"]},
                               {"scene.target": target}, issues)
    assert issues == []


def test_connection_refs_leads_to_missing():
    issues = []
    _p2_check_connection_refs("scene.x", {"leads_to": ["scene.missing"]}, {}, issues)
    assert any(i.severity == "block" for i in issues)


def test_connection_refs_contrasts_with_missing():
    issues = []
    _p2_check_connection_refs("scene.x", {"contrasts_with": ["scene.missing"]}, {}, issues)
    assert any(i.severity == "block" for i in issues)


def test_connection_refs_rules_in_effect_missing():
    issues = []
    _p2_check_connection_refs("scene.x", {"rules_in_effect": ["rule.missing"]}, {}, issues)
    assert any(i.severity == "block" for i in issues)


@pytest.mark.scene("scene.pass2-passed", asserts=["scene.pass2-passed/o4"],
                   kind="edge-case", nfr_checks=["rule.determinism-boundary"])
def test_connection_refs_foreshadows_stub_warns():
    stub = _stub("scene.future", "scene")
    issues = []
    _p2_check_connection_refs("scene.x", {"foreshadows": ["scene.future"]},
                               {"scene.future": stub}, issues)
    assert any(i.severity == "warn" for i in issues)
    assert all(i.severity != "block" for i in issues)


def test_connection_refs_foreshadows_missing_blocks():
    issues = []
    _p2_check_connection_refs("scene.x", {"foreshadows": ["scene.missing"]}, {}, issues)
    assert any(i.severity == "block" for i in issues)


def test_connection_refs_empty_connections_no_issue():
    issues = []
    _p2_check_connection_refs("scene.x", {}, {}, issues)
    assert issues == []


# ─── _p2_check_object_refs ──────────────────────────────────────────────────

def test_object_refs_depends_on_missing():
    issues = []
    _p2_check_object_refs("object.x", {"depends_on": ["object.missing"]}, {}, {}, issues)
    assert any(i.severity == "block" for i in issues)


def test_object_refs_depends_on_present():
    dep = _active("object.dep", "object")
    issues = []
    _p2_check_object_refs("object.x", {"depends_on": ["object.dep"]}, {}, {"object.dep": dep}, issues)
    assert issues == []


def test_object_refs_scenes_missing():
    issues = []
    _p2_check_object_refs("object.x", {}, {"scenes": ["scene.missing"]}, {}, issues)
    assert any(i.severity == "block" for i in issues)


def test_object_refs_rules_missing():
    issues = []
    _p2_check_object_refs("object.x", {}, {"rules": ["rule.missing"]}, {}, issues)
    assert any(i.severity == "block" for i in issues)


def test_object_refs_all_present():
    dep = _active("object.dep", "object")
    sc = _active("scene.a", "scene")
    rule = _active("rule.r", "rule")
    nodes = {"object.dep": dep, "scene.a": sc, "rule.r": rule}
    issues = []
    _p2_check_object_refs("object.x", {"depends_on": ["object.dep"]},
                           {"scenes": ["scene.a"], "rules": ["rule.r"]}, nodes, issues)
    assert issues == []


# ─── _p2_check_condition_refs ───────────────────────────────────────────────

def test_condition_refs_header_satisfied_by_missing():
    issues = []
    _p2_check_condition_refs("condition.x", {"satisfied_by": ["scene.missing"]}, {}, {}, issues)
    assert any(i.severity == "block" for i in issues)


def test_condition_refs_connections_satisfied_by_missing():
    issues = []
    _p2_check_condition_refs("condition.x", {}, {"satisfied_by": ["scene.missing"]}, {}, issues)
    assert any(i.severity == "block" for i in issues)


def test_condition_refs_clean():
    scene = _active("scene.foo", "scene")
    issues = []
    _p2_check_condition_refs("condition.x", {"satisfied_by": ["scene.foo"]}, {}, {"scene.foo": scene}, issues)
    assert issues == []


# ─── _p2_check_eval_result_refs ─────────────────────────────────────────────

def test_eval_result_scene_id_missing():
    issues = []
    _p2_check_eval_result_refs("eval_result.x", {"scene_id": "scene.missing"}, {}, issues)
    assert any(i.severity == "block" for i in issues)


def test_eval_result_scene_id_present():
    scene = _active("scene.foo", "scene")
    issues = []
    _p2_check_eval_result_refs("eval_result.x", {"scene_id": "scene.foo"}, {"scene.foo": scene}, issues)
    assert issues == []


def test_eval_result_no_scene_id_no_issue():
    issues = []
    _p2_check_eval_result_refs("eval_result.x", {}, {}, issues)
    assert issues == []


# ─── run_pass2 integration ──────────────────────────────────────────────────

def test_run_pass2_skips_p1_blocked_nodes():
    nodes = {
        "scene.broken": _make_node("scene.broken", "scene", {
            "id": "scene.broken", "status": "active",
            "primary_character": "character.missing",
            "location": "location.missing",
            "object": "object.missing",
            "connections": {},
        }),
    }
    p1_issues = [Issue(node_id="scene.broken", pass_num=1, field="id",
                       severity="block", reason="bad prefix")]
    issues = run_pass2(nodes, p1_issues)
    assert issues == []


def test_run_pass2_skips_stub_scenes():
    nodes = {"scene.stub": _stub("scene.stub", "scene")}
    issues = run_pass2(nodes, [])
    block_issues = [i for i in issues if i.severity == "block"]
    assert block_issues == []


def test_run_pass2_scene_missing_refs_blocks():
    nodes = {
        "scene.foo": _make_node("scene.foo", "scene", {
            "id": "scene.foo", "type": "scene", "version": "1.0", "status": "active",
            "primary_character": "character.missing",
            "location": "location.missing",
            "object": "object.missing",
            "connections": {},
        }, "scene.foo.md"),
    }
    issues = run_pass2(nodes, [])
    assert any(i.severity == "block" for i in issues)


@pytest.mark.scene("scene.pass2-passed", asserts=["scene.pass2-passed/o1"],
                   kind="happy-path",
                   nfr_checks=["rule.determinism-boundary", "rule.meta-file-authority"])
def test_run_pass2_scene_clean():
    char = _active("character.x", "character")
    loc = _active("location.y", "location")
    obj = _active("object.z", "object")
    scene = _make_node("scene.foo", "scene", {
        "id": "scene.foo", "type": "scene", "version": "1.0", "status": "active",
        "primary_character": "character.x",
        "location": "location.y",
        "object": "object.z",
        "connections": {},
    }, "scene.foo.md")
    nodes = {"scene.foo": scene, "character.x": char, "location.y": loc, "object.z": obj}
    issues = run_pass2(nodes, [])
    block_issues = [i for i in issues if i.severity == "block"]
    assert block_issues == []


def test_run_pass2_story_with_stub_scene_in_active_story():
    stub_scene = _stub("scene.stub", "scene")
    story = _make_node("story.x", "story", {
        "id": "story.x", "type": "story", "version": "1.0", "status": "active",
        "scenes": ["scene.stub"],
        "connections": {},
    }, "story.x.md")
    nodes = {"story.x": story, "scene.stub": stub_scene}
    issues = run_pass2(nodes, [])
    assert any(i.severity == "block" and i.node_id == "story.x" for i in issues)


# ─── BUG-A06: a present-but-empty reference is a finding, not a skip ─────────

@pytest.mark.parametrize("empty", [None, "", "   "])
def test_empty_scene_ref_is_blocked(empty):
    issues = []
    h = {"primary_character": empty, "location": empty, "object": empty}
    _p2_check_scene_refs("scene.test", h, {}, issues)
    assert {i.field for i in issues} == {"primary_character", "location", "object"}
    assert all(i.severity == "block" for i in issues)


@pytest.mark.parametrize("empty", [None, ""])
def test_empty_story_character_and_eval_scene_id_are_blocked(empty):
    issues = []
    _p2_check_story_refs("story.x", {"character": empty}, "active", {}, issues)
    _p2_check_eval_result_refs("eval_result.x", {"scene_id": empty}, {}, issues)
    assert {i.field for i in issues} == {"character", "scene_id"}


def test_absent_ref_is_left_to_pass1():
    issues = []
    _p2_check_scene_refs("scene.test", {}, {}, issues)
    assert issues == []
