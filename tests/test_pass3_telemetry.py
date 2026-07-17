"""Unit tests for nsm/_pass3_telemetry.py — instrumentation registry checks."""
from pathlib import Path
from unittest.mock import patch
from nsm._node_io import Issue, NodeFile
from nsm._pass3_telemetry import _p3_check_telemetry


def _make_node(node_id, node_type="scene", extra=None):
    h = {"id": node_id, "type": node_type, "version": "1.0", "status": "active"}
    if extra:
        h.update(extra)
    return NodeFile(path=Path(f"{node_id}.md"), node_id=node_id,
                    node_type=node_type, header=h, filename=f"{node_id}.md", prose="")


def _run(scenes=None, stories=None, registry=None):
    scenes = scenes or {}
    stories = stories or {}
    all_nodes = {**scenes, **stories}
    issues = []
    with patch("nsm._pass3_telemetry._load_instrumentation_registry",
               return_value=registry if registry is not None else {}):
        _p3_check_telemetry(all_nodes, scenes, stories, issues)
    return issues


# ─── registry absent suppresses all checks ───────────────────────────────────

def test_empty_registry_suppresses_all():
    scene = _make_node("scene.a", extra={
        "expected_outcomes": [{"telemetry": {"event": "any.event"}, "severity": "blocking"}]
    })
    issues = _run(scenes={"scene.a": scene}, registry={})
    assert issues == []


# ─── T1: unregistered telemetry event ────────────────────────────────────────

def test_t1_unregistered_event_warns():
    scene = _make_node("scene.a", extra={
        "expected_outcomes": [{"telemetry": {"event": "unknown.event"}}]
    })
    issues = _run(scenes={"scene.a": scene}, registry={"known.event": {}})
    assert any(i.severity == "warn" and "unknown.event" in i.reason for i in issues)


def test_t1_registered_event_no_warn():
    scene = _make_node("scene.a", extra={
        "expected_outcomes": [{"telemetry": {"event": "known.event"}}]
    })
    issues = _run(scenes={"scene.a": scene}, registry={"known.event": {}})
    t1_issues = [i for i in issues if "unknown" in i.reason.lower()]
    assert t1_issues == []


# ─── T2: success_criteria with unregistered event ────────────────────────────

def test_t2_unregistered_success_event_warns():
    story = _make_node("story.a", node_type="story", extra={
        "success_criteria": [{"measurement": "telemetry", "event": "bad.event"}]
    })
    issues = _run(stories={"story.a": story}, registry={"good.event": {}})
    assert any(i.severity == "warn" and "bad.event" in i.reason for i in issues)


def test_t2_non_telemetry_criteria_skipped():
    story = _make_node("story.a", node_type="story", extra={
        "success_criteria": [{"measurement": "manual", "event": "no.event"}]
    })
    issues = _run(stories={"story.a": story}, registry={"other": {}})
    assert issues == []


# ─── T3: blocking outcome without telemetry ───────────────────────────────────

def test_t3_blocking_outcome_without_telemetry_warns():
    scene = _make_node("scene.a", extra={
        "expected_outcomes": [{"severity": "blocking", "outcome": "something happens"}]
    })
    issues = _run(scenes={"scene.a": scene}, registry={"x": {}})
    assert any(i.severity == "warn" and "no telemetry" in i.reason for i in issues)


def test_t3_blocking_outcome_with_telemetry_no_warn():
    scene = _make_node("scene.a", extra={
        "expected_outcomes": [{
            "severity": "blocking",
            "outcome": "ok",
            "telemetry": {"event": "x"}
        }]
    })
    issues = _run(scenes={"scene.a": scene}, registry={"x": {}})
    t3_issues = [i for i in issues if "no telemetry" in i.reason]
    assert t3_issues == []


# ─── T4: coverage summary emitted ────────────────────────────────────────────

def test_t4_coverage_inform_emitted_when_blocking_outcomes_present():
    scene = _make_node("scene.a", extra={
        "expected_outcomes": [{"severity": "blocking", "outcome": "x",
                               "telemetry": {"event": "e"}}]
    })
    issues = _run(scenes={"scene.a": scene}, registry={"e": {}})
    assert any(i.severity == "inform" and "telemetry coverage" in i.reason for i in issues)


def test_t4_no_blocking_outcomes_no_inform():
    scene = _make_node("scene.a", extra={
        "expected_outcomes": [{"severity": "warn", "outcome": "x"}]
    })
    issues = _run(scenes={"scene.a": scene}, registry={"x": {}})
    assert not any("telemetry coverage" in i.reason for i in issues)
