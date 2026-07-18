"""A BR ID is an identity — BR-G17.

`extract_br_ids_from_catalog` parses the catalogue's BR IDs into a `set`. A set does
not collide duplicates, it absorbs them: two rows claiming the same ID become one
rule that has silently inherited the other's fixture, the coverage report says
covered, and nothing exercises it. The run stays green and the only symptom is a
total that quietly drops.

That is not hypothetical. During the ADR 0007 rename, BR-M1..BR-M7 were renamed to
BR-C1..BR-C7 without noticing BR-C was already Category 8 (Connection Governance,
eight ACTIVE rules with live fixtures). Seven IDs merged into seven existing ones,
`validate.py --test` reported PASS, and the machine-enforced count fell 85 -> 78 with
nothing naming the cause.

These tests fail when a duplicate BR ID is parsed as anything other than fatal.
"""
from pathlib import Path

import pytest

from nsm.check_rule_coverage import (
    DuplicateRuleIdError,
    extract_br_ids_from_catalog,
)

_ROOT = Path(__file__).resolve().parent.parent
_CATALOG = _ROOT / "docs" / "BUSINESS-RULES.md"


# The catalogue's real shape: an ID cell, then cells, then a Status cell.
_ROW = "| {br_id} | some rule | `source` | block | some condition | `test.some-fixture` | ACTIVE |\n"


def _catalog(*br_ids: str) -> str:
    """A minimal catalogue: one `## Category` table, which is where rules are defined."""
    header = (
        "## Category 1 - Schema Conformance (Pass 1)\n\n"
        "| BR ID | Rule | Source | Severity | Condition | Fixture | Status |\n"
        "|---|---|---|---|---|---|---|\n"
    )
    return header + "".join(_ROW.format(br_id=b) for b in br_ids)


def test_live_catalogue_has_no_duplicate_ids():
    """The committed catalogue parses — the regression this rule exists to prevent."""
    all_ids, machine_ids, gap_ids = extract_br_ids_from_catalog(_CATALOG)
    assert all_ids, "no BR IDs parsed from the catalogue at all"


def test_duplicate_id_is_fatal(tmp_path):
    """Two rows claiming one ID halt the parse — they never merge (BR-G17)."""
    path = tmp_path / "BUSINESS-RULES.md"
    path.write_text(_catalog("BR-S1", "BR-S2", "BR-S1"), encoding="utf-8")

    with pytest.raises(DuplicateRuleIdError) as exc:
        extract_br_ids_from_catalog(path)

    assert "BR-S1" in str(exc.value), "the error must name the offending ID"
    assert "BR-S2" not in str(exc.value), "only the duplicated ID should be reported"


def test_error_names_every_claiming_row(tmp_path):
    """A duplicate is not findable without the line numbers that claim it."""
    path = tmp_path / "BUSINESS-RULES.md"
    path.write_text(_catalog("BR-S1", "BR-S1"), encoding="utf-8")

    with pytest.raises(DuplicateRuleIdError) as exc:
        extract_br_ids_from_catalog(path)

    message = str(exc.value)
    # Heading + blank + header + separator occupy lines 1-4; rows land on 5 and 6.
    assert "5" in message and "6" in message, (
        f"error must name the line of every claiming row; got: {message}"
    )


def test_multiple_distinct_duplicates_all_reported(tmp_path):
    """Fixing one duplicate should not reveal the next one build-by-build."""
    path = tmp_path / "BUSINESS-RULES.md"
    path.write_text(_catalog("BR-S1", "BR-S1", "BR-G4", "BR-G4"), encoding="utf-8")

    with pytest.raises(DuplicateRuleIdError) as exc:
        extract_br_ids_from_catalog(path)

    message = str(exc.value)
    assert "BR-S1" in message and "BR-G4" in message


def test_gap_summary_cross_reference_is_not_a_duplicate(tmp_path):
    """A rule listed again outside a Category table is a cross-reference, not a collision.

    The live catalogue does exactly this: BR-S10 and BR-S11 are defined in Category 1
    and listed again in the Gap Summary. Treating that as a duplicate would make the
    document unable to summarise itself.
    """
    path = tmp_path / "BUSINESS-RULES.md"
    path.write_text(
        _catalog("BR-S10", "BR-S11")
        + "\n## Gap Summary\n\n| BR ID | Rule | Category | Blocking? | Path to Active |\n"
        "|---|---|---|---|---|\n"
        "| BR-S10 | some rule | Schema | No (warn) | Pass 1 check not yet implemented |\n",
        encoding="utf-8",
    )

    all_ids, _, _ = extract_br_ids_from_catalog(path)
    assert all_ids == {"BR-S10", "BR-S11"}


def test_distinct_ids_sharing_a_prefix_are_not_duplicates(tmp_path):
    """BR-C1 and BR-CT1 are different rules — the check is on the ID, not the prefix."""
    path = tmp_path / "BUSINESS-RULES.md"
    path.write_text(_catalog("BR-C1", "BR-CT1", "BR-C8"), encoding="utf-8")

    all_ids, _, _ = extract_br_ids_from_catalog(path)
    assert all_ids == {"BR-C1", "BR-CT1", "BR-C8"}
