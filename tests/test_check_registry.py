"""Drift checks for the pass check registries.

PASS1_CHECKS and PASS3_CHECKS are the passes — run_pass1/run_pass3 iterate them.
Each row names the fixture(s) that exercise it, which is what makes the wiring
provable rather than conventional: a row whose fixture does not exist is a check
the corpus cannot catch regressing, and this file fails before that state merges.
"""
from pathlib import Path

from nsm._pass1 import PASS1_CHECKS
from nsm._pass3 import PASS3_CHECKS
from nsm.validate import TEST_DIR, _PASSES


def _rows():
    yield from (("pass1", r) for r in PASS1_CHECKS)
    yield from (("pass3", r) for r in PASS3_CHECKS)


def test_every_declared_fixture_exists():
    missing = []
    for which, (name, fixtures, _scope, _invoke) in _rows():
        for fx in fixtures:
            if not (TEST_DIR / fx / "expected.yaml").exists():
                missing.append(f"{which}:{name} -> {fx}")
    assert not missing, f"registry rows naming absent fixtures: {missing}"


def test_every_row_declares_at_least_one_fixture():
    bare = [f"{w}:{r[0]}" for w, r in _rows() if not r[1]]
    assert not bare, f"registry rows with no exercising fixture: {bare}"


def test_row_names_are_unique_per_pass():
    for which, table in (("pass1", PASS1_CHECKS), ("pass3", PASS3_CHECKS)):
        names = [r[0] for r in table]
        assert len(names) == len(set(names)), f"duplicate row names in {which}"


def test_every_row_is_invocable():
    """Every row carries a callable — except the rows run_pass* invokes by name
    (documented in the table), which must actually be special-cased there."""
    import inspect
    from nsm import _pass1
    by_name = {"ratified"}
    for which, (name, _fx, _scope, invoke) in _rows():
        if invoke is None:
            assert name in by_name, f"{which}:{name} has no invoke and no special case"
            src = inspect.getsource(_pass1.run_pass1)
            assert f'_name == "{name}"' in src
        else:
            assert callable(invoke)


def test_pass_table_is_ordered_and_gated():
    """The orchestrator's pass table: numbers ascend, every gate precedes its pass."""
    nums = [num for num, _key, _gates, _run in _PASSES]
    assert nums == sorted(nums)
    seen: set[int] = set()
    for num, _key, gates, _run in _PASSES:
        assert all(g in seen for g in gates), f"pass {num} gates on a later pass"
        seen.add(num)
