"""Enum registry drift detection — BR-G13.

BR-S17 makes Pass 1 enforce every controlled vocabulary the schema declares, and it does
so generically: the checker reads meta.schema.yaml § enum_enforcement (which fields have a
vocabulary) and § enum_values (what the vocabulary is). One table, one check, no per-field
code to forget to write.

That consolidation buys the closure property at the cost of a mirror. Three vocabularies
are *defined* somewhere other than enum_values, because the defining file carries semantics
the checker does not need but authors do:

    story_type, scene_type  <- meta.story-taxonomy.yaml   (INVEST/SPIDR gating, Propp spine)
    outcome_type            <- meta.domain-vocabulary.yaml (prose definition of each term)

These tests are what stop the mirror rotting. Without them, registering a new story type in
the taxonomy and forgetting to mirror it into enum_values would not fail the build — it
would silently block every universe that adopted the new type, and the error would name the
schema rather than the taxonomy the author had just edited.

The failure this whole rule exists to prevent is a vocabulary nothing enforces, so the last
test here is the important one: every field that declares a vocabulary must appear in the
enforcement table.
"""
from pathlib import Path

import pytest

from nsm._common import _load_enum_enforcement, _load_schema_enums, _load_yaml_sections

_ROOT = Path(__file__).resolve().parent.parent
_NSM = _ROOT / "nsm"


def _enum(key: str) -> set:
    return set(_load_schema_enums().get(key) or [])


def _taxonomy() -> dict:
    return _load_yaml_sections(_NSM / "meta.story-taxonomy.yaml")


def test_story_type_registry_mirrors_taxonomy():
    """enum_values.story_type must be exactly the taxonomy's registered story types."""
    declared = set((_taxonomy().get("story_types") or {}).keys())
    mirrored = _enum("story_type")

    assert declared, "meta.story-taxonomy.yaml declares no story_types"
    assert mirrored == declared, (
        "enum_values.story_type has drifted from meta.story-taxonomy.yaml.\n"
        f"  in taxonomy, missing from enum_values: {sorted(declared - mirrored)}\n"
        f"  in enum_values, missing from taxonomy: {sorted(mirrored - declared)}\n"
        "Pass 1 reads enum_values (BR-S17). A story type registered in the taxonomy but "
        "not mirrored here blocks every universe that uses it, citing the schema rather "
        "than the file you edited."
    )


def test_scene_type_registry_mirrors_taxonomy():
    """enum_values.scene_type must be exactly the taxonomy's registered scene types."""
    declared = set((_taxonomy().get("scene_types") or {}).keys())
    mirrored = _enum("scene_type")

    assert declared, "meta.story-taxonomy.yaml declares no scene_types"
    assert mirrored == declared, (
        "enum_values.scene_type has drifted from meta.story-taxonomy.yaml.\n"
        f"  in taxonomy, missing from enum_values: {sorted(declared - mirrored)}\n"
        f"  in enum_values, missing from taxonomy: {sorted(mirrored - declared)}"
    )


def test_outcome_type_registry_mirrors_domain_vocabulary():
    """enum_values.outcome_type must be exactly the domain vocabulary's declared values."""
    vocab = _load_yaml_sections(_NSM / "meta.domain-vocabulary.yaml")
    declared = set((vocab.get("outcome_type") or {}).get("values") or [])
    mirrored = _enum("outcome_type")

    assert declared, "meta.domain-vocabulary.yaml declares no outcome_type values"
    assert mirrored == declared, (
        "enum_values.outcome_type has drifted from meta.domain-vocabulary.yaml.\n"
        f"  in vocabulary, missing from enum_values: {sorted(declared - mirrored)}\n"
        f"  in enum_values, missing from vocabulary: {sorted(mirrored - declared)}\n"
        "cov.signal-reaction-symmetry only recognises the literal value 'signal'. An "
        "outcome_type the checker cannot read does not merely go unvalidated — it "
        "disables the symmetry check for that outcome while the universe reports clean."
    )


def test_every_enforced_field_names_a_real_registry():
    """Each enum_enforcement row must point at a vocabulary that exists in enum_values."""
    for entry in _load_enum_enforcement():
        key = entry.get("enum")
        assert key, f"enum_enforcement row for field '{entry.get('field')}' declares no enum"
        assert _enum(key), (
            f"enum_enforcement row for field '{entry.get('field')}' points at "
            f"enum_values.{key}, which does not exist or is empty. The checker skips an "
            f"unresolvable registry rather than failing every node, so this row would "
            f"enforce nothing — silently."
        )


def test_every_enforcement_row_is_well_formed():
    """Rows must declare the node types and severity the checker reads off them."""
    valid_severities = {"block", "warn", "inform"}
    for entry in _load_enum_enforcement():
        field = entry.get("field")
        assert entry.get("node_types"), f"row '{field}' declares no node_types"
        assert entry.get("severity") in valid_severities, (
            f"row '{field}' declares severity {entry.get('severity')!r}; "
            f"must be one of {sorted(valid_severities)}"
        )


def test_no_declared_vocabulary_goes_unenforced():
    """The closure property (BR-S17): every vocabulary in enum_values is enforced.

    This is the test that stops the original defect recurring. Adding a vocabulary to
    enum_values and forgetting to add its enforcement row would reproduce exactly the
    condition BR-S17 was written to eliminate: a field whose legal values are documented,
    whose illegal values are accepted, and whose author is told the universe is clean.
    """
    enforced = {entry.get("enum") for entry in _load_enum_enforcement()}
    declared = set(_load_schema_enums().keys())

    unenforced = declared - enforced
    assert not unenforced, (
        f"enum_values declares vocabularies that no enum_enforcement row checks: "
        f"{sorted(unenforced)}.\n"
        "A declared vocabulary with no enum check is worse than no vocabulary: the "
        "validator's silence is read as approval. Add a row to enum_enforcement naming "
        "the field, the node types it applies to, and this registry key."
    )


def test_assertion_type_registry_mirrors_the_documented_assertion_types():
    """enum_values.assertion_type must be exactly the types the universe node documents.

    BUG-A13: Pass 4's dispatch had no `else`, so a type the dispatch did not handle was
    skipped. The vocabulary is enforced by BR-S17 now, which makes this mirror what keeps
    a documented type from being rejected, or a rejected one from being documented.
    """
    universe = _load_yaml_sections(_NSM / "meta.schema.yaml")["node_types"]["universe"]
    documented = set(
        universe["optional_header_fields"]["assertions"]["assertion_types"].keys()
    )
    assert documented, "meta.schema.yaml documents no universe assertion_types"
    assert _enum("assertion_type") == documented, (
        f"enum_values.assertion_type has drifted from the universe node's documented "
        f"assertion_types: {sorted(_enum('assertion_type') ^ documented)}"
    )


def test_every_registered_assertion_type_has_a_pass4_branch():
    """The inverse drift: a registered type Pass 4 would hit its `else` on."""
    import inspect

    from nsm import _pass4

    src = inspect.getsource(_pass4.run_pass_4)
    unhandled = [t for t in sorted(_enum("assertion_type")) if f'atype == "{t}"' not in src]
    assert not unhandled, f"registered assertion types with no Pass 4 branch: {unhandled}"
