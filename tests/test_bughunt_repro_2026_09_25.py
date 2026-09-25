"""Bug-hunt repro tests — 2026-09-25 targeted sweep (nsm/_variables.py + its Pass 2 neighbour).

Each test asserts the **correct** behaviour of a defect that is live today, so each
FAILS while its bug is unfixed. Skipped unless `STORYCOMPLETE_BUGHUNT=1`.

    STORYCOMPLETE_BUGHUNT=1 python -m pytest tests/test_bughunt_repro_2026_09_25.py -v
    python -m pytest tests/ -q          # repros skipped, suite green

The fixer un-gates as they go: fail -> fix -> pass -> delete `@bughunt` from that test.

Remediation document: docs/plans/bug-hunt-remediation-2026-09-25.md

No module-level `BUSINESS_RULES` declaration, deliberately (see the 2026-08-28 file).
"""

import pytest

from tests.bughunt_gate import bughunt
from tests.test_bughunt_repro_2026_08_28 import _scene, _support, _validate


def _validate_or_fail(files: dict, what: str) -> None:
    try:
        _validate(files)
    except (TypeError, AttributeError, KeyError, IndexError) as exc:
        pytest.fail(
            "%s raised %r instead of producing a finding — the merge gate dies with a "
            "traceback rather than telling the author what is wrong" % (what, exc)
        )


# ─── BUG-B01 · a malformed context_refs crashes variable resolution ──────────
# `_check_variable_injection` does `crefs = h.get("context_refs", {}) or {}` and then
# `scope in crefs` / `nodes[crefs[scope]]` with no shape check. context_refs is not in
# the schema, so nothing upstream validates it. A list, a string, or a dict whose value
# is not a string ID all raise TypeError the moment prose holds a `{{foo.x}}` token
# whose scope matches. Without the token the same header validates fine.

@bughunt
@pytest.mark.parametrize("context_refs", [
    pytest.param(["foo"], id="list"),
    pytest.param("foo", id="string"),
    pytest.param({"foo": ["character.c"]}, id="list-value"),
])
def test_malformed_context_refs_is_a_finding_not_a_traceback(context_refs):
    files = _support()
    files["scene.x.md"] = _scene("x", context_refs=context_refs).replace(
        "Body.", "Body {{foo.name}} end.")
    _validate_or_fail(files, "context_refs=%r with a {{foo.name}} token" % (context_refs,))


# ─── BUG-B02 · a non-string scene reference crashes Pass 2 ───────────────────
# `_p2_check_scene_refs` (nsm/_pass2.py:132-137) does `ref not in nodes` on the raw header
# value. A list or dict is unhashable, so `"location": ["location.l"]` raises TypeError.
# Reproduces with no prose token at all, so it is independent of BUG-B01.

@bughunt
@pytest.mark.parametrize("field,value", [
    pytest.param("location", ["location.l"], id="location-list"),
    pytest.param("object", {"id": "object.o"}, id="object-dict"),
    pytest.param("primary_character", ["character.c"], id="primary_character-list"),
])
def test_non_string_scene_reference_is_a_finding_not_a_traceback(field, value):
    files = _support()
    files["scene.x.md"] = _scene("x", **{field: value})
    _validate_or_fail(files, "%s=%r" % (field, value))
