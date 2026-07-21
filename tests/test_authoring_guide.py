"""Drift fixture for the generated authoring guide — BR-G10.

docs/AUTHORING-GUIDE.generated.md is derived from the meta files. A schema change
that is not followed by `python tools/nsm_context.py guide` leaves authors reading a
stale field reference, which is worse than no reference: it is wrong with authority.

These tests fail when the committed guide no longer matches what the current meta
files produce.
"""
from pathlib import Path

import pytest

from tools.nsm_context import GUIDE_PATH, render_guide, _meta

_ROOT = Path(__file__).resolve().parent.parent


def _committed() -> str:
    return GUIDE_PATH.read_text(encoding="utf-8")


def test_guide_is_committed():
    assert GUIDE_PATH.exists(), (
        f"{GUIDE_PATH} is missing. Generate it with: python tools/nsm_context.py guide"
    )


def test_guide_matches_meta_files():
    """The committed guide is byte-identical to a fresh render — BR-G10."""
    assert _committed() == render_guide(), (
        "docs/AUTHORING-GUIDE.generated.md is stale — it no longer matches the meta "
        "files it derives from. Regenerate it with: python tools/nsm_context.py guide"
    )


def test_render_is_deterministic():
    """No timestamps, no ordering nondeterminism — the drift check depends on this."""
    assert render_guide() == render_guide()


def test_guide_declares_current_schema_version():
    """The guide states the schema version it was generated from."""
    version = _meta("meta.schema.yaml")["version"]
    assert f"schema v{version}" in _committed()


def test_guide_covers_every_node_type():
    guide = _committed()
    for node_type in ("scene", "story", "character", "location", "object",
                      "rule", "condition", "universe"):
        assert f"### `{node_type}`" in guide, f"node type {node_type} missing from guide"


def test_guide_covers_every_connection_type():
    conns = _meta("meta.connection-types.yaml")["connection_types"]
    guide = _committed()
    for name in conns:
        assert f"`{name}`" in guide, f"connection type {name} missing from guide"


def test_guide_lists_every_required_narrative_section():
    """Every declared prose heading reaches the guide — the coverage half of BR-G10.

    The byte-identity test above catches a guide that fell behind the meta files. It
    cannot catch a guide that never rendered a schema element in the first place: a
    render omitting `required_narrative_sections` entirely stays byte-identical to
    itself forever. That is exactly how these headings went undocumented while seven
    node types declared them.
    """
    node_types = _meta("meta.schema.yaml")["node_types"]
    guide = _committed()
    declared = False
    for ntype, spec in node_types.items():
        for section in (spec or {}).get("required_narrative_sections") or []:
            declared = True
            assert f"`{section}`" in guide, (
                f"{ntype} declares required narrative section {section!r} and the "
                f"guide never mentions it. Regenerate: python tools/nsm_context.py guide"
            )
    assert declared, "no node type declares required_narrative_sections — test is vacuous"


def test_guide_does_not_claim_prose_sections_are_enforced():
    """No pass reads `required_narrative_sections`; the guide must not imply one does.

    Delete this test in the same change that adds the check, not before. Until then a
    field reference promising enforcement nobody wrote is the BR-G10 failure mode with
    extra steps — wrong, with authority.
    """
    from nsm import _pass1, _pass2, _pass3
    for module in (_pass1, _pass2, _pass3):
        source = Path(module.__file__).read_text(encoding="utf-8")
        assert "required_narrative_sections" not in source, (
            f"{module.__name__} now reads required_narrative_sections. The guide still "
            f"renders it as unenforced — update render_guide() and drop this test."
        )


def test_guide_lists_every_enum_value():
    enums = _meta("meta.schema.yaml")["enum_values"]
    guide = _committed()
    for enum_name, values in enums.items():
        for value in values:
            assert f"`{value}`" in guide, (
                f"enum value {enum_name}.{value} missing from guide"
            )
