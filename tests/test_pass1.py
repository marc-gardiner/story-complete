"""Unit tests for nsm/_pass1.py — schema conformance checks."""
from pathlib import Path
from unittest.mock import patch

import pytest

from nsm._node_io import NodeFile
from nsm._pass1 import (
    _p1_check_id_prefix,
    _p1_check_status,
    _p1_check_pass_threshold,
    _p1_check_required_fields,
    _p1_check_declared_enums,
    _p1_check_universe_genre,
    run_pass1,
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


# ─── _p1_check_id_prefix ────────────────────────────────────────────────────

def test_id_prefix_correct_scene():
    issues = []
    _p1_check_id_prefix("scene.foo", "scene.foo.md", issues)
    assert issues == []


def test_id_prefix_correct_rule():
    issues = []
    _p1_check_id_prefix("rule.perf", "rule.perf.md", issues)
    assert issues == []


def test_id_prefix_wrong_type():
    issues = []
    _p1_check_id_prefix("character.foo", "scene.foo.md", issues)
    assert len(issues) == 1
    assert issues[0].severity == "block"
    assert "scene." in issues[0].reason


def test_id_prefix_unknown_filename_skipped():
    issues = []
    _p1_check_id_prefix("anything", "unknown.md", issues)
    assert issues == []


@pytest.mark.parametrize("prefix,filename", [
    ("scene.", "scene.x.md"),
    ("character.", "character.x.md"),
    ("location.", "location.x.md"),
    ("object.", "object.x.md"),
    ("story.", "story.x.md"),
    ("rule.", "rule.x.md"),
    ("condition.", "condition.x.md"),
    ("arc.", "arc.x.md"),
])
def test_id_prefix_all_types_match(prefix, filename):
    issues = []
    _p1_check_id_prefix(f"{prefix}x", filename, issues)
    assert issues == []


# ─── _p1_check_status ───────────────────────────────────────────────────────

@pytest.mark.parametrize("status", ["active", "draft", "deprecated"])
def test_status_valid_non_stub(status):
    issues = []
    _p1_check_status("scene.x", {"status": status}, issues)
    assert issues == []


def test_status_stub_emits_warn_only():
    issues = []
    _p1_check_status("scene.x", {"status": "stub"}, issues)
    assert any(i.severity == "warn" for i in issues)
    assert all(i.severity != "block" for i in issues)


def test_status_invalid_emits_block():
    # The status enum is enforced through the declared-vocabulary table (BR-S17);
    # _p1_check_status is now only responsible for the stub warn.
    issues = []
    _p1_check_declared_enums("scene.x", "scene", {"status": "invalid-value"}, issues)
    assert any(i.field == "status" and i.severity == "block" for i in issues)


def test_status_absent_no_issue():
    issues = []
    _p1_check_status("scene.x", {}, issues)
    assert issues == []


def test_status_none_no_issue():
    issues = []
    _p1_check_status("scene.x", {"status": None}, issues)
    assert issues == []


# ─── _p1_check_pass_threshold ───────────────────────────────────────────────

@pytest.mark.parametrize("val", [0.0, 0.5, 0.85, 1.0])
def test_pass_threshold_valid_range(val):
    issues = []
    _p1_check_pass_threshold("scene.x", {"pass_threshold": val}, issues)
    assert issues == []


def test_pass_threshold_above_one_blocks():
    issues = []
    _p1_check_pass_threshold("scene.x", {"pass_threshold": 1.5}, issues)
    assert len(issues) == 1
    assert issues[0].severity == "block"


def test_pass_threshold_negative_blocks():
    issues = []
    _p1_check_pass_threshold("scene.x", {"pass_threshold": -0.1}, issues)
    assert len(issues) == 1


def test_pass_threshold_non_numeric_string_blocks():
    issues = []
    _p1_check_pass_threshold("scene.x", {"pass_threshold": "high"}, issues)
    assert len(issues) == 1


def test_pass_threshold_absent_no_issue():
    issues = []
    _p1_check_pass_threshold("scene.x", {}, issues)
    assert issues == []


# ─── _p1_check_required_fields ──────────────────────────────────────────────

def test_required_fields_scene_all_present():
    issues = []
    h = {"version": "1.7", "owned_by": "team-x",
         "primary_character": "character.x", "location": "location.y",
         "object": "object.z", "status": "active"}
    _p1_check_required_fields("scene.x", "scene", h, issues)
    assert issues == []


def test_required_field_scene_missing_primary_character():
    issues = []
    h = {"location": "location.y", "object": "object.z", "status": "active"}
    _p1_check_required_fields("scene.x", "scene", h, issues)
    assert any(i.field == "primary_character" and i.severity == "block" for i in issues)


def test_required_field_scene_missing_location():
    issues = []
    h = {"primary_character": "character.x", "object": "object.z", "status": "active"}
    _p1_check_required_fields("scene.x", "scene", h, issues)
    assert any(i.field == "location" and i.severity == "block" for i in issues)


def test_required_fields_rule_missing_category_and_assertion():
    issues = []
    _p1_check_required_fields("rule.x", "rule", {"status": "active"}, issues)
    assert any(i.field == "category" for i in issues)
    assert any(i.field == "assertion" for i in issues)


def test_required_fields_unknown_type_no_issue():
    issues = []
    _p1_check_required_fields("unknown.x", "unknown", {}, issues)
    assert issues == []


def test_required_fields_universe_genre():
    issues = []
    _p1_check_required_fields("universe.x", "universe", {"status": "active"}, issues)
    assert any(i.field == "genre" for i in issues)


# ─── _p1_check_declared_enums (BR-S17) ──────────────────────────────────────
#
# One table-driven check replaces the per-field enum helpers. The rule enum, universe
# role, scene_type and coverage_role cases below are the behaviour the retired helpers
# used to provide, and must not regress. The prominence / outcome_type / story_type cases
# are the gap BR-S17 closed: each declared a vocabulary that nothing enforced.

def test_rule_enums_valid():
    issues = []
    _p1_check_declared_enums(
        "rule.x", "rule", {"category": "performance", "review_frequency": "monthly"}, issues)
    assert issues == []


def test_rule_category_invalid_blocks():
    issues = []
    _p1_check_declared_enums("rule.x", "rule", {"category": "not-a-category"}, issues)
    assert any(i.field == "category" and i.severity == "block" for i in issues)


def test_review_frequency_invalid_blocks():
    issues = []
    _p1_check_declared_enums(
        "rule.x", "rule", {"category": "performance", "review_frequency": "never"}, issues)
    assert any(i.field == "review_frequency" and i.severity == "block" for i in issues)


def test_rule_enums_absent_no_issue():
    issues = []
    _p1_check_declared_enums("rule.x", "rule", {}, issues)
    assert issues == []


@pytest.mark.parametrize("cat", [
    "performance", "security", "accessibility", "reliability",
    "scalability", "privacy", "physics",
])
def test_all_valid_rule_categories(cat):
    issues = []
    _p1_check_declared_enums("rule.x", "rule", {"category": cat}, issues)
    assert all(i.field != "category" for i in issues)


def test_rule_enum_not_applied_to_other_node_types():
    """A scene with a `category` field is not subject to the rule vocabulary."""
    issues = []
    _p1_check_declared_enums("scene.x", "scene", {"category": "not-a-category"}, issues)
    assert issues == []


@pytest.mark.parametrize("value", ["minor", "moderate", "major"])
def test_prominence_valid(value):
    issues = []
    _p1_check_declared_enums("scene.x", "scene", {"prominence": value}, issues)
    assert issues == []


def test_prominence_invalid_blocks():
    """`high` is from the parallel low/medium/high vocabulary — the real-world value."""
    issues = []
    _p1_check_declared_enums("scene.x", "scene", {"prominence": "high"}, issues)
    assert any(i.field == "prominence" and i.severity == "block" for i in issues)


@pytest.mark.parametrize("value", ["signal", "explanation", "state-change", "verification"])
def test_outcome_type_valid(value):
    issues = []
    header = {"world_change": [{"id": "o", "outcome_type": value}]}
    _p1_check_declared_enums("scene.x", "scene", header, issues)
    assert issues == []


def test_outcome_type_invalid_blocks_and_names_the_offending_index():
    """An invented synonym for `signal` must be reported against its own outcome.

    Reporting `world_change[].outcome_type` would tell the author something in the list
    is wrong; reporting `world_change[1].outcome_type` tells them which.
    """
    issues = []
    header = {"world_change": [
        {"id": "ok", "outcome_type": "signal"},
        {"id": "bad", "outcome_type": "information-disclosed"},
    ]}
    _p1_check_declared_enums("scene.x", "scene", header, issues)
    assert len(issues) == 1
    assert issues[0].field == "world_change[1].outcome_type"
    assert issues[0].severity == "block"


def test_outcome_without_outcome_type_is_not_flagged():
    """outcome_type is optional; absence excludes the outcome from signal-reaction checks."""
    issues = []
    header = {"world_change": [{"id": "o", "description": "something happened"}]}
    _p1_check_declared_enums("scene.x", "scene", header, issues)
    assert issues == []


@pytest.mark.parametrize("value", [
    "onboarding", "core-journey", "recovery", "adversarial",
    "migration", "accessibility", "side-quest",
])
def test_story_type_valid(value):
    issues = []
    _p1_check_declared_enums("story.x", "story", {"story_type": value}, issues)
    assert issues == []


def test_story_type_unregistered_blocks():
    issues = []
    _p1_check_declared_enums("story.x", "story", {"story_type": "exploratory"}, issues)
    assert any(i.field == "story_type" and i.severity == "block" for i in issues)


def test_story_type_absent_no_issue():
    """Absence is authoring guidance (it skips INVEST); invention is a block."""
    issues = []
    _p1_check_declared_enums("story.x", "story", {}, issues)
    assert issues == []


def test_scene_type_unregistered_blocks():
    issues = []
    _p1_check_declared_enums("scene.x", "scene", {"scene_type": "not-a-real-type"}, issues)
    assert any(i.field == "scene_type" and i.severity == "block" for i in issues)


def test_scene_type_list_form_checks_every_element():
    """scene_type may be a compound list; each element is checked."""
    issues = []
    header = {"scene_type": ["resolution", "not-a-real-type"]}
    _p1_check_declared_enums("scene.x", "scene", header, issues)
    assert len(issues) == 1
    assert issues[0].field == "scene_type"


def test_coverage_role_invalid_blocks():
    issues = []
    _p1_check_declared_enums("scene.x", "scene", {"coverage_role": "sunny-path"}, issues)
    assert any(i.field == "coverage_role" and i.severity == "block" for i in issues)


def test_unresolvable_registry_skips_rather_than_failing_every_node():
    """An unreadable schema must not manufacture a block on every node in a universe."""
    issues = []
    with patch("nsm._pass1._get_enum_values", return_value=frozenset()):
        _p1_check_declared_enums("scene.x", "scene", {"prominence": "high"}, issues)
    assert issues == []


# ─── _p1_check_universe_genre ───────────────────────────────────────────────

def test_universe_genre_valid():
    issues = []
    with patch("nsm._pass1._load_genre_profiles", return_value={"product-spec": {}}):
        _p1_check_universe_genre("universe.x", {"genre": "product-spec"}, issues)
    assert issues == []


def test_universe_genre_invalid_blocks():
    issues = []
    with patch("nsm._pass1._load_genre_profiles", return_value={"product-spec": {}}):
        _p1_check_universe_genre("universe.x", {"genre": "unknown-genre"}, issues)
    assert any(i.field == "genre" and i.severity == "block" for i in issues)


def test_universe_genre_absent_no_issue():
    issues = []
    with patch("nsm._pass1._load_genre_profiles", return_value={"product-spec": {}}):
        _p1_check_universe_genre("universe.x", {}, issues)
    assert issues == []


def test_universe_genre_no_registry_skips():
    issues = []
    with patch("nsm._pass1._load_genre_profiles", return_value=None):
        _p1_check_universe_genre("universe.x", {"genre": "anything"}, issues)
    assert issues == []


# ─── universe_role, via the declared-vocabulary table (BR-S6, enforced by BR-S17) ──

def test_universe_role_standard_valid():
    issues = []
    _p1_check_declared_enums("universe.x", "universe", {"universe_role": "standard"}, issues)
    assert issues == []


def test_universe_role_test_fixture_valid():
    issues = []
    _p1_check_declared_enums("universe.x", "universe", {"universe_role": "test-fixture"}, issues)
    assert issues == []


def test_universe_role_self_model_valid():
    issues = []
    _p1_check_declared_enums("universe.x", "universe", {"universe_role": "self-model"}, issues)
    assert issues == []


def test_universe_role_invalid_blocks():
    issues = []
    _p1_check_declared_enums("universe.x", "universe", {"universe_role": "warp-drive"}, issues)
    assert any(i.field == "universe_role" and i.severity == "block" for i in issues)


def test_universe_role_invalid_reason_names_allowed_set():
    issues = []
    _p1_check_declared_enums("universe.x", "universe", {"universe_role": "golden"}, issues)
    assert issues[0].severity == "block"
    assert "self-model" in issues[0].reason
    assert "standard" in issues[0].reason
    assert "test-fixture" in issues[0].reason


def test_universe_role_absent_no_issue():
    issues = []
    _p1_check_declared_enums("universe.x", "universe", {}, issues)
    assert issues == []


# ─── run_pass1 integration ──────────────────────────────────────────────────

@pytest.mark.scene("scene.pass1-passed", asserts=["scene.pass1-passed/o1"],
                   kind="happy-path",
                   nfr_checks=["rule.determinism-boundary", "rule.scene-as-fixture"])
def test_run_pass1_clean_scene():
    nodes = {
        "scene.foo": _make_node("scene.foo", "scene", {
            "id": "scene.foo", "type": "scene", "version": "1.0", "owned_by": "team-x",
            "status": "active",
            "primary_character": "character.x", "location": "location.y", "object": "object.z",
        }, "scene.foo.md"),
    }
    issues = run_pass1(nodes)
    assert all(i.severity != "block" for i in issues)


def test_run_pass1_wrong_prefix_and_missing_field():
    nodes = {
        "character.foo": _make_node("character.foo", "scene", {
            "id": "character.foo", "type": "scene", "status": "active",
            "location": "location.y", "object": "object.z",
        }, "scene.foo.md"),
    }
    issues = run_pass1(nodes)
    block_fields = {i.field for i in issues if i.severity == "block"}
    assert "id" in block_fields
    assert "primary_character" in block_fields


def test_run_pass1_stub_node_warns():
    nodes = {
        "scene.stub": _make_node("scene.stub", "scene", {
            "id": "scene.stub", "type": "scene", "version": "1.0", "owned_by": "team-x",
            "status": "stub",
            "primary_character": "character.x", "location": "location.y", "object": "object.z",
        }, "scene.stub.md"),
    }
    issues = run_pass1(nodes)
    assert any(i.severity == "warn" for i in issues)
    assert all(i.severity != "block" for i in issues)


def test_run_pass1_out_of_range_threshold_blocks():
    nodes = {
        "scene.bad": _make_node("scene.bad", "scene", {
            "id": "scene.bad", "type": "scene", "version": "1.0", "status": "active",
            "primary_character": "character.x", "location": "location.y", "object": "object.z",
            "pass_threshold": 2.0,
        }, "scene.bad.md"),
    }
    issues = run_pass1(nodes)
    assert any(i.field == "pass_threshold" and i.severity == "block" for i in issues)
