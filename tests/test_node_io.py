"""Unit tests for nsm/_node_io.py — NodeFile dataclass and markdown node parser."""
import json
import textwrap
from pathlib import Path

import pytest

from _node_io import Issue, NodeFile, parse_node, load_nodes


# ─── Issue ────────────────────────────────────────────────────────────────────

def test_issue_fields():
    i = Issue(node_id="scene.foo", pass_num=2, field="id", severity="block", reason="missing")
    assert i.node_id == "scene.foo"
    assert i.pass_num == 2
    assert i.field == "id"
    assert i.severity == "block"
    assert i.reason == "missing"


# ─── parse_node ───────────────────────────────────────────────────────────────

def _write_md(tmp_path: Path, name: str, content: str) -> Path:
    p = tmp_path / name
    p.write_text(content, encoding="utf-8")
    return p


def test_parse_node_well_formed(tmp_path):
    header = {"id": "scene.test", "type": "scene", "version": "1.0", "status": "active"}
    content = f"```json\n{json.dumps(header)}\n```\n\n# Scene: Test\n\nProse body here."
    p = _write_md(tmp_path, "scene.test.md", content)
    node = parse_node(p)
    assert node is not None
    assert node.node_id == "scene.test"
    assert node.node_type == "scene"
    assert node.header == header
    assert node.filename == "scene.test.md"
    assert "Prose body here." in node.prose


def test_parse_node_extracts_prose_after_fence(tmp_path):
    header = {"id": "character.ada", "type": "character", "version": "1.0", "status": "active"}
    prose = "# Character: Ada\n\nShe is resilient."
    content = f"```json\n{json.dumps(header)}\n```\n\n{prose}"
    p = _write_md(tmp_path, "character.ada.md", content)
    node = parse_node(p)
    assert node is not None
    assert node.prose.strip() == prose.strip()


def test_parse_node_no_json_block_returns_none(tmp_path):
    p = _write_md(tmp_path, "scene.bad.md", "# No JSON block here\n\nJust prose.")
    assert parse_node(p) is None


def test_parse_node_malformed_json_returns_none(tmp_path):
    p = _write_md(tmp_path, "scene.bad.md", "```json\n{not valid json\n```\n")
    assert parse_node(p) is None


def test_parse_node_non_dict_json_returns_none(tmp_path):
    p = _write_md(tmp_path, "scene.bad.md", "```json\n[1, 2, 3]\n```\n")
    assert parse_node(p) is None


def test_parse_node_missing_file_returns_none(tmp_path):
    assert parse_node(tmp_path / "nonexistent.md") is None


def test_parse_node_empty_id_still_parses(tmp_path):
    header = {"id": "", "type": "scene", "version": "1.0", "status": "active"}
    content = f"```json\n{json.dumps(header)}\n```\n"
    p = _write_md(tmp_path, "scene.empty-id.md", content)
    node = parse_node(p)
    assert node is not None
    assert node.node_id == ""


def test_parse_node_multiline_prose(tmp_path):
    header = {"id": "rule.perf", "type": "rule", "version": "1.0", "status": "active",
              "category": "performance", "assertion": "fast", "applies_to": [],
              "review_frequency": "monthly"}
    prose = "Line one.\n\nLine two.\n\nLine three."
    content = f"```json\n{json.dumps(header)}\n```\n\n{prose}"
    p = _write_md(tmp_path, "rule.perf.md", content)
    node = parse_node(p)
    assert node is not None
    assert "Line one." in node.prose
    assert "Line three." in node.prose


# ─── load_nodes ───────────────────────────────────────────────────────────────

def test_load_nodes_returns_keyed_by_id(tmp_path):
    for nid, ntype in [("scene.a", "scene"), ("character.b", "character")]:
        header = {"id": nid, "type": ntype, "version": "1.0", "status": "active"}
        _write_md(tmp_path, f"{nid}.md", f"```json\n{json.dumps(header)}\n```\n")
    nodes = load_nodes(tmp_path)
    assert "scene.a" in nodes
    assert "character.b" in nodes
    assert nodes["scene.a"].node_type == "scene"


def test_load_nodes_skips_files_without_id(tmp_path):
    header = {"type": "scene", "version": "1.0", "status": "active"}
    _write_md(tmp_path, "scene.no-id.md", f"```json\n{json.dumps(header)}\n```\n")
    nodes = load_nodes(tmp_path)
    assert len(nodes) == 0


def test_load_nodes_tag_filter(tmp_path):
    for nid, tags in [("scene.tagged", ["foo", "bar"]), ("scene.untagged", [])]:
        header = {"id": nid, "type": "scene", "version": "1.0", "status": "active", "tags": tags}
        _write_md(tmp_path, f"{nid}.md", f"```json\n{json.dumps(header)}\n```\n")
    nodes = load_nodes(tmp_path, tag_filter="foo")
    assert "scene.tagged" in nodes
    assert "scene.untagged" not in nodes


def test_load_nodes_empty_directory(tmp_path):
    assert load_nodes(tmp_path) == {}


def test_load_nodes_recurses_subdirectories(tmp_path):
    subdir = tmp_path / "scenes"
    subdir.mkdir()
    header = {"id": "scene.deep", "type": "scene", "version": "1.0", "status": "active"}
    _write_md(subdir, "scene.deep.md", f"```json\n{json.dumps(header)}\n```\n")
    nodes = load_nodes(tmp_path)
    assert "scene.deep" in nodes
