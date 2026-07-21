"""Unit tests for nsm/_pass3_propp.py — Proppian narrative structure checks."""
from pathlib import Path
from nsm._graph import UniverseGraph
from nsm._node_io import Issue, NodeFile
from nsm._pass3_propp import (
    _p3_check_propp_sequence,
    _p3_check_propp_location_transition,
    _p3_check_propp_acquisition_outcome,
)


def _make_node(node_id, node_type="story", extra=None):
    h = {"id": node_id, "type": node_type, "version": "1.0", "status": "active"}
    if extra:
        h.update(extra)
    return NodeFile(path=Path(f"{node_id}.md"), node_id=node_id,
                    node_type=node_type, header=h, filename=f"{node_id}.md", prose="")


# ─── B3: propp.sequence-violation ────────────────────────────────────────────

def test_propp_sequence_genre_suppressed_no_issues():
    s = _make_node("story.a", extra={"story_type": "core-journey",
                                      "connections": {"follows_from": ["story.prev"]}})
    prev = _make_node("story.prev", extra={"story_type": "onboarding"})
    issues = []
    _p3_check_propp_sequence({"story.a": s, "story.prev": prev},
                              override_propp=None, issues=issues)
    assert issues == []


def test_propp_sequence_violation_detected():
    # recovery (ordinal 4) follows_from core-journey (ordinal 3) — valid
    # BUT onboarding (ordinal 1) follows_from core-journey (ordinal 3) — violation
    core = _make_node("story.core", extra={"story_type": "core-journey"})
    onboarding = _make_node("story.onboarding",
                             extra={"story_type": "onboarding",
                                    "connections": {"follows_from": ["story.core"]}})
    issues = []
    _p3_check_propp_sequence(
        {"story.core": core, "story.onboarding": onboarding},
        override_propp="warn", issues=issues
    )
    assert any(i.node_id == "story.onboarding" for i in issues)


def test_propp_sequence_valid_order_no_issue():
    onboarding = _make_node("story.onboarding", extra={"story_type": "onboarding"})
    core = _make_node("story.core",
                      extra={"story_type": "core-journey",
                             "connections": {"follows_from": ["story.onboarding"]}})
    issues = []
    _p3_check_propp_sequence(
        {"story.onboarding": onboarding, "story.core": core},
        override_propp="warn", issues=issues
    )
    assert issues == []


def test_propp_sequence_no_story_type_skipped():
    s = _make_node("story.a", extra={"connections": {"follows_from": ["story.b"]}})
    b = _make_node("story.b", extra={"story_type": "core-journey"})
    issues = []
    _p3_check_propp_sequence({"story.a": s, "story.b": b},
                              override_propp="warn", issues=issues)
    assert issues == []


# ─── B3b: propp.location-transition-violation ────────────────────────────────

def test_propp_location_transition_genre_suppressed():
    issues = []
    _p3_check_propp_location_transition({}, {}, override=None, issues=issues)
    assert issues == []


# ─── B3c: propp.acquisition-outcome-required ─────────────────────────────────

def test_propp_acquisition_no_signal_outcome_warns():
    scene = _make_node("scene.core", node_type="scene",
                       extra={"expected_outcomes": [{"outcome": "user can log in"}]})
    story = _make_node("story.core",
                        extra={"story_type": "core-journey",
                               "scenes": ["scene.core"]})
    issues = []
    _p3_check_propp_acquisition_outcome(
        graph=UniverseGraph.build({"scene.core": scene, "story.core": story}),
        stories={"story.core": story},
        override="warn", issues=issues
    )
    assert any(i.node_id == "story.core" for i in issues)


def test_propp_acquisition_genre_suppressed():
    story = _make_node("story.core", extra={"story_type": "core-journey", "scenes": []})
    issues = []
    _p3_check_propp_acquisition_outcome(
        graph=UniverseGraph.build({"story.core": story}),
        stories={"story.core": story},
        override=None, issues=issues
    )
    assert issues == []
