"""The universe graph — nsm/_graph.py.

The graph is a *derivation*, so the tests that matter are equivalence tests: it must
agree with the serializer that produced edges before it, and it must be reproducible.
A graph that quietly differs from the serialized form would split the product's idea of
its own structure in two, which is the condition this layer exists to end.
"""
from pathlib import Path

import pytest

from nsm._graph import UniverseGraph, build_edges
from nsm._node_io import load_nodes
from nsm._common import resolve_universes_dir

_UNIVERSES = resolve_universes_dir()
_NAMES = sorted(p.name for p in _UNIVERSES.iterdir() if p.is_dir()) if _UNIVERSES.exists() else []


def _graph(name: str) -> UniverseGraph:
    return UniverseGraph.build(load_nodes(_UNIVERSES / name))


@pytest.mark.skipif(not _NAMES, reason="reference universes not present (pip-installed engine)")
@pytest.mark.parametrize("name", _NAMES)
def test_graph_edges_match_the_serializer(name):
    """The graph's edge set is exactly what serialize.py emits — BR-G-graph equivalence.

    Not a tautology despite sharing build_edges: the serializer walks nodes and
    de-duplicates in its own loop, and this asserts the graph's independent assembly
    reaches the same set. If the two ever diverge, the serialized universe Continuity
    reads and the graph the validator checks would describe different worlds.
    """
    from tools.serialize import build_universe_payload
    _, _, ser_edges = build_universe_payload(_UNIVERSES / name, name)
    g = _graph(name)
    as_key = lambda es: sorted((e["source"], e["target"], e["type"]) for e in es)
    assert as_key(g.edges) == as_key(ser_edges)


@pytest.mark.skipif(not _NAMES, reason="reference universes not present")
@pytest.mark.parametrize("name", _NAMES)
def test_build_is_deterministic(name):
    """Same input, same graph — including order, which output depends on."""
    nodes = load_nodes(_UNIVERSES / name)
    a = UniverseGraph.build(nodes)
    b = UniverseGraph.build(nodes)
    assert [(e["source"], e["target"], e["type"]) for e in a.edges] == \
           [(e["source"], e["target"], e["type"]) for e in b.edges]


@pytest.mark.skipif(not _NAMES, reason="reference universes not present")
def test_adjacency_agrees_with_the_edge_list():
    """targets()/sources() are indexes over self.edges, and must not drift from it."""
    g = _graph("curse-of-strahd")
    for e in g.edges:
        assert e["target"] in g.targets(e["source"], e["type"])
        assert e["source"] in g.sources(e["target"], e["type"])
        assert g.has_edge(e["source"], e["target"], e["type"])


def test_follows_from_is_stored_as_leads_to():
    """Edges point the way causality runs, so a traversal never asks which field declared it."""
    meta = {"id": "scene.b", "connections": {"follows_from": ["scene.a"]}}
    edges = build_edges(meta, {"scene.a", "scene.b"})
    assert edges == [{"source": "scene.a", "target": "scene.b", "type": "leads_to"}]


def test_edges_to_nonexistent_nodes_are_dropped():
    """A dangling reference is Pass 2's finding, not an edge into nothing."""
    meta = {"id": "scene.b", "connections": {"follows_from": ["scene.ghost"]}}
    assert build_edges(meta, {"scene.b"}) == []


@pytest.mark.skipif(not _NAMES, reason="reference universes not present")
def test_participation_is_asked_not_remembered():
    """participating_of_type() excludes retired nodes — the self-model has one to check."""
    g = _graph("story-complete")
    assert "object.obsidian-plugin" in g.of_type("object")
    assert "object.obsidian-plugin" not in g.participating_of_type("object")


def test_parse_error_nodes_declare_no_edges():
    """BR-S18: a header that would not read cannot be asked what it connects to."""
    class Broken:
        node_type = "scene"
        parse_error = True
        header: dict = {}
    g = UniverseGraph.build({"broken.md": Broken()})
    assert g.edges == []
