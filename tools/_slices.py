"""Slice definitions for the Story Complete universe serializer.

Each slice is a consumer-optimized subset of the universe graph, selecting
the node types, header keys, and prose sections relevant to a specific
downstream consumer (architect, UI designer, QA engineer, stakeholder).
"""
from __future__ import annotations

SLICE_TYPES: dict[str, dict] = {
    "architecture": {
        "node_types": {"object", "rule"},
        "header_keys": {
            "object": {"id", "type", "status", "outcomes", "depends_on", "exposes"},
            "rule":   {"id", "type", "status", "category", "assertion", "applies_to",
                       "review_frequency", "escalation_threshold", "mitigation", "actant_roles"},
        },
        "sections": {"what_this_does", "what_it_does_not_do", "what_it_depends_on"},
        "include_edges": True,
    },
    "ui": {
        "node_types": {"scene", "character", "location"},
        "header_keys": {
            "scene":     {"id", "type", "status", "primary_character", "location", "object",
                          "scene_type", "coverage_role", "character_state",
                          "character_state_after", "world_change", "prominence"},
            "character": {"id", "type", "status"},
            "location":  {"id", "type", "status", "spine_function"},
        },
        "sections": {
            "scene":     {"setup", "expected_outcomes", "when_it_goes_wrong"},
            "character": {"who_they_are", "what_they_want", "what_frustrates_them",
                          "how_they_think", "what_they_fear_getting_wrong"},
            "location":  {"what_this_place_is", "the_atmosphere", "what_is_present_here"},
        },
        "include_edges": False,
    },
    "gherkin": {
        "node_types": {"scene"},
        "header_keys": {
            "scene": {"id", "type", "status", "primary_character", "location", "object",
                      "scene_type", "coverage_role", "preconditions", "world_change",
                      "pass_threshold"},
        },
        "sections": {"setup", "the_interaction", "expected_outcomes"},
        "include_edges": False,
    },
    "stakeholder": {
        "node_types": {"story", "scene"},
        "header_keys": {
            "story": {"id", "type", "status", "character", "scenes", "story_type",
                      "entry_conditions", "world_effects", "emotional_arc"},
            "scene": {"id", "type", "status", "scene_type", "coverage_role", "prominence"},
        },
        "sections": {
            "story": {"the_journey", "how_we_know_it_worked", "where_it_can_go_wrong"},
            "scene": {"the_interaction", "world_change"},
        },
        "include_edges": False,
    },
}


def apply_slice(node_type: str, header: dict, sections: dict, slice_def: dict) -> dict | None:
    """Return a filtered node dict for the given slice, or None if node type is excluded."""
    if node_type not in slice_def["node_types"]:
        return None

    allowed_keys = slice_def["header_keys"].get(node_type, set())
    filtered_header = {k: v for k, v in header.items() if k in allowed_keys}

    allowed_sections = slice_def["sections"]
    if isinstance(allowed_sections, dict):
        allowed_sections = allowed_sections.get(node_type, set())
    filtered_sections = {k: v for k, v in sections.items() if k in allowed_sections}

    return {"header": filtered_header, "sections": filtered_sections}
