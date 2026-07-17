"""Unit tests for nsm/_common.py — field helpers, milestone logic, genre overrides."""
import json
from pathlib import Path
from unittest.mock import patch

import pytest

from nsm._node_io import NodeFile
from nsm._common import (
    _get_story_scenes,
    _get_connections,
    _get_scene_types,
    _get_preconditions,
    _get_rules_in_effect,
    _get_depends_on,
    _infer_type_from_filename,
    _is_typed_precondition,
    _milestone_le,
    _milestone_parts,
    apply_milestone_filter,
    _apply_genre_override,
)


# ─── Field helpers ─────────────────────────────────────────────────────────────

def test_get_story_scenes_top_level():
    h = {"scenes": ["scene.a", "scene.b"]}
    assert _get_story_scenes(h) == ["scene.a", "scene.b"]


def test_get_story_scenes_in_connections():
    h = {"connections": {"scenes": ["scene.c"]}}
    assert _get_story_scenes(h) == ["scene.c"]


def test_get_story_scenes_top_level_takes_priority():
    h = {"scenes": ["scene.a"], "connections": {"scenes": ["scene.b"]}}
    assert _get_story_scenes(h) == ["scene.a"]


def test_get_story_scenes_empty():
    assert _get_story_scenes({}) == []


def test_get_connections_present():
    h = {"connections": {"follows_from": ["scene.x"]}}
    assert _get_connections(h) == {"follows_from": ["scene.x"]}


def test_get_connections_absent():
    assert _get_connections({}) == {}


def test_get_connections_null():
    assert _get_connections({"connections": None}) == {}


def test_get_scene_types_string():
    assert _get_scene_types({"scene_type": "happy-path"}) == ["happy-path"]


def test_get_scene_types_list():
    assert _get_scene_types({"scene_type": ["happy-path", "adversarial"]}) == ["happy-path", "adversarial"]


def test_get_scene_types_none():
    assert _get_scene_types({}) == []


def test_get_preconditions():
    h = {"preconditions": [{"condition": "x == 1"}]}
    assert _get_preconditions(h) == [{"condition": "x == 1"}]


def test_get_preconditions_absent():
    assert _get_preconditions({}) == []


def test_get_rules_in_effect():
    h = {"connections": {"rules_in_effect": ["rule.perf"]}}
    assert _get_rules_in_effect(h) == ["rule.perf"]


def test_get_rules_in_effect_absent():
    assert _get_rules_in_effect({}) == []


def test_get_depends_on_top_level():
    h = {"depends_on": ["object.dep"]}
    assert "object.dep" in _get_depends_on(h)


def test_get_depends_on_in_connections():
    h = {"connections": {"depends_on": ["object.dep"]}}
    assert "object.dep" in _get_depends_on(h)


def test_infer_type_from_filename():
    assert _infer_type_from_filename("scene.foo.md") == "scene"
    assert _infer_type_from_filename("character.bar.md") == "character"
    assert _infer_type_from_filename("rule.perf.md") == "rule"
    assert _infer_type_from_filename("unknown.md") is None


def test_is_typed_precondition_true():
    assert _is_typed_precondition({"source": "object.x", "outcome": "done"}) is True


def test_is_typed_precondition_false_prose():
    assert _is_typed_precondition("character.logged_in == true") is False


def test_is_typed_precondition_false_missing_outcome():
    assert _is_typed_precondition({"source": "object.x"}) is False


# ─── Milestone helpers ─────────────────────────────────────────────────────────

@pytest.mark.parametrize("a,b,expected", [
    ("v1.0", "v1.0", True),
    ("v1.0", "v1.1", True),
    ("v1.1", "v1.0", False),
    ("v1.0", "v2.0", True),
    ("v2.0", "v1.9", False),
    ("1.0", "1.1", True),
    ("1.1", "1.0", False),
])
def test_milestone_le(a, b, expected):
    assert _milestone_le(a, b) == expected


def test_milestone_parts_numeric():
    assert _milestone_parts("v1.2") == [(0, 1), (0, 2)]


def test_milestone_parts_mixed():
    parts = _milestone_parts("v1.0-alpha")
    assert (0, 1) in parts
    assert (0, 0) in parts


def _make_node(node_id, node_type, header, path=None):
    return NodeFile(
        path=path or Path(f"{node_id}.md"),
        node_id=node_id,
        node_type=node_type,
        header=header,
        filename=f"{node_id}.md",
        prose="",
    )


def test_apply_milestone_filter_stubs_future_node():
    node = _make_node("scene.future", "scene", {
        "id": "scene.future", "type": "scene", "status": "active",
        "milestone": "v2.0",
        "world_change": [{"id": "x", "description": "x", "outcome_type": "state-change"}],
    })
    result = apply_milestone_filter({"scene.future": node}, as_of="v1.0")
    assert result["scene.future"].header["status"] == "stub"


def test_apply_milestone_filter_preserves_current_node():
    node = _make_node("scene.current", "scene", {
        "id": "scene.current", "type": "scene", "status": "active",
        "milestone": "v1.0",
    })
    result = apply_milestone_filter({"scene.current": node}, as_of="v1.0")
    assert result["scene.current"].header["status"] == "active"


def test_apply_milestone_filter_no_milestone_unchanged():
    node = _make_node("scene.evergreen", "scene", {
        "id": "scene.evergreen", "type": "scene", "status": "active",
    })
    result = apply_milestone_filter({"scene.evergreen": node}, as_of="v1.0")
    assert result["scene.evergreen"].header["status"] == "active"


def test_apply_milestone_filter_removes_world_change_from_stubbed():
    node = _make_node("scene.future", "scene", {
        "id": "scene.future", "type": "scene", "status": "active",
        "milestone": "v2.0",
        "world_change": [{"id": "wc", "description": "something", "outcome_type": "state-change"}],
    })
    result = apply_milestone_filter({"scene.future": node}, as_of="v1.0")
    assert "world_change" not in result["scene.future"].header


# ─── Genre override ────────────────────────────────────────────────────────────

def test_apply_genre_override_no_override():
    assert _apply_genre_override("warn", None) == "warn"


def test_apply_genre_override_suppressed():
    assert _apply_genre_override("warn", "suppressed") is None


def test_apply_genre_override_warning():
    assert _apply_genre_override("block", "warning") == "warn"


def test_apply_genre_override_blocking():
    assert _apply_genre_override("warn", "blocking") == "block"


def test_apply_genre_override_unknown_value_falls_back():
    assert _apply_genre_override("warn", "unknown-value") == "warn"
