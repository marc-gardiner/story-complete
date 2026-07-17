"""Unit tests for nsm/_pass3_invest.py — INVEST gate checks."""
from pathlib import Path
from nsm._node_io import Issue, NodeFile
from nsm._pass3_invest import _p3_check_invest


def _make_node(node_id, node_type="scene", extra=None):
    h = {"id": node_id, "type": node_type, "version": "1.0", "status": "active"}
    if extra:
        h.update(extra)
    return NodeFile(path=Path(f"{node_id}.md"), node_id=node_id,
                    node_type=node_type, header=h, filename=f"{node_id}.md", prose="")


def _story(story_id, extra=None):
    h = {"id": story_id, "type": "story", "story_type": "core-journey",
         "version": "1.0", "status": "active"}
    if extra:
        h.update(extra)
    return NodeFile(path=Path(f"{story_id}.md"), node_id=story_id,
                    node_type="story", header=h, filename=f"{story_id}.md", prose="")


def _run(story, scenes=None, override_adversarial="warn", override_invest_i="warn", genre=""):
    nodes = dict(scenes or {})
    nodes[story.node_id] = story
    issues = []
    _p3_check_invest(nodes, {story.node_id: story},
                     override_adversarial=override_adversarial,
                     issues=issues,
                     override_invest_i=override_invest_i,
                     genre=genre)
    return issues


# ─── gate: no story_type → skipped ───────────────────────────────────────────

def test_no_story_type_skipped():
    s = _story("story.a", extra={"story_type": None})
    del s.header["story_type"]
    issues = _run(s)
    assert issues == []


# ─── INVEST I: follows_from dependency ────────────────────────────────────────

def test_invest_i_follows_from_warns():
    s = _story("story.a", extra={
        "scenes": ["scene.hp"],
        "connections": {"follows_from": ["story.prev"]},
        "world_effects": ["state.set"]
    })
    hp = _make_node("scene.hp", extra={"scene_type": ["happy-path"]})
    issues = _run(s, scenes={"scene.hp": hp})
    assert any("INVEST I" in i.reason for i in issues)


def test_invest_i_suppressed_when_override_none():
    s = _story("story.a", extra={
        "scenes": ["scene.hp"],
        "connections": {"follows_from": ["story.prev"]},
        "world_effects": ["state.set"]
    })
    hp = _make_node("scene.hp", extra={"scene_type": ["happy-path"]})
    issues = _run(s, scenes={"scene.hp": hp}, override_invest_i=None)
    invest_i = [i for i in issues if "INVEST I" in i.reason]
    assert invest_i == []


# ─── INVEST V: no happy-path scene ───────────────────────────────────────────

def test_invest_v_no_happy_path_warns():
    s = _story("story.a", extra={"scenes": ["scene.adv"], "world_effects": ["x"]})
    adv = _make_node("scene.adv", extra={"scene_type": ["adversarial"]})
    issues = _run(s, scenes={"scene.adv": adv})
    assert any("INVEST V" in i.reason for i in issues)


def test_invest_v_happy_path_present_no_warn():
    s = _story("story.a", extra={"scenes": ["scene.hp"], "world_effects": ["x"]})
    hp = _make_node("scene.hp", extra={"scene_type": ["happy-path"]})
    issues = _run(s, scenes={"scene.hp": hp}, override_adversarial=None)
    assert not any("INVEST V" in i.reason for i in issues)


# ─── INVEST E: empty scenes ───────────────────────────────────────────────────

def test_invest_e_empty_scenes_blocks():
    s = _story("story.a", extra={"scenes": [], "world_effects": ["x"]})
    issues = _run(s)
    assert any(i.severity == "block" and "INVEST E" in i.reason for i in issues)


# ─── INVEST E: world_effects empty ───────────────────────────────────────────

def test_invest_e_empty_world_effects_warns():
    s = _story("story.a", extra={"scenes": ["scene.hp"], "world_effects": []})
    hp = _make_node("scene.hp", extra={"scene_type": ["happy-path"]})
    issues = _run(s, scenes={"scene.hp": hp})
    assert any("world_effects" in i.field and "INVEST E" in i.reason for i in issues)


# ─── INVEST S: > 7 scenes ─────────────────────────────────────────────────────

def test_invest_s_more_than_7_scenes_warns():
    scene_ids = [f"scene.s{i}" for i in range(8)]
    scenes = {sid: _make_node(sid, extra={"scene_type": ["happy-path"]})
              for sid in scene_ids}
    scenes["scene.s0"].header["scene_type"] = ["happy-path"]
    scenes["scene.s1"].header["scene_type"] = ["adversarial"]
    s = _story("story.a", extra={"scenes": scene_ids, "world_effects": ["x"]})
    issues = _run(s, scenes=scenes)
    assert any("INVEST S" in i.reason for i in issues)


# ─── INVEST T: no adversarial scene ──────────────────────────────────────────

def test_invest_t_no_adversarial_warns():
    s = _story("story.a", extra={"scenes": ["scene.hp"], "world_effects": ["x"]})
    hp = _make_node("scene.hp", extra={"scene_type": ["happy-path"]})
    issues = _run(s, scenes={"scene.hp": hp})
    assert any("INVEST T" in i.reason for i in issues)


def test_invest_t_adversarial_present_no_warn():
    s = _story("story.a", extra={"scenes": ["scene.hp", "scene.adv"],
                                  "world_effects": ["x"]})
    hp = _make_node("scene.hp", extra={"scene_type": ["happy-path"]})
    adv = _make_node("scene.adv", extra={"scene_type": ["adversarial"]})
    issues = _run(s, scenes={"scene.hp": hp, "scene.adv": adv})
    assert not any("INVEST T" in i.reason for i in issues)
