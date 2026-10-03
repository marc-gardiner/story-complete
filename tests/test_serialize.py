"""Unit tests for tools/serialize.py — the export primitive.

The serializer had no Python tests. Nothing in `tests/` imported `serialize_universe`,
so a shipped tool that every downstream consumer reads from was covered only by the
fact that other things using it did not visibly break. Found by tagging the suite
against `scene.universe-serialized`, which claimed coverage nothing provided.

The spec is `scene.universe-serialized`; its `## Expected Outcomes` are the assertions
below. Tests run against a real reference universe rather than a synthetic one — the
serializer's job is to faithfully reproduce a directory of node files, and a fixture
built to be easy to serialize would prove nothing about that.
"""
import json
from pathlib import Path

import pytest

from nsm._node_io import load_nodes
from tools.serialize import build_universe_payload, serialize_universe

_ROOT = Path(__file__).resolve().parent.parent
_UNIVERSE = _ROOT / "universes" / "three-pigs"

pytestmark = pytest.mark.skipif(
    not _UNIVERSE.is_dir(),
    reason="reference universes are not present (engine installed without its corpus)",
)


@pytest.fixture(scope="module")
def payload():
    meta, nodes, edges = build_universe_payload(_UNIVERSE, "three-pigs")
    return meta, nodes, edges


# ─── o1 — the JSON file is valid and parseable ───────────────────────────────

@pytest.mark.scene("scene.universe-serialized",
                   asserts=["scene.universe-serialized/o1"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary"])
def test_the_written_file_is_valid_json_with_all_top_level_fields(tmp_path):
    out = tmp_path / "three-pigs.json"
    serialize_universe(universe_dir=_UNIVERSE, universe_name="three-pigs", output=out)

    data = json.loads(out.read_text(encoding="utf-8"))
    assert set(data) == {"universe", "nodes", "edges"}
    assert data["universe"]["name"] == "three-pigs"
    assert data["nodes"] and data["edges"]


def test_jsonl_emits_one_parseable_object_per_line(tmp_path):
    out = tmp_path / "three-pigs.jsonl"
    serialize_universe(universe_dir=_UNIVERSE, universe_name="three-pigs",
                       fmt="jsonl", output=out)
    lines = out.read_text(encoding="utf-8").strip().splitlines()
    assert lines and all(json.loads(line)["id"] for line in lines)


# ─── o2 — every node in the directory appears in the nodes array ─────────────

@pytest.mark.scene("scene.universe-serialized",
                   asserts=["scene.universe-serialized/o2"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary"])
def test_no_node_is_silently_omitted(payload):
    """The count is not the assertion — the identity of every node is."""
    _, nodes, _ = payload
    on_disk = set(load_nodes(_UNIVERSE))
    serialized = {n["id"] for n in nodes}
    assert serialized == on_disk, (
        f"missing from output: {sorted(on_disk - serialized)}; "
        f"invented by output: {sorted(serialized - on_disk)}"
    )


# ─── o3 — every edge is represented ──────────────────────────────────────────

@pytest.mark.scene("scene.universe-serialized",
                   asserts=["scene.universe-serialized/o3"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary"])
def test_declared_connections_all_appear_as_edges(payload):
    """Every entry in every node's connections block reaches the edge list.

    `follows_from` is the one that inverts: "A follows_from B" is stored on A but
    emitted as `B -> leads_to -> A`, so every edge points the way causality runs. A
    consumer walking the edge list reads the plot forwards.
    """
    _, _, edges = payload
    seen = {(e["source"], e["type"], e["target"]) for e in edges}

    missing = []
    for node_id, node in load_nodes(_UNIVERSE).items():
        for conn_type, targets in (node.header.get("connections") or {}).items():
            if not isinstance(targets, list):
                continue
            for target in targets:
                if not isinstance(target, str):
                    continue
                edge = ((target, "leads_to", node_id) if conn_type == "follows_from"
                        else (node_id, conn_type, target))
                if edge not in seen:
                    missing.append((node_id, conn_type, target))
    assert not missing, f"connections dropped by the serializer: {missing}"


def test_shorthand_structural_fields_become_edges(payload):
    """A scene's primary_character/location/object are edges too.

    They are declared as bare header fields rather than inside `connections`, so a
    serializer that only walked the connections block would silently lose the spine of
    the graph while still looking complete.
    """
    _, _, edges = payload
    scenes = {nid: n for nid, n in load_nodes(_UNIVERSE).items()
              if n.node_type == "scene"}
    assert scenes, "fixture universe has no scenes"

    seen = {(e["source"], e["target"]) for e in edges}
    for scene_id, scene in scenes.items():
        for field in ("primary_character", "location", "object"):
            target = scene.header.get(field)
            if target:
                assert (scene_id, target) in seen, (
                    f"{scene_id}.{field} -> {target} is missing from the edge list"
                )


def test_every_edge_endpoint_is_a_node_in_the_output(payload):
    """An edge to a node that is not in the output is a dangling reference."""
    _, nodes, edges = payload
    ids = {n["id"] for n in nodes}
    dangling = [(e["source"], e["target"]) for e in edges
                if e["source"] not in ids or e["target"] not in ids]
    assert not dangling, f"edges pointing outside the node set: {dangling}"


# ─── o4 — sections are keyed by normalised heading ───────────────────────────

@pytest.mark.scene("scene.universe-serialized",
                   asserts=["scene.universe-serialized/o4"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary"])
def test_scene_prose_is_split_into_normalised_section_keys(payload):
    """`## The Interaction` becomes `the_interaction` — lowercase, underscored."""
    _, nodes, _ = payload
    scenes = [n for n in nodes if n.get("type") == "scene" and n.get("sections")]
    assert scenes, "no scene carried prose sections"

    for scene in scenes:
        for key in scene["sections"]:
            assert key == key.lower(), f"section key not normalised: {key}"
            assert " " not in key, f"section key not normalised: {key}"

    assert any("setup" in s["sections"] for s in scenes)
    assert any("expected_outcomes" in s["sections"] for s in scenes)


# ─── o5 — the serializer is deterministic ────────────────────────────────────

@pytest.mark.scene("scene.universe-serialized",
                   asserts=["scene.universe-serialized/o5"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary"])
def test_two_runs_produce_identical_output_apart_from_the_timestamp(tmp_path):
    """`generated_at` is wall-clock and is the only field allowed to differ."""
    first, second = tmp_path / "a.json", tmp_path / "b.json"
    for out in (first, second):
        serialize_universe(universe_dir=_UNIVERSE, universe_name="three-pigs", output=out)

    a = json.loads(first.read_text(encoding="utf-8"))
    b = json.loads(second.read_text(encoding="utf-8"))
    a["universe"].pop("generated_at", None)
    b["universe"].pop("generated_at", None)
    assert a == b


def test_a_slice_is_a_subset_never_an_invention(payload):
    """Every node in a slice exists in the full graph, with no new IDs."""
    _, full_nodes, _ = payload
    full_ids = {n["id"] for n in full_nodes}

    for slice_mode in ("architecture", "ui", "gherkin", "stakeholder"):
        _, sliced, _ = build_universe_payload(_UNIVERSE, "three-pigs",
                                              slice_mode=slice_mode)
        sliced_ids = {n["id"] for n in sliced}
        assert sliced_ids <= full_ids, (
            f"slice {slice_mode} invented nodes: {sorted(sliced_ids - full_ids)}"
        )


def test_a_slice_declares_which_slice_it_is():
    """A slice that does not say it is a slice reads as a truncated universe."""
    meta, _, _ = build_universe_payload(_UNIVERSE, "three-pigs",
                                        slice_mode="architecture")
    assert meta["slice"] == "architecture"


# ─── BUG-32 — a condition-sourced precondition resolves ──────────────────────

def _node_file(node_id, node_type, header):
    from nsm._node_io import NodeFile
    h = {"id": node_id, "type": node_type, "version": "1.0", "status": "active", **header}
    return NodeFile(path=Path(f"{node_id}.md"), node_id=node_id, node_type=node_type,
                    header=h, filename=f"{node_id}.md", prose="")


def test_condition_sourced_precondition_resolves_to_the_assertion():
    """The serializer had no `condition.` branch, so every condition-sourced typed
    precondition exported `resolved: null` while Pass 3 accepted it — the same
    validator/serializer disagreement as BUG-07 and BUG-08. The Continuity setup chain
    reads `resolved.description`, so the step arrived with no description."""
    from tools.serialize import _resolve_preconditions

    cond = _node_file("condition.k", "condition", {"assertion": "The key is known."})
    out = _resolve_preconditions(
        {"preconditions": [{"source": "condition.k", "outcome": "k"}]},
        {"condition.k": cond})[0]
    assert out["resolved"] == {"id": "k", "description": "The key is known."}


def test_condition_without_an_assertion_stays_unresolved_not_invented():
    from tools.serialize import _resolve_preconditions

    cond = _node_file("condition.k", "condition", {})
    out = _resolve_preconditions(
        {"preconditions": [{"source": "condition.k", "outcome": "k"}]},
        {"condition.k": cond})[0]
    assert out["resolved"] is None


def test_curse_of_strahd_condition_preconditions_all_resolve():
    universe = _ROOT / "universes" / "curse-of-strahd"
    if not universe.is_dir():
        pytest.skip("curse-of-strahd not present")
    _meta, nodes, _edges = build_universe_payload(universe, "curse-of-strahd")
    typed = [p for n in nodes for p in n.get("resolved_preconditions", [])
             if isinstance(p, dict) and str(p.get("source", "")).startswith("condition.")]
    assert typed, "the corpus no longer holds a condition-sourced precondition"
    assert all(p["resolved"] for p in typed), [p for p in typed if not p["resolved"]]
