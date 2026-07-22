#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
NSM Validator — shared-utilities façade.

Historically one 785-line module; now a re-export surface over four modules
split by concern, so every existing `from ._common import ...` keeps working:

    _root.py       universe root resolution (BR-G12)
    _meta.py       meta-file registries and loaders (BR-G11, BR-G16, BR-S17)
    _header.py     node header field accessors + milestone filter
    _variables.py  {{scope.field}} variable resolution (Pass 2)

New code should import from the concern module directly; this façade exists so
old importers never notice the split. Tests that monkeypatch module globals
(caches, _NSM_DIR) must patch the implementing module, not this façade.
"""

# TYPE_PREFIXES and _infer_type_from_filename are defined beside the parser,
# which is the first thing that needs them and cannot import from here.
from ._node_io import Issue, NodeFile, TYPE_PREFIXES, _infer_type_from_filename

from ._root import (
    CONFIG_FILENAME,
    PathEscapeError,
    UniverseRootError,
    _find_config,
    _is_within,
    _root_from_config,
    confine,
    report_root_error,
    resolve_root_or_exit,
    resolve_universes_dir,
    try_resolve_root,
)

from ._meta import (
    _NSM_DIR,
    MetaFileError,
    _load_yaml_sections,
    _load_yaml_sections_iter,
    GATE_OVERRIDE_KEYS,
    _get_gate_rules,
    gate_severity,
    CONNECTION_NON_GRAPH_KEYS,
    _get_pass1_required,
    _get_pass1_warn_required,
    _load_schema_enums,
    _get_valid_statuses,
    _get_valid_universe_roles,
    _get_valid_rule_categories,
    _get_valid_review_frequencies,
    _load_valid_scene_types,
    _load_enum_enforcement,
    _get_enum_values,
    _resolve_enum_targets,
    _load_valid_connection_types,
    _load_emotion_vocabulary,
    _load_genre_profiles,
    _get_genre_profile,
    _load_check_override_keys,
    _apply_genre_override,
    _load_instrumentation_registry,
)

from ._header import (
    _get_story_scenes,
    _get_connections,
    _get_scene_types,
    _get_valid_coverage_roles,
    _get_coverage_roles,
    _get_preconditions,
    _get_rules_in_effect,
    _get_depends_on,
    _get_outcome_ids,
    _is_typed_precondition,
    normalize_outcome_id,
    _milestone_parts,
    _milestone_le,
    apply_milestone_filter,
)

from ._variables import (
    _resolve_var_path,
    _check_variable_injection,
)
