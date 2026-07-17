#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
NSM — meta-file registries and loaders.

Everything the validator reads from nsm/meta.*.yaml at run time: the YAML
section loader (BR-G16 — malformed is fatal, missing degrades), the gate rule
registry (BR-G11), schema enums and their fallbacks, the enum-enforcement table
(BR-S17), genre profiles, and the instrumentation registry. Split out of
_common.py; every public name is re-exported there.
"""

import re
from pathlib import Path
from typing import Optional

try:
    import yaml
except ImportError as _exc:
    raise SystemExit("Error: PyYAML is required.  Install with:  pip install pyyaml") from _exc

# Directory of this module; used for loading meta.* YAML files.
_NSM_DIR = Path(__file__).resolve().parent


# ─── Gate rule registry (BR-G11) ─────────────────────────────────────────────
#
# The INVEST and SPIDR gates are specified in meta.invest-gate.yaml and
# meta.spidr-gate.yaml, and implemented in _pass3_invest.py and _pass3_spidr.py.
# Two statements of one rule is two places for the rule to be — and they have
# already drifted apart once.
#
# So the code does not restate the rules. It reads them: each pass_3_rules entry
# declares an id and a severity, the pass modules stamp that id onto every Issue
# they emit, and severity comes from here rather than from a literal in Python.
# The meta file is the source of truth; drift is caught by tests/test_gate_drift.py.

_GATE_FILES = ("meta.invest-gate.yaml", "meta.spidr-gate.yaml")

# The Pass 3 gate rules whose severity a genre profile may raise or lower, and the
# check_override_keys entry in meta.genre-profiles.yaml that does it. A rule absent
# from this map has one severity everywhere.
GATE_OVERRIDE_KEYS: dict[str, str] = {
    "invest.i-dependent-story": "invest_i_check",
    "invest.v-no-happy-path":   "happy_path_required",
    "invest.t-no-adversarial":  "adversarial_scene_required",
}

_gate_rules_cache: Optional[dict] = None


def _get_gate_rules() -> dict[str, dict]:
    """Load the pass_3_rules blocks from the gate specs. Cached after first read.

    Returns rule_id -> {severity, field, condition, gate}.
    """
    global _gate_rules_cache
    if _gate_rules_cache is None:
        rules: dict[str, dict] = {}
        for fname in _GATE_FILES:
            data = _load_yaml_sections(_NSM_DIR / fname)
            gate = fname.replace("meta.", "").replace("-gate.yaml", "")
            for entry in data.get("pass_3_rules") or []:
                if not isinstance(entry, dict) or not entry.get("id"):
                    continue
                rules[entry["id"]] = {
                    "severity":  str(entry.get("severity", "")).strip(),
                    "field":     entry.get("field", ""),
                    "condition": entry.get("condition", ""),
                    "gate":      gate,
                }
        _gate_rules_cache = rules
    return _gate_rules_cache


def gate_severity(rule_id: str, fallback: str) -> str:
    """The severity a gate spec declares for a rule.

    The fallback keeps the validator running when a meta file is unreadable — a
    missing spec should degrade the guarantee, not crash the pipeline. It is not a
    second opinion: when the spec is readable, the spec wins.
    """
    declared = _get_gate_rules().get(rule_id, {}).get("severity")
    return declared if declared else fallback


# ─── Schema constants ────────────────────────────────────────────────────────

# Fallback for PASS1_REQUIRED — used when meta.schema.yaml is unreadable.
# Authoritative values live in nsm/meta.schema.yaml § pass1_required.
# See _get_pass1_required() below for the loader.
_FALLBACK_PASS1_REQUIRED: dict[str, list[str]] = {
    "scene":       ["version", "owned_by", "primary_character", "location", "object", "status"],
    "story":       ["version", "owned_by", "status"],
    "character":   ["version", "owned_by", "status"],
    "location":    ["version", "owned_by", "status"],
    "object":      ["version", "owned_by", "status"],
    "rule":        ["version", "owned_by", "status", "category", "assertion", "applies_to", "review_frequency"],
    "condition":   ["version", "owned_by", "status", "assertion", "satisfied_by"],
    "eval_result": ["version", "owned_by", "scene_id", "run_date", "pass_rate", "threshold", "result"],
    "arc":         ["version", "owned_by", "status", "stories"],
    "universe":    ["version", "owned_by", "status", "genre", "universe_role"],
}

_pass1_required_cache: Optional[dict] = None

# Fallback for PASS1_WARN_REQUIRED — used when meta.schema.yaml is unreadable.
# Authoritative values live in nsm/meta.schema.yaml § pass1_warn_required.
_FALLBACK_PASS1_WARN_REQUIRED: dict[str, list[str]] = {
    "character": ["aliases", "family_relationships", "true_identity", "backstory_source", "motivation_source"],
}

_pass1_warn_required_cache: Optional[dict] = None


def _get_pass1_required() -> dict[str, list[str]]:
    """Load pass1_required from meta.schema.yaml. Cached after first read.
    Falls back to _FALLBACK_PASS1_REQUIRED if the section is absent or unreadable."""
    global _pass1_required_cache
    if _pass1_required_cache is None:
        data = _load_yaml_sections(_NSM_DIR / "meta.schema.yaml")
        loaded = data.get("pass1_required")
        if loaded and isinstance(loaded, dict):
            _pass1_required_cache = {k: list(v) for k, v in loaded.items()}
        else:
            _pass1_required_cache = dict(_FALLBACK_PASS1_REQUIRED)
    return _pass1_required_cache


def _get_pass1_warn_required() -> dict[str, list[str]]:
    """Load pass1_warn_required from meta.schema.yaml. Cached after first read.
    Falls back to _FALLBACK_PASS1_WARN_REQUIRED if the section is absent or unreadable."""
    global _pass1_warn_required_cache
    if _pass1_warn_required_cache is None:
        data = _load_yaml_sections(_NSM_DIR / "meta.schema.yaml")
        loaded = data.get("pass1_warn_required")
        if loaded and isinstance(loaded, dict):
            _pass1_warn_required_cache = {k: list(v) for k, v in loaded.items()}
        else:
            _pass1_warn_required_cache = dict(_FALLBACK_PASS1_WARN_REQUIRED)
    return _pass1_warn_required_cache



# Hardcoded fallbacks — used when meta files are unreadable.
# Authoritative values live in nsm/meta.schema.yaml § enum_values.
_FALLBACK_STATUSES         = frozenset({"stub", "draft", "active", "deprecated"})
_FALLBACK_UNIVERSE_ROLES   = frozenset({"standard", "test-fixture", "self-model"})
_FALLBACK_RULE_CATEGORIES  = frozenset({
    "performance", "security", "accessibility",
    "reliability", "scalability", "privacy", "physics",
})
_FALLBACK_REVIEW_FREQUENCIES = frozenset({
    "every-sprint", "every-release", "monthly",
    "on-architecture-change", "on-dependency-update", "on-world-change",
})

# Connection block keys that are node-type-specific relationship fields,
# not formal graph edge types registered in meta.connection-types.yaml.
CONNECTION_NON_GRAPH_KEYS = frozenset({
    "scenes",               # story → scene membership list
    "depends_on",           # object dependency list
    "appears_in",           # character → story/scene
    "shares_scenes_with",   # character → character
    "characters_who_visit", # location → character
    "objects_present",      # location → object
    "reached_from",         # location → location/story
    "rules",                # object → rule (alias for rules_in_effect)
})


# ─── Meta-file enum loaders ───────────────────────────────────────────────────

_schema_enums_cache:        Optional[dict]      = None
_scene_types_cache:         Optional[frozenset] = None
_connection_types_cache:    Optional[frozenset] = None
_emotion_vocabulary_cache:  Optional[frozenset] = None


def _load_schema_enums() -> dict:
    """Load enum_values section from meta.schema.yaml. Cached after first read."""
    global _schema_enums_cache
    if _schema_enums_cache is None:
        data = _load_yaml_sections(_NSM_DIR / "meta.schema.yaml")
        _schema_enums_cache = data.get("enum_values") or {}
    return _schema_enums_cache


def _get_valid_statuses() -> frozenset:
    vals = _load_schema_enums().get("status")
    return frozenset(vals) if vals else _FALLBACK_STATUSES


def _get_valid_universe_roles() -> frozenset:
    vals = _load_schema_enums().get("universe_role")
    return frozenset(vals) if vals else _FALLBACK_UNIVERSE_ROLES


def _get_valid_rule_categories() -> frozenset:
    vals = _load_schema_enums().get("rule_category")
    return frozenset(vals) if vals else _FALLBACK_RULE_CATEGORIES


def _get_valid_review_frequencies() -> frozenset:
    vals = _load_schema_enums().get("rule_review_frequency")
    return frozenset(vals) if vals else _FALLBACK_REVIEW_FREQUENCIES


def _load_valid_scene_types() -> frozenset:
    """Load valid scene_type values from meta.story-taxonomy.yaml. Cached."""
    global _scene_types_cache
    if _scene_types_cache is None:
        data = _load_yaml_sections(_NSM_DIR / "meta.story-taxonomy.yaml")
        st = data.get("scene_types") or {}
        _scene_types_cache = frozenset(st.keys()) if st else frozenset()
    return _scene_types_cache


# ─── Declared-vocabulary enforcement (BR-S17) ─────────────────────────────────
#
# Pass 1 does not carry a check per enum field. It reads meta.schema.yaml §
# enum_enforcement — the table of every field that declares a controlled vocabulary —
# and checks each entry against the registry named in enum_values. A field with a
# vocabulary and no enforcement is the defect BR-S17 exists to prevent; the only way to
# create one now is to omit the field's row from that table.

_enum_enforcement_cache: Optional[list] = None

# Fallbacks for the five vocabularies that predate the registry, so an unreadable
# schema degrades to the historical behaviour rather than to no checking at all.
_FALLBACK_ENUMS: dict[str, frozenset] = {
    "status":                _FALLBACK_STATUSES,
    "universe_role":         _FALLBACK_UNIVERSE_ROLES,
    "rule_category":         _FALLBACK_RULE_CATEGORIES,
    "rule_review_frequency": _FALLBACK_REVIEW_FREQUENCIES,
}


def _load_enum_enforcement() -> list:
    """Load the enum_enforcement table from meta.schema.yaml. Cached."""
    global _enum_enforcement_cache
    if _enum_enforcement_cache is None:
        data = _load_yaml_sections(_NSM_DIR / "meta.schema.yaml")
        _enum_enforcement_cache = list(data.get("enum_enforcement") or [])
    return _enum_enforcement_cache


def _get_enum_values(enum_key: str) -> frozenset:
    """Resolve one vocabulary from meta.schema.yaml § enum_values.

    Returns an empty set when the vocabulary cannot be resolved and has no fallback —
    callers skip rather than report, so an unreadable meta file cannot manufacture
    false positives across every node in a universe.
    """
    vals = _load_schema_enums().get(enum_key)
    if vals:
        return frozenset(vals)
    return _FALLBACK_ENUMS.get(enum_key, frozenset())


def _resolve_enum_targets(field_path: str, h: dict) -> list[tuple[str, object]]:
    """Resolve an enum_enforcement field path against a node header.

    Returns (label, value) pairs, where label is the field name to report on. Two forms:

      "prominence"                  -> the header value, or a list of them (scene_type and
                                       coverage_role may be declared as a list, and every
                                       element is checked).
      "world_change[].outcome_type" -> walked element-wise, one pair per list entry that
                                       declares the field, labelled world_change[i].outcome_type
                                       so the author is told which outcome is wrong rather
                                       than that something in the list is.
    """
    if "[]" not in field_path:
        value = h.get(field_path)
        if value is None:
            return []
        values = value if isinstance(value, list) else [value]
        return [(field_path, v) for v in values]

    list_key, _, leaf = field_path.partition("[].")
    if not leaf:
        return []
    targets: list[tuple[str, object]] = []
    for idx, item in enumerate(h.get(list_key) or []):
        if not isinstance(item, dict):
            continue
        value = item.get(leaf)
        if value is None:
            continue
        targets.append((f"{list_key}[{idx}].{leaf}", value))
    return targets


def _load_valid_connection_types() -> frozenset:
    """Load registered connection type keys from meta.connection-types.yaml. Cached."""
    global _connection_types_cache
    if _connection_types_cache is None:
        data = _load_yaml_sections(_NSM_DIR / "meta.connection-types.yaml")
        ct = data.get("connection_types") or {}
        _connection_types_cache = frozenset(ct.keys()) if ct else frozenset()
    return _connection_types_cache


def _load_emotion_vocabulary() -> frozenset:
    """Load all valid emotional terms from meta.emotion-vocabulary.yaml. Cached.

    Collects primaries, all secondary keys, all tertiary values, and
    extended_terms into a single case-normalised frozenset.
    """
    global _emotion_vocabulary_cache
    if _emotion_vocabulary_cache is not None:
        return _emotion_vocabulary_cache
    data = _load_yaml_sections(_NSM_DIR / "meta.emotion-vocabulary.yaml")
    terms: set[str] = set()
    for p in (data.get("primaries") or []):
        terms.add(str(p).lower())
    for _primary, pdata in (data.get("emotions") or {}).items():
        for sec_key, sec_data in (pdata.get("secondaries") or {}).items():
            terms.add(str(sec_key).lower().replace("_", "-"))
            for t in (sec_data.get("tertiaries") or []):
                terms.add(str(t).lower())
    for t in (data.get("extended_terms") or []):
        terms.add(str(t).lower())
    _emotion_vocabulary_cache = frozenset(terms)
    return _emotion_vocabulary_cache




# ─── YAML loading helper ─────────────────────────────────────────────────────


class MetaFileError(Exception):
    """A meta file exists and cannot be parsed. Always fatal (BR-G16)."""


def _load_yaml_sections_iter(path: Path):
    """Yield each dict parsed from a multi-section YAML file (--- delimited).

    A section that is not a dict is skipped — an empty chunk between `---` delimiters
    parses to None, which is normal and means nothing is wrong.

    A section that does not *parse* raises (BR-G16). This used to `continue`, which made
    a malformed meta file indistinguishable from an absent one: the loader returned
    fewer sections, and every caller downstream carried on against a registry it had
    never read. That is not hypothetical. Five of the seven sections of
    meta.domain-vocabulary.yaml were invalid YAML — the file CLAUDE.md names
    authoritative for all prose usage was substantially unreadable to its own tooling,
    with no error anywhere, and it surfaced only because BR-G13 went looking for
    outcome_type in it. The YAML was fixed at v0.3.0; this loader was not.

    A registry that silently reads empty is worse than one that fails, because it does
    not skip a node — it disables a check while the universe reports clean.

    A *missing* file still yields nothing and callers still fall back. That is a
    different case and a deliberate one: an engine installed without a spec file should
    degrade its guarantee rather than crash. Malformed is not missing.
    """
    if not path.exists():
        return
    chunks = re.split(r'^---\s*$', path.read_text(encoding="utf-8"), flags=re.MULTILINE)
    for idx, chunk in enumerate(chunks, start=1):
        try:
            data = yaml.safe_load(chunk)
        except yaml.YAMLError as exc:
            raise MetaFileError(
                f"{path.name} section {idx} of {len(chunks)} is not valid YAML "
                f"and cannot be read as a registry: {exc}"
            ) from exc
        if isinstance(data, dict):
            yield data


def _load_yaml_sections(path: Path) -> dict:
    """Merge all YAML dict sections in a multi-section file (--- delimited).
    Last writer wins for duplicate top-level keys."""
    merged: dict = {}
    for data in _load_yaml_sections_iter(path):
        merged.update(data)
    return merged


# ─── Genre profile loading ───────────────────────────────────────────────────

_genre_profiles_cache: Optional[dict] = None


def _load_genre_profiles() -> dict:
    global _genre_profiles_cache
    if _genre_profiles_cache is None:
        data = _load_yaml_sections(_NSM_DIR / "meta.genre-profiles.yaml")
        _genre_profiles_cache = data.get("genre_profiles", {})
    return _genre_profiles_cache


def _get_genre_profile(genre: str) -> dict:
    """Return the profile dict for the given genre name, or empty dict."""
    return _load_genre_profiles().get(genre, {})


def _load_check_override_keys() -> dict:
    """Return the check_override_keys registry from meta.genre-profiles.yaml."""
    data = _load_yaml_sections(_NSM_DIR / "meta.genre-profiles.yaml")
    return data.get("check_override_keys", {})


_OVERRIDE_MAP: dict[str, Optional[str]] = {
    "suppressed": None, "warning": "warn", "blocking": "block"
}


def _apply_genre_override(default_severity: str, override: Optional[str]) -> Optional[str]:
    """Return effective severity after applying genre override. None = suppressed."""
    if not override:
        return default_severity
    return _OVERRIDE_MAP.get(override, default_severity)


# ─── Instrumentation registry ────────────────────────────────────────────────

_instrumentation_registry_cache: Optional[dict] = None


def _load_instrumentation_registry() -> dict:
    """Load nsm/meta.instrumentation-registry.yaml and return the events dict.

    Returns empty dict if the file does not exist. Cached after first load.
    """
    global _instrumentation_registry_cache
    if _instrumentation_registry_cache is None:
        path = _NSM_DIR / "meta.instrumentation-registry.yaml"
        if not path.exists():
            _instrumentation_registry_cache = {}
        else:
            data = _load_yaml_sections(path)
            _instrumentation_registry_cache = data.get("events", {})
    return _instrumentation_registry_cache
