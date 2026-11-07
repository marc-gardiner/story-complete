"""Unit tests for nsm/_pass3_spidr.py — SPIDR decomposition gate checks."""
from pathlib import Path
from nsm._graph import UniverseGraph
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
    # The real graph, not a dict: the P check reads leads_to through graph.targets,
    # which also counts the follows_from of scenes pointing back (BUG-C15).
    _p3_check_spidr(UniverseGraph.build(all_nodes), {story.node_id: story}, issues)
    return issues


def _dims(issues):
    """The rule_ids the check emitted, for asserting which dimension fired."""
    return {i.rule_id for i in issues}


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


# ─── P dimension: Paths — a scene leading to 2+ scenes (Cohn) ──────────────────

def test_p_dimension_fork_informs():
    fork = _make_node("scene.fork", extra={
        "connections": {"leads_to": ["scene.a", "scene.b"]}})
    a, b = _make_node("scene.a"), _make_node("scene.b")
    s = _story_with_scenes("story.s", ["scene.fork", "scene.a", "scene.b"])
    issues = _run(s, {"scene.fork": fork, "scene.a": a, "scene.b": b})
    assert "spidr.p-multiple-paths" in _dims(issues)
    assert any(i.node_id == "story.s" and "(P)" in i.reason for i in issues)


def test_p_dimension_one_path_does_not_fire():
    step = _make_node("scene.step", extra={"connections": {"leads_to": ["scene.a"]}})
    a = _make_node("scene.a")
    s = _story_with_scenes("story.s", ["scene.step", "scene.a"])
    issues = _run(s, {"scene.step": step, "scene.a": a})
    assert "spidr.p-multiple-paths" not in _dims(issues)


def test_p_dimension_counts_follows_from_pointing_back():
    # The fork is declared only from the other end: two scenes follow from it.
    fork = _make_node("scene.fork")
    a = _make_node("scene.a", extra={"connections": {"follows_from": ["scene.fork"]}})
    b = _make_node("scene.b", extra={"connections": {"follows_from": ["scene.fork"]}})
    s = _story_with_scenes("story.s", ["scene.fork", "scene.a", "scene.b"])
    issues = _run(s, {"scene.fork": fork, "scene.a": a, "scene.b": b})
    assert any(i.rule_id == "spidr.p-multiple-paths" and i.node_id == "scene.fork"
               for i in issues)


def test_p_dimension_ignores_a_retired_path():
    fork = _make_node("scene.fork", extra={
        "connections": {"leads_to": ["scene.a", "scene.gone"]}})
    a = _make_node("scene.a")
    gone = _make_node("scene.gone", extra={"status": "deprecated"})
    s = _story_with_scenes("story.s", ["scene.fork", "scene.a", "scene.gone"])
    issues = _run(s, {"scene.fork": fork, "scene.a": a, "scene.gone": gone})
    assert "spidr.p-multiple-paths" not in _dims(issues)


def test_p_dimension_ignores_a_branch_into_another_story():
    # scene.b belongs to another story: that path is already split off.
    fork = _make_node("scene.fork", extra={
        "connections": {"leads_to": ["scene.a", "scene.b"]}})
    a, b = _make_node("scene.a"), _make_node("scene.b")
    s = _story_with_scenes("story.s", ["scene.fork", "scene.a"])
    issues = _run(s, {"scene.fork": fork, "scene.a": a, "scene.b": b})
    assert "spidr.p-multiple-paths" not in _dims(issues)


# ─── R dimension: a quantitative rule (P before SPIDR gate spec 2.0) ─────────────────

def test_quantitative_rule_counts_as_r_not_p():
    rule = _make_node("rule.fast", node_type="rule",
                      extra={"escalation_threshold": 500})
    scene = _make_node("scene.a", extra={
        "connections": {"rules_in_effect": ["rule.fast"]}})
    s = _story_with_scenes("story.s", ["scene.a"])
    issues = _run(s, {"scene.a": scene}, extra_nodes={"rule.fast": rule})
    assert "spidr.r-quantitative-rule" in _dims(issues)
    assert any(i.node_id == "story.s" and "1 SPIDR dimension (R)" in i.reason
               for i in issues)


def test_quantitative_rule_and_many_rules_are_one_dimension():
    rules = {f"rule.{n}": _make_node(f"rule.{n}", node_type="rule") for n in "abc"}
    rules["rule.a"].header["escalation_threshold"] = 5
    scene = _make_node("scene.a", extra={
        "connections": {"rules_in_effect": ["rule.a", "rule.b", "rule.c"]}})
    s = _story_with_scenes("story.s", ["scene.a"])
    issues = _run(s, {"scene.a": scene}, extra_nodes=rules)
    assert {"spidr.r-multi-rule", "spidr.r-quantitative-rule"} <= _dims(issues)
    assert any(i.node_id == "story.s" and "1 SPIDR dimension (R)" in i.reason
               for i in issues)


# ─── I dimension: object with depends_on ─────────────────────────────────────

def test_i_dimension_object_with_depends_on_informs():
    obj = _make_node("object.foo", node_type="object",
                     extra={"connections": {"depends_on": ["object.dep"]}})
    scene = _make_node("scene.a", extra={"object": "object.foo"})
    s = _story_with_scenes("story.a", ["scene.a"])
    issues = _run(s, {"scene.a": scene}, extra_nodes={"object.foo": obj})
    assert any("I dimension" in i.reason for i in issues)
