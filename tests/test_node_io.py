"""Unit tests for nsm/_node_io.py — NodeFile dataclass and markdown node parser."""
import json
import textwrap
from pathlib import Path

import pytest

from nsm._node_io import Issue, NodeFile, parse_node, load_nodes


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


# ─── BR-S18: broken node vs. not a node ──────────────────────────────────────
#
# These tests previously asserted that each of these cases returned None — that a node
# file the parser could not read simply ceased to exist. That was the defect: a scene
# with one trailing comma was dropped by the loader and the universe reported clean.
# The rule now turns on the filename: a node-named file must parse; anything else is
# not a node and stays invisible.

def test_parse_node_no_json_block_on_node_named_file_is_broken(tmp_path):
    p = _write_md(tmp_path, "scene.bad.md", "# No JSON block here\n\nJust prose.")
    node = parse_node(p)
    assert node is not None
    assert node.parse_error is not None
    assert "no ```json header block" in node.parse_error


def test_parse_node_malformed_json_on_node_named_file_is_broken(tmp_path):
    p = _write_md(tmp_path, "scene.bad.md", "```json\n{not valid json\n```\n")
    node = parse_node(p)
    assert node is not None
    assert node.parse_error is not None
    assert "does not parse" in node.parse_error


def test_parse_node_non_dict_json_on_node_named_file_is_broken(tmp_path):
    p = _write_md(tmp_path, "scene.bad.md", "```json\n[1, 2, 3]\n```\n")
    node = parse_node(p)
    assert node is not None
    assert node.parse_error is not None
    assert "expected an object" in node.parse_error


def test_parse_node_empty_id_is_broken(tmp_path):
    """An unkeyable node was dropped before BR-S18, so BR-S1 never saw it."""
    header = {"id": "", "type": "scene", "version": "1.0", "status": "active"}
    p = _write_md(tmp_path, "scene.empty-id.md", f"```json\n{json.dumps(header)}\n```\n")
    node = parse_node(p)
    assert node is not None
    assert node.parse_error == "header declares no id"


# ─── BR-S18 control: files the naming convention never claimed ───────────────

def test_parse_node_non_node_filename_returns_none(tmp_path):
    p = _write_md(tmp_path, "README.md", "# Docs\n\nJust prose.")
    assert parse_node(p) is None


def test_parse_node_non_node_filename_with_broken_json_returns_none(tmp_path):
    """The control case. A README may carry a broken JSON example and is still not a node.

    This is why the rule keys on the filename rather than the content — nine READMEs and
    planning docs sit beside node files across universes/.
    """
    p = _write_md(tmp_path, "README.md", "```json\n{broken example,\n```\n")
    assert parse_node(p) is None


def test_parse_node_missing_file_returns_none(tmp_path):
    """Absent is absent, not broken — even with a node-shaped name."""
    assert parse_node(tmp_path / "scene.nonexistent.md") is None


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


def test_load_nodes_reports_files_without_id_keyed_by_filename(tmp_path):
    """Previously asserted len(nodes) == 0 — the file vanished. It is now reported."""
    header = {"type": "scene", "version": "1.0", "status": "active"}
    _write_md(tmp_path, "scene.no-id.md", f"```json\n{json.dumps(header)}\n```\n")
    nodes = load_nodes(tmp_path)
    assert list(nodes) == ["scene.no-id.md"]
    assert nodes["scene.no-id.md"].parse_error == "header declares no id"


def test_load_nodes_ignores_non_node_files(tmp_path):
    _write_md(tmp_path, "README.md", "# Docs\n\nNot a node.")
    _write_md(tmp_path, "graph-plan.md", "```json\n{broken,\n```\n")
    assert load_nodes(tmp_path) == {}


def test_load_nodes_includes_broken_nodes_despite_tag_filter(tmp_path):
    """A header that does not parse cannot be asked whether it carries the tag.

    Answering "no" on its behalf is how a broken file becomes an absent one.
    """
    ok = {"id": "scene.tagged", "type": "scene", "version": "1.0",
          "status": "active", "tags": ["foo"]}
    _write_md(tmp_path, "scene.tagged.md", f"```json\n{json.dumps(ok)}\n```\n")
    _write_md(tmp_path, "scene.broken.md", "```json\n{nope,\n```\n")
    nodes = load_nodes(tmp_path, tag_filter="foo")
    assert "scene.tagged" in nodes
    assert "scene.broken.md" in nodes


def _dup(directory: Path, name: str, tags: list) -> None:
    header = {"id": "scene.dup", "type": "scene", "version": "1.0",
              "status": "active", "tags": tags}
    directory.mkdir(parents=True, exist_ok=True)
    _write_md(directory, name, f"```json\n{json.dumps(header)}\n```\n")


def test_load_nodes_keeps_both_files_that_claim_one_id(tmp_path):
    """BR-S22. Neither file vanishes: the first keeps the id, the later one is keyed
    by its relative path and names both files for Pass 1 to report."""
    _dup(tmp_path / "scenes", "scene.a.md", [])
    _dup(tmp_path / "drafts", "scene.a.md", [])   # same filename, different folder
    nodes = load_nodes(tmp_path)
    assert set(nodes) == {"scene.dup", "scenes/scene.a.md"}
    assert nodes["scene.dup"].duplicate_of is None
    assert nodes["scenes/scene.a.md"].duplicate_of == ("drafts/scene.a.md",
                                                       "scenes/scene.a.md")


def test_load_nodes_detects_a_duplicate_across_the_tag_filter(tmp_path):
    """The collision is a fact about the universe on disk, not about the slice loaded.
    A first claimant the filter excludes still makes the included file a duplicate."""
    _dup(tmp_path, "scene.first.md", [])
    _dup(tmp_path, "scene.second.md", ["foo"])
    nodes = load_nodes(tmp_path, tag_filter="foo")
    assert list(nodes) == ["scene.second.md"]
    assert nodes["scene.second.md"].duplicate_of == ("scene.first.md", "scene.second.md")


def test_load_nodes_duplicate_not_dropped_when_the_later_file_lacks_the_tag(tmp_path):
    """BUG-C04. The opposite ordering from the test above: the FIRST claimant carries
    the requested tag and is kept; the LATER, colliding file lacks the tag and is
    excluded by the filter. The collision must still be recorded on the surviving
    node — not discarded along with the excluded file that computed it."""
    _dup(tmp_path, "scene.first.md", ["foo"])
    _dup(tmp_path, "scene.second.md", [])
    nodes = load_nodes(tmp_path, tag_filter="foo")
    assert list(nodes) == ["scene.dup"]
    assert nodes["scene.dup"].duplicate_of == ("scene.first.md", "scene.second.md")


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
