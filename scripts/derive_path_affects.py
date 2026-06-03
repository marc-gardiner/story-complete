#!/usr/bin/env python3
"""
derive_path_affects.py — Butterfly Effect path-level derivation pipeline (Stage 1)

For each butterfly-effect scenario path in data/path-scene-map.json, walks the
curse-of-strahd graph to find all downstream scenes reachable via explicit
world_change → precondition chains. Writes data/path-affects.json.

Grounded strictly in the graph's world_change outcomes and preconditions.
No lore inference is used; every connection must be explicitly present in
curse-of-strahd.json.

Output format:
  {
    "van-richten.convince": ["scene.ezmerelda-joins", ...],
    "van-richten.refuses": [],
    ...
  }

Stage 1 outputs raw scene IDs. Stage 2+ will map these to butterfly-effect
scenario IDs via inject_metadata.py once the full scenario list exists.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GRAPH_PATH = ROOT / "universes" / "curse-of-strahd" / "curse-of-strahd.json"
MAP_PATH = ROOT / "data" / "path-scene-map.json"
OUTPUT_PATH = ROOT / "data" / "path-affects.json"


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def build_indexes(graph_data):
    """
    Returns:
      outcome_consumers: dict[outcome_id, list[scene_id]]
        — which scenes have a precondition on this outcome
      scene_world_change: dict[scene_id, list[outcome_id]]
        — which outcomes a scene produces
    """
    outcome_consumers = {}
    scene_world_change = {}

    for node in graph_data["nodes"]:
        if node.get("type") != "scene":
            continue
        sid = node["id"]
        wc = node.get("header", {}).get("world_change", [])
        scene_world_change[sid] = [w["id"] for w in wc if isinstance(w, dict)]
        for pre in node.get("header", {}).get("preconditions", []):
            if isinstance(pre, dict):
                outcome_id = pre.get("outcome", "")
                if outcome_id:
                    outcome_consumers.setdefault(outcome_id, []).append(sid)

    return outcome_consumers, scene_world_change


def get_all_downstream_scenes(seed_scene_ids, outcome_consumers, scene_world_change):
    """
    BFS from seed_scene_ids through world_change → precondition edges.
    Returns the set of all reachable downstream scene IDs (seeds excluded).
    """
    visited = set(seed_scene_ids)
    queue = list(seed_scene_ids)
    downstream = set()

    while queue:
        sid = queue.pop(0)
        for outcome in scene_world_change.get(sid, []):
            for consumer in outcome_consumers.get(outcome, []):
                if consumer not in visited:
                    visited.add(consumer)
                    downstream.add(consumer)
                    queue.append(consumer)

    return downstream


def build_scene_to_path_key(path_map):
    """
    Inverts path-scene-map so we can map downstream scene IDs back to
    scenario.path keys for any scene that is itself a mapped path entry.
    scene_id -> list of "scenario.path" strings
    """
    index = {}
    for scenario_id, paths in path_map.items():
        if scenario_id.startswith("_"):
            continue
        for path_id, scene_ids in paths.items():
            if path_id.startswith("_"):
                continue
            for sid in scene_ids:
                index.setdefault(sid, []).append(f"{scenario_id}.{path_id}")
    return index


def derive(path_map, outcome_consumers, scene_world_change):
    """
    Returns dict mapping "scenario.path" -> sorted list of downstream scene IDs.
    """
    results = {}
    for scenario_id, paths in path_map.items():
        if scenario_id.startswith("_"):
            continue
        for path_id, scene_ids in paths.items():
            if path_id.startswith("_"):
                continue
            key = f"{scenario_id}.{path_id}"
            downstream = get_all_downstream_scenes(
                scene_ids, outcome_consumers, scene_world_change
            )
            results[key] = sorted(downstream)
    return results


def print_summary(results, scene_to_path):
    total_keys = len(results)
    keys_with_affects = sum(1 for v in results.values() if v)
    print(f"Derived affects for {total_keys} paths ({keys_with_affects} non-empty).")
    print()
    for key, affected in sorted(results.items()):
        if not affected:
            print(f"  {key}: (no downstream)")
        else:
            mapped = [scene_to_path.get(s, [s]) for s in affected[:3]]
            flat = [x for xs in mapped for x in (xs if isinstance(xs, list) else [xs])]
            tail = f" ... +{len(affected)-3} more" if len(affected) > 3 else ""
            print(f"  {key}: {flat}{tail}")


def main():
    if not GRAPH_PATH.exists():
        sys.exit(f"Graph not found: {GRAPH_PATH}")
    if not MAP_PATH.exists():
        sys.exit(f"Path-scene map not found: {MAP_PATH}")

    graph_data = load_json(GRAPH_PATH)
    path_map = load_json(MAP_PATH)

    outcome_consumers, scene_world_change = build_indexes(graph_data)
    scene_to_path = build_scene_to_path_key(path_map)
    results = derive(path_map, outcome_consumers, scene_world_change)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)
        f.write("\n")

    print_summary(results, scene_to_path)
    print(f"\nWrote {OUTPUT_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
