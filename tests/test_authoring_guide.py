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


def test_guide_lists_every_enum_value():
    enums = _meta("meta.schema.yaml")["enum_values"]
    guide = _committed()
    for enum_name, values in enums.items():
        for value in values:
            assert f"`{value}`" in guide, (
                f"enum value {enum_name}.{value} missing from guide"
            )
