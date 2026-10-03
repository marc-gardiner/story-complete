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
    _milestone_key,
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


def test_milestone_key_ignores_leading_v_and_case():
    assert _milestone_key("v1.2") == _milestone_key("1.2") == _milestone_key("V1.2")


@pytest.mark.parametrize("a,b", [
    ("v1", "v1.0"),            # trailing .0 is insignificant (BUG-A08)
    ("v1.0", "v1.0.0"),
])
def test_equivalent_milestone_spellings_share_a_key(a, b):
    assert _milestone_key(a) == _milestone_key(b)
    assert _milestone_le(a, b) and _milestone_le(b, a)


@pytest.mark.parametrize("pre,release", [
    ("v2.0-rc1", "v2.0"),      # a pre-release precedes its own release (BUG-A09)
    ("v1.0-alpha", "v1.0-beta"),
    ("v2.0-rc2", "v2.0-rc10"),
    ("v2.0-rc1", "v2.1"),
])
def test_prerelease_ordering(pre, release):
    assert _milestone_le(pre, release)
    assert not _milestone_le(release, pre)


def test_blank_milestone_is_evergreen():
    # BUG-A15: available at every milestone, as --as-of and forward coherence read it.
    for blank in ("", "  ", None):
        assert _milestone_le(blank, "v1")
    assert not _milestone_le("v1", "")


def test_non_numeric_label_sorts_after_numeric_milestones():
    assert _milestone_le("v9.9", "Phase-2")
    assert not _milestone_le("Phase-2", "v9.9")
    assert _milestone_le("Phase-1", "Phase-2")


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


@pytest.mark.parametrize("node_ms,as_of", [("v1.0", "v1"), ("v2.0-rc1", "v2.0"), ("v1", "v1.0")])
def test_apply_milestone_filter_keeps_nodes_in_the_same_release(node_ms, as_of):
    # BUG-A08/A09: `--as-of v1` stubbed every v1.0 node; `--as-of v2.0` its own release
    # candidates.
    node = _make_node("scene.n", "scene", {
        "id": "scene.n", "type": "scene", "status": "active", "milestone": node_ms})
    assert apply_milestone_filter({"scene.n": node}, as_of=as_of)["scene.n"].header["status"] == "active"
