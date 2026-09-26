"""Unit tests for nsm/_pass3_narrative.py — narrative theory checks."""
from pathlib import Path
from nsm._graph import UniverseGraph
from nsm._node_io import Issue, NodeFile
from nsm._pass3_narrative import (
    _p3_check_greimas_undeclared_actant_role,
    _p3_check_greimas_opponent_mitigation,
    _p3_check_signal_reaction_symmetry,
    _p3_check_genette_focalization,
    _p3_check_branching_outcomes_required,
)


def _make_node(node_id, node_type="scene", extra=None):
    h = {"id": node_id, "type": node_type, "version": "1.0", "status": "active"}
    if extra:
        h.update(extra)
    return NodeFile(path=Path(f"{node_id}.md"), node_id=node_id,
                    node_type=node_type, header=h, filename=f"{node_id}.md", prose="")


# ─── B1: greimas.undeclared-actant-role ──────────────────────────────────────

def test_b1_rule_with_actant_roles_not_declared_for_story_warns():
    scene = _make_node("scene.a",
                       extra={"connections": {"rules_in_effect": ["rule.x"]}})
    story = _make_node("story.a", node_type="story",
                       extra={"scenes": ["scene.a"]})
    rule = _make_node("rule.x", node_type="rule",
                      extra={"actant_roles": {"story.other": "Donor"}})
    issues = []
    _p3_check_greimas_undeclared_actant_role(
        graph=UniverseGraph.build({"scene.a": scene, "story.a": story, "rule.x": rule}),
        stories={"story.a": story},
        rules={"rule.x": rule},
        issues=issues,
    )
    assert any("greimas.undeclared-actant-role" in i.reason for i in issues)


def test_b1_rule_without_actant_roles_skipped():
    scene = _make_node("scene.a",
                       extra={"connections": {"rules_in_effect": ["rule.x"]}})
    story = _make_node("story.a", node_type="story",
                       extra={"scenes": ["scene.a"]})
    rule = _make_node("rule.x", node_type="rule")
    issues = []
    _p3_check_greimas_undeclared_actant_role(
        graph=UniverseGraph.build({"scene.a": scene, "story.a": story, "rule.x": rule}),
        stories={"story.a": story},
        rules={"rule.x": rule},
        issues=issues,
    )
    assert issues == []


def test_b1_story_declared_in_actant_roles_no_warn():
    scene = _make_node("scene.a",
                       extra={"connections": {"rules_in_effect": ["rule.x"]}})
    story = _make_node("story.a", node_type="story",
                       extra={"scenes": ["scene.a"]})
    rule = _make_node("rule.x", node_type="rule",
                      extra={"actant_roles": {"story.a": "Helper"}})
    issues = []
    _p3_check_greimas_undeclared_actant_role(
        graph=UniverseGraph.build({"scene.a": scene, "story.a": story, "rule.x": rule}),
        stories={"story.a": story},
        rules={"rule.x": rule},
        issues=issues,
    )
    assert issues == []


# ─── B2: greimas.opponent-without-mitigation ─────────────────────────────────

def test_b2_opponent_without_mitigation_warns():
    rule = _make_node("rule.x", node_type="rule",
                      extra={"actant_roles": {"story.a": "Opponent"}})
    issues = []
    _p3_check_greimas_opponent_mitigation({"rule.x": rule}, issues)
    assert any("greimas.opponent-without-mitigation" in i.reason for i in issues)


def test_b2_opponent_with_mitigation_no_warn():
    rule = _make_node("rule.x", node_type="rule",
                      extra={"actant_roles": {"story.a": "Opponent"},
                             "mitigation": "offer alternative path"})
    issues = []
    _p3_check_greimas_opponent_mitigation({"rule.x": rule}, issues)
    assert issues == []


def test_b2_no_actant_roles_skipped():
    rule = _make_node("rule.x", node_type="rule")
    issues = []
    _p3_check_greimas_opponent_mitigation({"rule.x": rule}, issues)
    assert issues == []


# ─── B4: cov.signal-reaction-symmetry ────────────────────────────────────────

def test_b4_signal_without_explanation_warns():
    scene = _make_node("scene.a",
                       extra={"world_change": [{"outcome_type": "signal", "sets": "x"}]})
    story = _make_node("story.a", node_type="story", extra={"scenes": ["scene.a"]})
    issues = []
    _p3_check_signal_reaction_symmetry(
        graph=UniverseGraph.build({"scene.a": scene, "story.a": story}),
        stories={"story.a": story},
        issues=issues,
    )
    assert any("signal-reaction-symmetry" in i.reason for i in issues)


def test_b4_signal_with_explanation_no_warn():
    scene_sig = _make_node("scene.a",
                            extra={"world_change": [{"outcome_type": "signal", "sets": "x"}]})
    scene_exp = _make_node("scene.b",
                            extra={"world_change": [{"outcome_type": "explanation", "sets": "y"}]})
    story = _make_node("story.a", node_type="story",
                       extra={"scenes": ["scene.a", "scene.b"]})
    issues = []
    _p3_check_signal_reaction_symmetry(
        graph=UniverseGraph.build({"scene.a": scene_sig, "scene.b": scene_exp, "story.a": story}),
        stories={"story.a": story},
        issues=issues,
    )
    assert not any("signal-reaction-symmetry" in i.reason for i in issues)


# ─── B5: genette.focalization-violation ──────────────────────────────────────

def test_b5_precondition_references_unexposed_outcome_warns():
    obj = _make_node("object.foo", node_type="object",
                     extra={"exposes": ["outcome-a"]})
    scene = _make_node("scene.a", extra={
        "preconditions": [{
            "source": "object.foo",
            "outcome": "outcome-b",
            "state": "active",
        }]
    })
    issues = []
    _p3_check_genette_focalization(
        graph=UniverseGraph.build({"object.foo": obj, "scene.a": scene}),
        scenes={"scene.a": scene},
        issues=issues,
    )
    assert any("genette.focalization-violation" in i.reason for i in issues)


def test_b5_precondition_references_exposed_outcome_no_warn():
    obj = _make_node("object.foo", node_type="object",
                     extra={"exposes": ["outcome-a"]})
    scene = _make_node("scene.a", extra={
        "preconditions": [{
            "source": "object.foo",
            "outcome": "outcome-a",
            "state": "active",
        }]
    })
    issues = []
    _p3_check_genette_focalization(
        graph=UniverseGraph.build({"object.foo": obj, "scene.a": scene}),
        scenes={"scene.a": scene},
        issues=issues,
    )
    assert not any("genette.focalization-violation" in i.reason for i in issues)


# ─── B6: branching.outcomes-required ─────────────────────────────────────────

def test_b6_fork_without_two_world_change_outcomes_triggers():
    scene = _make_node("scene.a", extra={
        "connections": {"leads_to": ["scene.b", "scene.c"]},
        "world_change": [{"sets": "x.y", "value": True}]
    })
    scene_b = _make_node("scene.b")
    scene_c = _make_node("scene.c")
    issues = []
    _p3_check_branching_outcomes_required(
        graph=UniverseGraph.build(
            {"scene.a": scene, "scene.b": scene_b, "scene.c": scene_c}
        ),
        scenes={"scene.a": scene},
        override="warn",
        issues=issues,
    )
    assert any("branching.outcomes-required" in i.reason for i in issues)


def test_b6_fork_with_two_outcomes_no_issue():
    scene = _make_node("scene.a", extra={
        "connections": {"leads_to": ["scene.b", "scene.c"]},
        "world_change": [
            {"sets": "x.y", "value": True},
            {"sets": "x.z", "value": False},
        ]
    })
    scene_b = _make_node("scene.b")
    scene_c = _make_node("scene.c")
    issues = []
    _p3_check_branching_outcomes_required(
        graph=UniverseGraph.build(
            {"scene.a": scene, "scene.b": scene_b, "scene.c": scene_c}
        ),
        scenes={"scene.a": scene},
        override="warn",
        issues=issues,
    )
    assert not any("branching.outcomes-required" in i.reason for i in issues)


def test_b6_genre_suppressed_no_issue():
    scene = _make_node("scene.a", extra={
        "connections": {"leads_to": ["scene.b", "scene.c"]},
        "world_change": [{"sets": "x.y", "value": True}]
    })
    issues = []
    _p3_check_branching_outcomes_required(
        graph=UniverseGraph.build({"scene.a": scene}),
        scenes={"scene.a": scene},
        override=None,
        issues=issues,
    )
    assert issues == []
