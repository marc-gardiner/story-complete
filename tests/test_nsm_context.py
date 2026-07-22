"""Unit tests for tools/nsm_context.py export — the authoring context package.

Only the guide generator was tested (BR-G10). `export` — the primitive an authoring
agent actually reads before writing a node — had none. Found by tagging the suite
against `scene.authoring-context-exported`, which claimed coverage nothing provided.

The spec is `scene.authoring-context-exported`; its `## Expected Outcomes` are the
assertions below. The export's whole job is to tell an authoring agent the truth about
a universe's current state, so these run against real universes: a synthetic fixture
with three tidy nodes would not catch an omission.
"""
from pathlib import Path

import pytest

from nsm._node_io import load_nodes
from tools.nsm_context import (
    _character_state_map,
    _graph_gaps,
    _world_state_map,
    export_context,
)

_ROOT = Path(__file__).resolve().parent.parent
_UNIVERSES = _ROOT / "universes"
# 8 scenes — the size band scene.authoring-context-exported/o5 makes its claim about.
_MEDIUM = _UNIVERSES / "curriculum-unit"

pytestmark = pytest.mark.skipif(
    not _MEDIUM.is_dir(),
    reason="reference universes are not present (engine installed without its corpus)",
)


def _nodes(universe: Path):
    return load_nodes(universe)


def _is_stub(node) -> bool:
    return (node.header.get("status") or "").lower() == "stub"


# ─── o1 — the file is produced without error ─────────────────────────────────

@pytest.mark.scene("scene.authoring-context-exported",
                   asserts=["scene.authoring-context-exported/o1"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary"])
def test_export_writes_a_non_empty_file(tmp_path):
    out = tmp_path / "ctx.md"
    export_context(universe_dir=_MEDIUM, universe_name="curriculum-unit", output=out)
    assert out.is_file() and out.stat().st_size > 0
    assert out.read_text(encoding="utf-8").startswith("# NSM Authoring Context")


def test_json_export_is_machine_readable(tmp_path):
    import json

    out = tmp_path / "ctx.json"
    export_context(universe_dir=_MEDIUM, universe_name="curriculum-unit",
                   fmt="json", output=out)
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data, "empty context package"


def test_export_carries_all_four_sections(tmp_path):
    """The four sections are the contract — a consumer indexes by heading."""
    out = tmp_path / "ctx.md"
    export_context(universe_dir=_MEDIUM, universe_name="curriculum-unit", output=out)
    text = out.read_text(encoding="utf-8")
    for heading in ("## 1. Character State Continuity", "## 2. Satisfiable World State",
                    "## 3. Graph Gaps", "## 4. Schema Quick Reference"):
        assert heading in text, f"missing section: {heading}"


# ─── o2 — every character who appears in a non-stub scene ────────────────────

@pytest.mark.scene("scene.authoring-context-exported",
                   asserts=["scene.authoring-context-exported/o2"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary"])
def test_no_character_in_a_live_scene_is_silently_omitted():
    """An omitted character is the failure mode: the agent continues an arc blind."""
    nodes = _nodes(_MEDIUM)
    expected = {
        scene.header["primary_character"]
        for scene in nodes.values()
        if scene.node_type == "scene" and not _is_stub(scene)
        and scene.header.get("primary_character")
    }
    assert expected, "fixture universe has no live scenes"

    reported = set(_character_state_map(nodes))
    assert expected <= reported, f"characters dropped: {sorted(expected - reported)}"


# ─── o3 — every world_change entry from every non-stub scene ─────────────────

@pytest.mark.scene("scene.authoring-context-exported",
                   asserts=["scene.authoring-context-exported/o3"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary"])
def test_every_live_world_change_is_offered_as_a_satisfiable_precondition():
    """A pair missing here is one the agent will not use, so the scene it would have
    unlocked never gets authored. Silent under-reporting, not a visible failure."""
    nodes = _nodes(_MEDIUM)
    expected = {
        (scene.node_id, wc["id"])
        for scene in nodes.values()
        if scene.node_type == "scene" and not _is_stub(scene)
        for wc in (scene.header.get("world_change") or [])
        if isinstance(wc, dict) and wc.get("id")
    }
    assert expected, "fixture universe declares no world_change"

    reported = {(entry["source"], entry["outcome"]) for entry in _world_state_map(nodes)}
    assert expected <= reported, f"world state dropped: {sorted(expected - reported)}"


def test_stub_scenes_do_not_offer_satisfiable_world_state():
    """A stub's world_change is a promise, not a fact. Offering it would produce
    preconditions that pass the export and fail Pass 3."""
    for universe in sorted(p for p in _UNIVERSES.iterdir() if p.is_dir()):
        nodes = _nodes(universe)
        stub_pairs = {
            (scene.node_id, wc["id"])
            for scene in nodes.values()
            if scene.node_type == "scene" and _is_stub(scene)
            for wc in (scene.header.get("world_change") or [])
            if isinstance(wc, dict) and wc.get("id")
        }
        if not stub_pairs:
            continue
        reported = {(e["source"], e["outcome"]) for e in _world_state_map(nodes)}
        assert not (stub_pairs & reported), (
            f"{universe.name}: stub world_change offered as satisfiable: "
            f"{sorted(stub_pairs & reported)}"
        )


# ─── o4 — every stub referenced by a live node ───────────────────────────────

@pytest.mark.scene("scene.authoring-context-exported",
                   asserts=["scene.authoring-context-exported/o4"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary"])
def test_the_gap_list_names_every_stub_a_live_node_depends_on(tmp_path):
    """The gap list is what tells an author what to write next. Incomplete, it
    silently shortens the worklist.

    Synthetic, and it has to be: **no universe in this repo contains a single stub
    node**, so nothing in the corpus exercises this path. A test written against the
    reference universes would pass by finding nothing and assert nothing.
    """
    def write(name: str, body: str):
        (tmp_path / name).write_text(body, encoding="utf-8")

    write("scene.planned.md",
          '```json\n{"id": "scene.planned", "type": "scene", "version": "1.0",\n'
          ' "status": "stub", "owned_by": "t", "primary_character": "character.a",\n'
          ' "location": "location.a", "object": "object.a"}\n```\n')
    write("scene.live.md",
          '```json\n{"id": "scene.live", "type": "scene", "version": "1.0",\n'
          ' "status": "active", "owned_by": "t", "primary_character": "character.a",\n'
          ' "location": "location.a", "object": "object.a",\n'
          ' "connections": {"foreshadows": ["scene.planned"]}}\n```\n')

    gaps = _graph_gaps(_nodes(tmp_path))
    reported = {entry["node"] for entry in gaps["stub_nodes"]}
    assert "scene.planned" in reported, (
        f"a stub foreshadowed by a live scene was not reported: {gaps['stub_nodes']}"
    )
    assert any("scene.live" in why
               for entry in gaps["stub_nodes"] for why in entry["referenced_by"]), (
        "the gap does not say which live node depends on the stub, so the author "
        "cannot tell why it matters"
    )


# ─── o5 — sized for system prompt injection ──────────────────────────────────

@pytest.mark.scene("scene.authoring-context-exported",
                   asserts=["scene.authoring-context-exported/o5"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary"])
def test_a_medium_universe_exports_under_eight_kilobytes(tmp_path):
    """The claim is a budget, not an observation: this output is injected into a
    system prompt, so its size is a design constraint the export has to hold to."""
    scene_count = len(list((_MEDIUM / "scenes").glob("scene.*.md")))
    assert 8 <= scene_count <= 12, (
        f"curriculum-unit has {scene_count} scenes and no longer represents the 8–12 "
        "band this outcome makes its claim about — pick another fixture universe"
    )

    out = tmp_path / "ctx.md"
    export_context(universe_dir=_MEDIUM, universe_name="curriculum-unit", output=out)
    size_kb = out.stat().st_size / 1024
    assert size_kb < 8, f"context export is {size_kb:.1f} KB, over the 8 KB budget"


def test_export_is_deterministic(tmp_path):
    """Two exports of an unchanged universe are byte-identical.

    BUG-29: this passed by luck. The only varying content is the `Generated:` line,
    which was `datetime.now()` at second resolution — so the test failed whenever the
    two exports straddled a second boundary, and passed the rest of the time. A test
    that is right most of the time is not evidence of a property; pin the clock and it
    becomes one.
    """
    first, second = tmp_path / "a.md", tmp_path / "b.md"
    for out in (first, second):
        export_context(universe_dir=_MEDIUM, universe_name="curriculum-unit", output=out,
                       generated_at="2026-07-22T00:00:00Z")
    assert first.read_text(encoding="utf-8") == second.read_text(encoding="utf-8")


@pytest.mark.parametrize("fmt", ["md", "json"])
def test_a_pinned_generated_at_is_the_only_thing_the_clock_touches(tmp_path, fmt):
    """Everything except the stamp must already be a pure function of the universe.

    Two exports at wildly different pinned times differ on exactly one line. If any
    other content moved with the clock, the export could not be diffed between runs.
    """
    a, b = tmp_path / f"a.{fmt}", tmp_path / f"b.{fmt}"
    export_context(universe_dir=_MEDIUM, universe_name="curriculum-unit", output=a,
                   fmt=fmt, generated_at="2026-01-01T00:00:00Z")
    export_context(universe_dir=_MEDIUM, universe_name="curriculum-unit", output=b,
                   fmt=fmt, generated_at="2099-12-31T23:59:59Z")

    differing = [
        (x, y) for x, y in zip(a.read_text(encoding="utf-8").splitlines(),
                               b.read_text(encoding="utf-8").splitlines())
        if x != y
    ]
    assert len(differing) == 1, f"the clock reached content beyond the stamp: {differing}"


# ─── BUG-25 — the export runs on repos Pass 1 has not cleaned ────────────────
# nsm_context is the tool an author reaches for BEFORE the universe validates, so it
# cannot assume any header field has the type the schema declares.

@pytest.mark.parametrize("source", [None, ["scene.a"], 42, {"id": "scene.a"}])
def test_graph_gaps_survives_a_non_string_precondition_source(tmp_path, source):
    from nsm._node_io import NodeFile
    from tools.nsm_context import _graph_gaps as gaps

    scene = NodeFile(path=Path("scene.x.md"), node_id="scene.x", node_type="scene",
                     filename="scene.x.md",
                     header={"id": "scene.x", "type": "scene",
                             "preconditions": [{"source": source, "outcome": "o"}]},
                     prose="")
    gaps({"scene.x": scene})  # must not raise


# ─── BUG-24 — a stub scene is not an orphan ─────────────────────────────────

def test_stub_scenes_are_not_reported_as_orphans():
    """Every other list in _graph_gaps is built from the participating subset;
    `scenes_not_in_any_story` iterated the raw dict, so a stub not yet placed in a
    story was reported as a gap — which is the normal state of a stub."""
    from nsm._node_io import NodeFile
    from tools.nsm_context import _graph_gaps as gaps

    def _scene(nid, status):
        return NodeFile(path=Path(f"{nid}.md"), node_id=nid, node_type="scene",
                        filename=f"{nid}.md",
                        header={"id": nid, "type": "scene", "status": status}, prose="")

    nodes = {
        "scene.planned": _scene("scene.planned", "stub"),
        "scene.retired": _scene("scene.retired", "deprecated"),
        "scene.live": _scene("scene.live", "active"),
    }
    orphans = gaps(nodes)["scenes_not_in_any_story"]

    assert orphans == ["scene.live"], (
        f"expected only the active scene to be reported as an orphan, got {orphans}. "
        "A stub not yet placed in a story is a stub; a retired one is history. Neither "
        "is a gap the authoring agent should act on."
    )


# ─── BUG-28 — the export must not write a file the loader will claim as a node ──

def test_the_default_export_destination_cannot_become_a_node(tmp_path):
    """`export --path <dir>` defaulted to writing `{name}.context.md` INSIDE the
    universe directory that `load_nodes` rglobs. Harmless for every current universe
    name — but a directory named `scene` produces `scene.context.md`, which the parser
    claims as a node, finds no header in, and blocks Pass 1 on forever (BR-S18)."""
    from nsm._node_io import load_nodes
    from tools.nsm_context import export_context as export

    universe = tmp_path / "scene"
    universe.mkdir()
    (universe / "character.demo.md").write_text(
        '```json\n{"id": "character.demo", "type": "character"}\n```\n\n# Demo\n',
        encoding="utf-8")

    export(universe_dir=universe, universe_name="scene")

    poisoned = sorted(
        p.name for p in universe.rglob("*.md")
        if p.name != "character.demo.md"
    )
    assert poisoned == [], (
        f"the export wrote {poisoned} into the universe directory; load_nodes rglobs "
        "it and _infer_type_from_filename claims the name as a node type prefix"
    )
    assert "character.demo" in load_nodes(universe)
