"""The bug-hunt repro gate.

Every test in `test_bughunt_repro.py` asserts the **correct** behaviour of a defect
found during the 2026-07-21 sweep. They therefore FAIL while the bug is unfixed, which
is what makes them proof rather than opinion. They are skipped by default so the normal
suite stays green:

    # run the repros (they should fail)
    STORYCOMPLETE_BUGHUNT=1 python -m pytest tests/test_bughunt_repro.py -v

    # normal suite (repros skipped, everything green)
    python -m pytest tests/ -q

**The fixer un-gates as they go.** Per bug: run its repro with the gate on and watch it
fail, apply the fix, watch it pass, then delete the `@bughunt` decorator from that test
only. The test becomes a permanent regression test and the bug cannot come back
silently. That un-gating step is the entire reason the gate exists.

Remediation document: docs/plans/bug-hunt-remediation-2026-07-21.md
"""

import os

import pytest

GATE_VAR = "STORYCOMPLETE_BUGHUNT"


def enabled() -> bool:
    return os.getenv(GATE_VAR) == "1"


bughunt = pytest.mark.skipif(
    not enabled(),
    reason=f"bug-hunt repro — asserts correct behaviour, fails until fixed ({GATE_VAR}=1 to run)",
)
