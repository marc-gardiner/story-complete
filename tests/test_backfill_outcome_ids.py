"""The outcome-ID backfill — stamping `{scene-id}/o{n}` into `expected_outcomes[]`.

The tool's whole purpose is putting stable IDs on outcomes that lack them (BR-S20), and
the one input it refused was an entry with no `id`: the search needle was built from the
entry's *existing* id, so a missing one produced the needle `"id": null`, which is not in
the file (BUG-17).

Two write shapes, deliberately. Where every entry already has an id the rewrite is
surgical, because re-serializing a header expands every compact inline array and turns a
small diff into a few hundred lines of churn — the reason `nsm-rename` rejected that
approach. Where an id is missing there is nothing to replace, so the `expected_outcomes`
array alone is re-rendered: the churn is contained to the key being changed.
"""

import json
from pathlib import Path

import pytest

from tools.backfill_outcome_ids import backfill_scene


def _scene(tmp_path: Path, header_body: str, prose: str = "\n# Scene\n") -> Path:
    path = tmp_path / "scene.checkout.md"
    path.write_text("```json\n" + header_body + "\n```\n" + prose, encoding="utf-8")
    return path


def _header(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    return json.loads(text.split("```json\n", 1)[1].split("\n```", 1)[0])


def test_an_entry_with_no_id_is_stamped(tmp_path):
    path = _scene(tmp_path,
                  '{\n  "id": "scene.checkout",\n  "type": "scene",\n'
                  '  "expected_outcomes": [\n    {"outcome": "the cart totals"}\n  ],\n'
                  '  "connections": {}\n}')

    assert backfill_scene(path, dry_run=False) == "changed"
    assert _header(path)["expected_outcomes"] == [
        {"id": "scene.checkout/o1", "outcome": "the cart totals"}
    ]


def test_a_mix_of_stamped_and_unstamped_entries_keeps_the_stamped_ids(tmp_path):
    """Well-formed ids survive; the unstamped entry gets the next n above them all.

    This test used to expect [o1, o2, o3] — o7 renumbered to its position. BR-S20 says
    the suffix need not equal position and the id is stable under deletion; renumbering
    is what re-keyed every recorded verdict (BUG-D02).
    """
    path = _scene(tmp_path,
                  '{\n  "id": "scene.checkout",\n  "type": "scene",\n'
                  '  "expected_outcomes": [\n'
                  '    {"id": "scene.checkout/o1", "outcome": "first"},\n'
                  '    {"outcome": "second"},\n'
                  '    {"id": "scene.checkout/o7", "outcome": "third"}\n'
                  '  ],\n  "connections": {}\n}')

    assert backfill_scene(path, dry_run=False) == "changed"
    assert [e["id"] for e in _header(path)["expected_outcomes"]] == [
        "scene.checkout/o1", "scene.checkout/o8", "scene.checkout/o7"
    ]


def test_stamping_preserves_every_other_key_on_the_entry(tmp_path):
    """The ID is the only thing this tool is allowed to add."""
    path = _scene(tmp_path,
                  '{\n  "id": "scene.checkout",\n  "type": "scene",\n'
                  '  "expected_outcomes": [\n'
                  '    {"outcome": "the cart totals", "outcome_type": "state_change",\n'
                  '     "telemetry": {"event": "cart.totalled"}}\n'
                  '  ],\n  "connections": {}\n}')

    backfill_scene(path, dry_run=False)
    entry = _header(path)["expected_outcomes"][0]

    assert entry["id"] == "scene.checkout/o1"
    assert entry["outcome_type"] == "state_change"
    assert entry["telemetry"] == {"event": "cart.totalled"}


def test_a_dry_run_writes_nothing(tmp_path):
    body = ('{\n  "id": "scene.checkout",\n  "type": "scene",\n'
            '  "expected_outcomes": [\n    {"outcome": "the cart totals"}\n  ],\n'
            '  "connections": {}\n}')
    path = _scene(tmp_path, body)
    before = path.read_bytes()

    assert backfill_scene(path, dry_run=True) == "changed"
    assert path.read_bytes() == before


def test_already_correct_ids_are_left_alone_byte_for_byte(tmp_path):
    """The surgical path. A no-op run must not reformat the header — that churn is
    why the rewrite is textual rather than a re-serialization."""
    path = _scene(tmp_path,
                  '{\n  "id": "scene.checkout",\n  "type": "scene",\n'
                  '  "expected_outcomes": [{"id": "scene.checkout/o1", "outcome": "x"}],\n'
                  '  "connections": {}\n}')
    before = path.read_bytes()

    assert backfill_scene(path, dry_run=False) == "unchanged"
    assert path.read_bytes() == before


def test_a_non_dict_entry_is_still_refused(tmp_path):
    """The guard that was right stays right: a list of strings is not something this
    tool can stamp, and guessing is worse than refusing."""
    path = _scene(tmp_path,
                  '{\n  "id": "scene.checkout",\n  "type": "scene",\n'
                  '  "expected_outcomes": ["a bare string"],\n'
                  '  "connections": {}\n}')

    assert backfill_scene(path, dry_run=False).startswith("error:")


@pytest.mark.parametrize("eol", ["\r\n", "\n"], ids=["crlf", "lf"])
def test_line_endings_survive_the_insert_path(tmp_path, eol):
    body = ('{\n  "id": "scene.checkout",\n  "type": "scene",\n'
            '  "expected_outcomes": [\n    {"outcome": "the cart totals"}\n  ],\n'
            '  "connections": {}\n}')
    path = tmp_path / "scene.checkout.md"
    text = ("```json\n" + body + "\n```\n\n# Scene\n").replace("\n", eol)
    path.write_bytes(text.encode("utf-8"))

    backfill_scene(path, dry_run=False)

    written = path.read_bytes()
    if eol == "\r\n":
        assert b"\n" not in written.replace(b"\r\n", b"")
    else:
        assert b"\r" not in written
