"""Ratification — the canonicalization contract and the nsm-ratify write path (BR-S19).

The canonicalization is fixed permanently: changing it breaks every signature ever
written, with a failure that gives no hint why. These tests pin the contract's
observable properties rather than a specific digest value — the fixture
(nsm/test/test.stale-ratification-signature) pins an actual digest, so a contract
change fails there too, loudly.
"""
from pathlib import Path

import pytest

from nsm._canonical import (
    UNHASHED_HEADER_FIELDS,
    CanonicalizationError,
    canonicalize,
    content_hash,
)
from nsm._ratify import sign, unsign
from nsm._node_io import parse_node
from nsm._pass1 import run_pass1
from nsm._node_io import load_nodes

_ROOT = Path(__file__).resolve().parent.parent

NODE = """```json
{
  "id": "object.example",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "test"
}
```

# Object: Example

Some prose the human read.
"""


# ─── The canonicalization contract ───────────────────────────────────────────

def test_excluded_fields_are_exactly_ratified_sealed_and_status():
    """The exclusion list is part of the permanent contract.

    All three are excluded for one of two reasons: a hash cannot include itself
    (`ratified`, `sealed`), or the field carries no content (`status`).
    """
    assert set(UNHASHED_HEADER_FIELDS) == {"ratified", "sealed", "status"}


def test_adding_sealed_to_the_exclusion_list_moved_no_existing_hash(monkeypatch):
    """ADR 0006 forbids changing the canonicalization because it breaks every signature
    ever written. Adding an exclusion is not that change: the exclusion is a dict filter,
    so a node that does not carry the key hashes identically before and after.

    This is the guarantee, run against the real canonicalizer with the pre-v1.16
    exclusion list restored — every node in the corpus, and every signature in every
    consuming repo, is in exactly this position.
    """
    import nsm._canonical as canonical

    after = content_hash(NODE)
    monkeypatch.setattr(canonical, "UNHASHED_HEADER_FIELDS", ("ratified", "status"))
    before = content_hash(NODE)
    assert before == after, (
        "adding `sealed` to the exclusion list moved the hash of a node that does not "
        "carry the field — that would break every signature ever written"
    )


def test_no_corpus_node_carries_a_sealed_field():
    """The no-op argument holds only while nothing else declares the field. If a node
    ever does, its hash moved when v1.16 landed, and this test says so."""
    from nsm._node_io import load_nodes
    from nsm._root import resolve_universes_dir

    root = resolve_universes_dir(_ROOT)
    carrying = [
        nid
        for universe in sorted(p for p in root.iterdir() if p.is_dir())
        for nid, node in load_nodes(universe).items()
        if "sealed" in (node.header or {}) and node.node_type != "eval_result"
    ]
    assert not carrying, f"non-eval_result nodes declaring `sealed`: {carrying}"


def test_sealed_is_excluded_from_its_own_hash():
    """The whole point: a node can record its own content hash inside itself."""
    sealed = NODE.replace(
        '"owned_by": "test"',
        '"owned_by": "test", "sealed": { "on": "2026-07-18", "sha": "abc" }',
    )
    assert content_hash(NODE) == content_hash(sealed)


def test_ratified_block_does_not_change_hash():
    signed = NODE.replace(
        '"owned_by": "test"',
        '"owned_by": "test",\n  "ratified": { "by": "X", "on": "2026-07-17", "sha": "abc" }',
    )
    assert content_hash(NODE) == content_hash(signed)


def test_status_flip_does_not_change_hash():
    assert content_hash(NODE) == content_hash(NODE.replace('"active"', '"draft"'))


def test_content_edit_changes_hash():
    assert content_hash(NODE) != content_hash(NODE.replace("Some prose", "Other prose"))


def test_header_edit_changes_hash():
    assert content_hash(NODE) != content_hash(NODE.replace('"1.0"', '"1.1"'))


def test_header_reformatting_does_not_change_hash():
    """Key order and spacing are insignificant — the header is parsed and key-sorted."""
    reordered = NODE.replace(
        '"id": "object.example",\n  "type": "object"',
        '"type": "object",\n  "id": "object.example"',
    )
    assert content_hash(NODE) == content_hash(reordered)


def test_crlf_and_trailing_whitespace_do_not_change_hash():
    assert content_hash(NODE) == content_hash(NODE.replace("\n", "\r\n"))
    assert content_hash(NODE) == content_hash(NODE.replace("read.\n", "read.   \n"))
    assert content_hash(NODE) == content_hash(NODE + "\n\n\n")


def test_preamble_before_header_changes_hash():
    """Text in front of the fence is content — a hash that ignored it would let an
    edit land before a signed header without rotting the signature."""
    assert content_hash(NODE) != content_hash("Injected preamble.\n\n" + NODE)


def test_unparseable_file_cannot_be_canonicalized():
    with pytest.raises(CanonicalizationError):
        canonicalize("# no header here\n")
    with pytest.raises(CanonicalizationError):
        canonicalize("```json\n{ broken,, }\n```\nbody\n")


def test_canonical_form_is_deterministic():
    assert canonicalize(NODE) == canonicalize(NODE)


# ─── The write path ──────────────────────────────────────────────────────────

def _write_node(tmp_path: Path) -> Path:
    p = tmp_path / "object.example.md"
    p.write_text(NODE, encoding="utf-8")
    return p


# No `@pytest.mark.scene` markers below: scene.node-ratified and
# scene.stale-signature-detected were deprecated when ratification was disabled
# (2026-09-24), and a covering test naming a retired scene is a manifest entry the
# Continuity plan no longer contains.

def test_sign_writes_matching_signature(tmp_path):
    p = _write_node(tmp_path)
    sha = sign(p, by="Tester", on="2026-07-17")
    node = parse_node(p)
    assert node.header["ratified"] == {"by": "Tester", "on": "2026-07-17", "sha": sha}
    assert content_hash(p.read_text(encoding="utf-8")) == sha


def test_sign_is_idempotent_on_content(tmp_path):
    p = _write_node(tmp_path)
    assert sign(p, by="A", on="2026-07-16") == sign(p, by="B", on="2026-07-17")


def test_sign_preserves_body_bytes(tmp_path):
    p = _write_node(tmp_path)
    sign(p, by="Tester", on="2026-07-17")
    assert p.read_text(encoding="utf-8").endswith("Some prose the human read.\n")


def test_unsign_removes_block(tmp_path):
    p = _write_node(tmp_path)
    sign(p, by="Tester", on="2026-07-17")
    assert unsign(p) is True
    assert "ratified" not in parse_node(p).header
    assert unsign(p) is False  # not signed -> nothing to remove, reported honestly


# ─── Disabled (2026-09-24): signatures are accepted, reported, never verified ─

def _issues_for(tmp_path):
    return run_pass1(load_nodes(tmp_path))


def _edited_after_signing(tmp_path) -> Path:
    p = _write_node(tmp_path)
    sign(p, by="Tester", on="2026-07-17")
    p.write_text(p.read_text(encoding="utf-8") + "\nEdited after approval.\n",
                 encoding="utf-8")
    return p


def test_ratification_is_disabled():
    """The switch is the decision. Flipping it back is a decision too, and BUG-A14
    must be fixed first — see nsm/_pass1.py."""
    from nsm._pass1 import RATIFICATION_ENABLED
    assert RATIFICATION_ENABLED is False


def test_an_edit_to_a_signed_node_is_not_a_finding_while_disabled(tmp_path):
    """The chore this decision removes: editing a signed node no longer blocks."""
    _edited_after_signing(tmp_path)
    assert not [i for i in _issues_for(tmp_path) if i.severity == "block"]


def test_an_unverifiable_block_is_not_a_finding_while_disabled(tmp_path):
    p = tmp_path / "object.bad.md"
    p.write_text(NODE.replace(
        '"owned_by": "test"', '"owned_by": "test",\n  "ratified": "yes"'
    ).replace("object.example", "object.bad"), encoding="utf-8")
    assert not [i for i in _issues_for(tmp_path) if i.severity == "block"]


def test_carried_signatures_are_reported_as_not_verified(tmp_path):
    """Accepted input that is not enforced says so (ADR 0002): one inform, on the
    universe node, counting every block present — stale or not, since nothing checks."""
    _edited_after_signing(tmp_path)
    (tmp_path / "universe.t.md").write_text(
        '```json\n{"id": "universe.t", "type": "universe", "version": "1.0",\n'
        ' "status": "active", "owned_by": "t", "genre": "product-spec",\n'
        ' "universe_role": "test-fixture"}\n```\n', encoding="utf-8")
    informs = [i for i in _issues_for(tmp_path)
               if i.rule_id == "schema.ratification-disabled"]
    assert len(informs) == 1
    assert informs[0].severity == "inform" and informs[0].node_id == "universe.t"
    assert "1 of 2 nodes carry a ratified block" in informs[0].reason
    assert not [i for i in _issues_for(tmp_path)
                if i.rule_id == "schema.ratification-coverage"]


def test_no_not_verified_inform_when_no_node_carries_a_block(tmp_path):
    _write_node(tmp_path)
    (tmp_path / "universe.t.md").write_text(
        '```json\n{"id": "universe.t", "type": "universe", "version": "1.0",\n'
        ' "status": "active", "owned_by": "t", "genre": "product-spec",\n'
        ' "universe_role": "test-fixture"}\n```\n', encoding="utf-8")
    assert not [i for i in _issues_for(tmp_path) if "ratif" in (i.rule_id or "")]


def test_nsm_ratify_says_the_signature_is_not_checked(tmp_path, monkeypatch, capsys):
    """Signing still works; the signer does not let its user believe it is enforced."""
    from nsm import _ratify
    _write_node(tmp_path)
    monkeypatch.setattr("sys.argv", ["nsm-ratify", "object.example", "--by", "T",
                                     "--path", str(tmp_path)])
    assert _ratify.main() == 0
    out = capsys.readouterr()
    assert "signed object.example" in out.out
    assert "ratification is disabled" in out.err


# ─── The check (BR-S19) as it would return — switch forced on ─────────────────
# The check is kept, not removed, so re-enabling must work. Every test below runs with
# RATIFICATION_ENABLED patched to True; together they are the contract a re-enable
# restores.

@pytest.fixture(autouse=False)
def enabled(monkeypatch):
    import nsm._pass1 as pass1
    monkeypatch.setattr(pass1, "RATIFICATION_ENABLED", True)


def _signed_universe(tmp_path) -> Path:
    p = _write_node(tmp_path)
    sign(p, by="Tester", on="2026-07-17")
    (tmp_path / "universe.t.md").write_text(
        '```json\n{"id": "universe.t", "type": "universe", "version": "1.0",\n'
        ' "status": "active", "owned_by": "t", "genre": "product-spec",\n'
        ' "universe_role": "test-fixture"}\n```\n', encoding="utf-8")
    return p


def test_valid_signature_is_silent(enabled, tmp_path):
    """A signature that still matches its node produces no finding at all."""
    _signed_universe(tmp_path)
    assert not [i for i in _issues_for(tmp_path) if i.severity == "block"]


def test_signature_coverage_is_reported_as_an_inform(enabled, tmp_path):
    """The engine reports N of M signed; whether that number is acceptable is policy."""
    _signed_universe(tmp_path)
    informs = [i for i in _issues_for(tmp_path)
               if i.rule_id == "schema.ratification-coverage"]
    assert len(informs) == 1 and "1 of 2 nodes signed" in informs[0].reason


def test_stale_signature_blocks(enabled, tmp_path):
    p = _write_node(tmp_path)
    sign(p, by="Tester", on="2026-07-17")
    p.write_text(p.read_text(encoding="utf-8") + "\nEdited after approval.\n",
                 encoding="utf-8")
    blocks = [i for i in _issues_for(tmp_path)
              if i.rule_id == "schema.stale-ratification-signature"]
    assert len(blocks) == 1
    assert blocks[0].field == "ratified.sha" and blocks[0].severity == "block"


def test_unsigned_node_is_not_a_finding(enabled, tmp_path):
    _write_node(tmp_path)
    assert not [i for i in _issues_for(tmp_path)
                if "ratif" in i.field or "ratif" in (i.rule_id or "")]


def test_matching_signature_produces_no_staleness_finding(enabled, tmp_path):
    """The check speaks only when the record and the content disagree."""
    _signed_universe(tmp_path)
    assert not [i for i in _issues_for(tmp_path)
                if i.rule_id == "schema.stale-ratification-signature"]


def test_resigning_the_edited_node_clears_the_block(enabled, tmp_path):
    """A fresh sha over the current content restores the claim to truth.

    The scene declared this outcome and nothing exercised it — found by tagging.
    """
    p = _write_node(tmp_path)
    sign(p, by="Tester", on="2026-07-17")
    p.write_text(p.read_text(encoding="utf-8") + "\nEdited after approval.\n",
                 encoding="utf-8")
    assert [i for i in _issues_for(tmp_path)
            if i.rule_id == "schema.stale-ratification-signature"]

    sign(p, by="Tester", on="2026-07-18")
    assert not [i for i in _issues_for(tmp_path)
                if i.rule_id == "schema.stale-ratification-signature"]


def test_unverifiable_block_blocks(enabled, tmp_path):
    p = tmp_path / "object.bad.md"
    p.write_text(NODE.replace(
        '"owned_by": "test"', '"owned_by": "test",\n  "ratified": "yes"'
    ).replace("object.example", "object.bad"), encoding="utf-8")
    blocks = [i for i in _issues_for(tmp_path) if i.severity == "block"]
    assert len(blocks) == 1 and blocks[0].field == "ratified"


def test_no_inform_when_nothing_is_signed(enabled, tmp_path):
    """Adoption is additive: a universe that has not opted in gets no new output."""
    _write_node(tmp_path)
    (tmp_path / "universe.t.md").write_text(
        '```json\n{"id": "universe.t", "type": "universe", "version": "1.0",\n'
        ' "status": "active", "owned_by": "t", "genre": "product-spec",\n'
        ' "universe_role": "test-fixture"}\n```\n', encoding="utf-8")
    assert not [i for i in _issues_for(tmp_path)
                if i.rule_id == "schema.ratification-coverage"]


# ─── The outcome-block scope (BR-CT6 — defined ahead of its consumer) ─────────
#
# Scope: `expected_outcomes` + `world_change` + `pass_threshold`, from the header.
# No prose. Re-pointed off the `## Expected Outcomes` prose section in slice 3 step 2
# — the last moment it could be, because ADR 0006 freezes it at the first eval_result
# write. `meta.schema.yaml` § ratification_semantics.outcome_block_canonicalization is
# the contract these tests pin.

SCENE = """```json
{
  "id": "scene.example",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "pass_threshold": 0.9,
  "world_change": [
    { "id": "thing-done", "description": "the thing happened", "outcome_type": "signal" }
  ],
  "expected_outcomes": [
    { "id": "scene.example/o1", "outcome": "**The thing happens** - and is observable." }
  ]
}
```

# Scene: Example

## Setup

Some setup prose.

## Expected Outcomes

- **The thing happens** - and is observable.

## When It Goes Wrong

The thing does not happen.
"""


class TestOutcomeBlockHash:
    def test_covers_the_three_header_fields_a_claim_depends_on(self):
        """world_change, pass_threshold, expected_outcomes — each moves the hash."""
        from nsm._canonical import outcome_block_hash
        base = outcome_block_hash(SCENE)
        assert base != outcome_block_hash(SCENE.replace('"thing-done"', '"other"'))
        assert base != outcome_block_hash(SCENE.replace("0.9", "0.8"))
        assert base != outcome_block_hash(
            SCENE.replace('"outcome": "**The thing happens** - and is observable."',
                          '"outcome": "**A different thing happens** - and is observable."'))

    def test_the_whole_expected_outcomes_array_is_covered(self):
        """Not a chosen subset. Adding an outcome, or changing any field of one,
        invalidates the claim — hashing too much costs a re-run, hashing too little
        makes a conformance claim silently wrong about the current spec."""
        from nsm._canonical import outcome_block_hash
        base = outcome_block_hash(SCENE)
        assert base != outcome_block_hash(SCENE.replace(
            '{ "id": "scene.example/o1", "outcome": "**The thing happens** - and is observable." }',
            '{ "id": "scene.example/o1", "outcome": "**The thing happens** - and is observable." },\n'
            '    { "id": "scene.example/o2", "outcome": "**And so does another** - also observable." }'))
        assert base != outcome_block_hash(
            SCENE.replace('"scene.example/o1"', '"scene.example/o7"'))
        assert base != outcome_block_hash(SCENE.replace(
            '"outcome": "**The thing happens** - and is observable."',
            '"outcome": "**The thing happens** - and is observable.", '
            '"assertion_expression": "thing == True"'))

    def test_prose_is_outside_the_hash(self):
        """The prose is the human mirror; expected_outcomes[] is the contract Layer 3
        matches against. A staleness signal that fires on a reworded bullet is one
        authors learn to ignore (BR-G14) — so the ## Expected Outcomes section, which
        this scope originally covered, is now deliberately out of it."""
        from nsm._canonical import outcome_block_hash
        base = outcome_block_hash(SCENE)
        assert base == outcome_block_hash(
            SCENE.replace("- **The thing happens** - and is observable.",
                          "- **The thing happens** - and is plainly visible."))
        assert base == outcome_block_hash(SCENE.replace("Some setup prose.", "Rewritten setup."))
        assert base == outcome_block_hash(SCENE.replace("does not happen.", "fails loudly."))
        assert base == outcome_block_hash(SCENE.replace('"active"', '"draft"'))

    def test_a_prose_only_scene_still_hashes_deterministically(self):
        """A scene predating the structured format has no expected_outcomes[]. It must
        still produce a stable hash rather than raising — its conformance state is
        already *unknown* (Layer 3 cannot run without stable IDs), and a crash in the
        eval-writer is a worse answer than a hash over what the scene does declare."""
        from nsm._canonical import outcome_block_hash
        import re
        prose_only = re.sub(r',\n  "expected_outcomes": \[.*?\n  \]', "", SCENE, flags=re.DOTALL)
        assert "expected_outcomes" not in prose_only.split("```")[1]
        assert outcome_block_hash(prose_only) == outcome_block_hash(prose_only)
        assert outcome_block_hash(prose_only) != outcome_block_hash(SCENE)

    def test_normalization_matches_node_scope_rules(self):
        from nsm._canonical import outcome_block_hash
        assert outcome_block_hash(SCENE) == outcome_block_hash(SCENE.replace("\n", "\r\n"))

    def test_header_reformatting_does_not_rot_the_hash(self):
        """Key order and spacing are insignificant — the header is re-serialized
        deterministically, the same guarantee the node hash makes."""
        from nsm._canonical import outcome_block_hash
        reordered = SCENE.replace(
            '  "pass_threshold": 0.9,\n  "world_change": [',
            '  "world_change_placeholder": null,\n  "pass_threshold":    0.9,\n  "world_change": [',
        ).replace('"world_change_placeholder": null,\n  ', "")
        assert outcome_block_hash(SCENE) == outcome_block_hash(reordered)
