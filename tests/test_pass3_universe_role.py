"""Unit tests for nsm/_pass3_universe_role.py."""
from pathlib import Path
from nsm._node_io import Issue, NodeFile
from nsm._pass3_universe_role import _p3_check_universe_role_contract


def _make_node(node_id, node_type="scene", extra=None):
    h = {"id": node_id, "type": node_type, "version": "1.0", "status": "active"}
    if extra:
        h.update(extra)
    return NodeFile(path=Path(f"{node_id}.md"), node_id=node_id,
                    node_type=node_type, header=h, filename=f"{node_id}.md", prose="")


def _universe_nodes(uid="universe.test"):
    return {uid: _make_node(uid, node_type="universe")}


def test_standard_universe_no_output():
    issues = []
    _p3_check_universe_role_contract("", _universe_nodes(), issues)
    assert issues == []


def test_self_model_emits_inform():
    issues = []
    _p3_check_universe_role_contract("self-model", _universe_nodes("universe.test"), issues)
    assert len(issues) == 1
    assert issues[0].severity == "inform"
    assert "self-model" in issues[0].reason


def test_test_fixture_emits_inform():
    issues = []
    _p3_check_universe_role_contract("test-fixture", _universe_nodes("universe.test"), issues)
    assert len(issues) == 1
    assert issues[0].severity == "inform"
    assert "test-fixture" in issues[0].reason


def test_no_universe_node_no_output():
    issues = []
    nodes = {"scene.a": _make_node("scene.a", node_type="scene")}
    _p3_check_universe_role_contract("self-model", nodes, issues)
    assert issues == []


def test_empty_role_no_output():
    issues = []
    _p3_check_universe_role_contract("", _universe_nodes(), issues)
    assert issues == []
