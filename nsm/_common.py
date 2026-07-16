#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
NSM Validator — schema constants, field helpers, and shared utilities.

Internal module (leading underscore). Holds the schema enums, header field
accessors, variable-injection resolver, YAML section loader, genre profile
loader, and milestone filter shared across the pass modules.
"""

import sys as _sys
from pathlib import Path as _Path

_HERE = _Path(__file__).resolve().parent
if str(_HERE) not in _sys.path:
    _sys.path.insert(0, str(_HERE))

import re
import tomllib
from dataclasses import replace as dc_replace
from pathlib import Path, PurePosixPath
from typing import Optional

try:
    import yaml
except ImportError:
    _sys.exit("Error: PyYAML is required.  Install with:  pip install pyyaml")

# TYPE_PREFIXES and _infer_type_from_filename are re-exported so that every existing
# `from _common import ...` keeps working. They are defined beside the parser, which is
# the first thing that needs them and cannot import from here.
from _node_io import Issue, NodeFile, TYPE_PREFIXES, _infer_type_from_filename

# Directory of this module; used for loading meta.* YAML files.
_NSM_DIR = Path(__file__).resolve().parent


# ─── Universe root resolution (BR-G12) ───────────────────────────────────────
#
# The engine governs products that already exist, and a product that already
# exists already has a directory layout — one its own tooling refers to by path.
# Demanding that every adopting repo restructure itself to suit the validator is
# an adoption tax charged before the tool has shown any value.
#
# So a spec repo may declare where its universes live. Only the *anchor* moves:
# beneath the root, one directory per universe, each containing characters/,
# locations/, objects/, scenes/, stories/, rules/. The folder structure is the
# ontology, and an ontology each repo may rename is not one.
#
# The rule this enforces is the failure mode, not the config. A declared root that
# does not resolve is a hard stop — never a quiet fall back to the default, and
# never a green run over zero universes. That is exactly what a hardcoded
# `universes/` did to Chronium's `universe/` layout: hooks matched no files and
# exited successfully, so an author could work for an hour believing they were
# being checked. A validator that silently checks nothing is worse than no
# validator, because it is trusted.

CONFIG_FILENAME = ".story-complete.toml"


class UniverseRootError(Exception):
    """The universe root was declared and could not be honoured. Always fatal."""


def _find_config(start: Path) -> Optional[Path]:
    """Walk up from `start` looking for the repo's config file.

    Walking up matters: hooks and CLI runs fire from wherever the author happens
    to be standing, which is rarely the repo root.
    """
    for directory in (start, *start.parents):
        candidate = directory / CONFIG_FILENAME
        if candidate.is_file():
            return candidate
    return None


def _root_from_config(config: Path) -> Optional[Path]:
    """Read `universes_root` from the config file, or None if it declares none.

    Every failure here raises. The file exists and names a root; if we cannot act
    on exactly what it says, the only safe move is to stop.
    """
    try:
        # tomllib is stdlib at >=3.11, which pyproject already requires. The local
        # tier must stay installable with no dependency beyond PyYAML.
        data = tomllib.loads(config.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, OSError) as exc:
        raise UniverseRootError(f"{config} could not be parsed: {exc}") from exc

    if "universes_root" not in data:
        return None  # The file may exist for other reasons. Default applies.

    declared = data["universes_root"]
    if not isinstance(declared, str):
        raise UniverseRootError(
            f"{config}: universes_root must be a string, got {type(declared).__name__}"
        )
    if not declared.strip():
        raise UniverseRootError(f"{config}: universes_root is empty")
    if PurePosixPath(declared.replace("\\", "/")).is_absolute() or Path(declared).is_absolute():
        raise UniverseRootError(
            f"{config}: universes_root must be relative to the config file, got '{declared}'. "
            "An absolute path does not survive the trip from an author's machine to CI, and "
            "the two agreeing is the whole point of the pin."
        )

    repo_root = config.parent.resolve()
    target = (repo_root / declared).resolve()

    if repo_root != target and repo_root not in target.parents:
        raise UniverseRootError(
            f"{config}: universes_root '{declared}' resolves outside the repository ({target})"
        )
    if target.exists() and not target.is_dir():
        raise UniverseRootError(f"{config}: universes_root '{declared}' is not a directory")
    if not target.is_dir():
        raise UniverseRootError(
            f"{config}: universes_root '{declared}' does not exist ({target}). "
            "Refusing to fall back to a default — a run that validates nothing must not "
            "report success."
        )
    return target


def resolve_universes_dir(start: Optional[Path] = None) -> Path:
    """Locate the universe root to operate on.

    Precedence, highest first:
      1. `universes_root` in .story-complete.toml, found by walking up from `start`.
      2. `universes/` under `start` — the repo the author is actually standing in.
      3. `universes/` beside the engine — the in-repo case, where the engine sits
         next to the universes it validates and the author is somewhere below the
         root (e.g. running from nsm/), so (2) found nothing.

    (`--path` outranks all three, but it never reaches here: it bypasses resolution
    entirely.)

    (2) precedes (3) so that the repo in front of you always wins over the engine's
    own universes. When the engine is pip-installed, (3) is site-packages and never
    matches anyway; in-repo at the root, the two are the same directory. The order
    only decides the case where they differ — and there, the author's repo is the
    answer they meant.

    Raises UniverseRootError if a root is declared and cannot be honoured.
    """
    start = (start or Path.cwd()).resolve()

    config = _find_config(start)
    if config is not None:
        declared = _root_from_config(config)
        if declared is not None:
            return declared

    in_cwd = start / "universes"
    if in_cwd.is_dir():
        return in_cwd

    beside_engine = _NSM_DIR.parent / "universes"
    if beside_engine.is_dir():
        return beside_engine
    return in_cwd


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


# ─── Header field helpers ────────────────────────────────────────────────────

def _get_story_scenes(h: dict) -> list[str]:
    """Return the scenes list, checking both top-level and connections.scenes."""
    top = h.get("scenes")
    if top:
        return list(top)
    return list(h.get("connections", {}).get("scenes", []))


def _get_connections(h: dict) -> dict:
    return h.get("connections", {}) or {}


def _get_scene_types(h: dict) -> list[str]:
    """Normalise scene_type to a list (it may be a string or a list)."""
    st = h.get("scene_type")
    if st is None:
        return []
    return st if isinstance(st, list) else [st]


# Fallback for the coverage_role enum — used when meta.schema.yaml is unreadable.
# Authoritative values live in nsm/meta.schema.yaml § enum_values.coverage_role.
_FALLBACK_COVERAGE_ROLES = frozenset({
    "happy-path", "adversarial", "edge-case", "discovery", "decision",
})


def _get_valid_coverage_roles() -> frozenset:
    vals = _load_schema_enums().get("coverage_role")
    return frozenset(vals) if vals else _FALLBACK_COVERAGE_ROLES


def _get_coverage_roles(h: dict) -> set[str]:
    """Effective coverage roles for a scene: the coverage_role field
    (schema v1.10, string or list), plus any legacy semantic values carried
    inside scene_type (deprecated compound convention, honoured so pre-v1.10
    nodes validate unchanged)."""
    roles: set[str] = set()
    cr = h.get("coverage_role")
    if cr:
        roles.update(cr if isinstance(cr, list) else [cr])
    valid = _get_valid_coverage_roles()
    roles.update(t for t in _get_scene_types(h) if t in valid)
    return roles


def _get_preconditions(h: dict) -> list:
    return h.get("preconditions", []) or []


def _get_rules_in_effect(h: dict) -> list[str]:
    return _get_connections(h).get("rules_in_effect", []) or []


def _get_depends_on(h: dict) -> list[str]:
    return list(h.get("depends_on") or []) + \
           list((_get_connections(h)).get("depends_on") or [])


def _get_outcome_ids(h: dict) -> tuple[list[str], dict]:
    wc_ids = [e.get("id") for e in (h.get("world_change") or []) if isinstance(e, dict)]
    obj_outcomes = h.get("outcomes") or {}
    return wc_ids, obj_outcomes


def _is_typed_precondition(p) -> bool:
    return isinstance(p, dict) and "source" in p and "outcome" in p


# ─── Variable injection ──────────────────────────────────────────────────────

_VAR_TOKEN_RE = re.compile(r"\{\{([a-zA-Z0-9_.]+)\}\}")


def _resolve_var_path(src, rest: list[str], nodes: dict[str, "NodeFile"]):
    """Traverse `rest` over `src`. If a segment lands on a string that is a
    known node ID and more segments remain, dereference it to that node's
    header and continue (the corpus chains IDs, e.g.
    secondary_characters.0.name → character node → its name)."""
    cur = src
    for seg in rest:
        if isinstance(cur, str) and cur in nodes:
            cur = nodes[cur].header
        if isinstance(cur, list):
            if not re.fullmatch(r"\d+", seg):
                return (False, None)
            idx = int(seg)
            if idx >= len(cur):
                return (False, None)
            cur = cur[idx]
        elif isinstance(cur, dict):
            if seg not in cur:
                return (False, None)
            cur = cur[seg]
        else:
            return (False, None)
    return (True, cur)


def _check_variable_injection(
    node: "NodeFile", nodes: dict[str, "NodeFile"]
) -> list[Issue]:
    """Deterministic {{scope.field}} resolution per meta.variable-injection.yaml.

    Emits a Pass 2 *warning* (not a block) for an unresolvable token. It is a
    warning rather than a merge gate because single-segment tokens are a
    legitimate authoring-placeholder convention and a hard block would be
    impractical against the existing corpus — see meta.variable-injection.yaml
    failure_behaviour.
    """
    issues: list[Issue] = []
    h = node.header
    crefs = h.get("context_refs", {}) or {}
    for tok in _VAR_TOKEN_RE.findall(node.prose):
        segs = tok.split(".")
        # Single-segment tokens are scene-local narrative placeholders, not
        # structured variables (the spec format is scope.field) — skip them.
        if len(segs) < 2:
            continue
        if len(segs) > 5:
            issues.append(Issue(
                node_id=node.node_id, pass_num=2, field="prose", severity="warn",
                reason=f"variable {{{{{tok}}}}} exceeds the 5-segment depth limit",
            ))
            continue
        scope, rest = segs[0], segs[1:]
        src = None
        if scope == "self":
            src = h
        elif scope == "character":
            ref = h.get("primary_character") or h.get("character")
            src = nodes[ref].header if ref in nodes else None
        elif scope == "primary_character":
            ref = h.get("primary_character")
            src = nodes[ref].header if ref in nodes else None
        elif scope == "secondary_characters":
            src, rest = h.get("secondary_characters", []), rest
        elif scope in ("location", "object"):
            ref = h.get(scope)
            src = nodes[ref].header if ref in nodes else None
        elif scope == "preconditions":
            src = h.get("preconditions", [])
        elif scope == "connections":
            src = h.get("connections", {})
        elif scope in crefs:
            ref = crefs[scope]
            src = nodes[ref].header if ref in nodes else None
        elif scope in h:
            src = {scope: h[scope]}
            rest = [scope] + rest
        if src is None:
            issues.append(Issue(
                node_id=node.node_id, pass_num=2, field="prose", severity="warn",
                reason=(
                    f"unresolved variable {{{{{tok}}}}}: scope '{scope}' is not "
                    f"available in {node.node_type} {node.node_id}"
                ),
            ))
            continue
        ok, _ = _resolve_var_path(src, rest, nodes)
        if not ok:
            issues.append(Issue(
                node_id=node.node_id, pass_num=2, field="prose", severity="warn",
                reason=(
                    f"unresolved variable {{{{{tok}}}}}: path does not resolve "
                    f"against the {scope} source"
                ),
            ))
    return issues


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


# ─── Milestone helpers ────────────────────────────────────────────────────────

def _milestone_parts(s: str) -> list:
    """Split a milestone string into comparable parts."""
    s = s.strip().lstrip("vV")
    parts = []
    for p in re.split(r"[.\-]", s):
        try:
            parts.append((0, int(p)))
        except ValueError:
            parts.append((1, p.lower()))
    return parts


def _milestone_le(a: str, b: str) -> bool:
    """Return True if milestone a is less than or equal to milestone b."""
    return _milestone_parts(a) <= _milestone_parts(b)


def apply_milestone_filter(nodes: dict[str, NodeFile], as_of: str) -> dict[str, NodeFile]:
    """Return nodes with future-milestone nodes' status overridden to stub."""
    result: dict[str, NodeFile] = {}
    for nid, node in nodes.items():
        milestone = node.header.get("milestone")
        if milestone and not _milestone_le(str(milestone), as_of):
            new_header = {k: v for k, v in node.header.items()
                          if k not in ("world_change", "outcomes")}
            new_header["status"] = "stub"
            result[nid] = dc_replace(node, header=new_header)
        else:
            result[nid] = node
    return result
