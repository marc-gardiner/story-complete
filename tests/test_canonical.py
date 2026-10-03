"""The canonical form behind every content hash (ADR 0006, BR-S21, BR-CT6).

The form is fixed permanently, so these pin it: a hash written today must be the hash
computed next year. BUG-A14 changed the one thing ADR 0006 allows a correction to
change — what the code does where the stated rule was not honoured — and recorded why.
"""
import re

import pytest

from nsm._canonical import canonicalize, content_hash

_FENCE = '```json\n{\n  "id": "scene.x",\n  "type": "scene"\n}\n```'


def test_a_node_with_no_preamble_hashes_exactly_as_it_always_did():
    """Every signed node in the corpus, and every Chronium node, has the fence at byte
    0. Their hashes must not move: this value was computed before BUG-A14's fix, and a
    change to it would silently invalidate every signature ever written."""
    assert content_hash(_FENCE + "\nBody text\n") == (
        "6ce7addd26eca1782af33a1e7756fe66224af1cd8d6cc9174e53fa7cf620e242")


def test_moving_text_across_the_header_fence_changes_the_hash():
    """BUG-A14: the two regions were concatenated with nothing between them."""
    above = "\nAPPROVED BY LEGAL\n" + _FENCE + "\nBody text\n"
    below = _FENCE + "\nAPPROVED BY LEGAL\n\nBody text\n"
    assert content_hash(above) != content_hash(below)


def test_body_text_cannot_imitate_the_preamble_boundary():
    """The boundary carries the preamble's length, so a body that contains the marker
    text still hashes differently from a node that has that preamble."""
    with_preamble = "intro\n" + _FENCE + "\nrest\n"
    forged = _FENCE + "\n PREAMBLE 6 \nintro\n\n BODY \nrest\n"
    assert content_hash(with_preamble) != content_hash(forged)


@pytest.mark.parametrize("a,b", [
    ("intro\r\n" + _FENCE + "\r\nbody\r\n", "intro\n" + _FENCE + "\nbody\n"),   # CRLF
    ("intro  \n" + _FENCE + "\nbody\n", "intro\n" + _FENCE + "\nbody\n"),        # trailing space
    ("intro\n" + _FENCE + "\nbody", "intro\n" + _FENCE + "\nbody\n\n"),          # final newlines
])
def test_insignificant_differences_still_do_not_move_the_hash(a, b):
    assert content_hash(a) == content_hash(b)


def test_editing_the_preamble_or_the_body_still_rots_the_hash():
    base = "intro\n" + _FENCE + "\nbody\n"
    assert content_hash(base) != content_hash(base.replace("intro", "edited"))
    assert content_hash(base) != content_hash(base.replace("body", "edited"))


def test_the_canonical_string_for_a_preamble_names_the_boundary():
    assert re.search(r"\n PREAMBLE \d+ \n", canonicalize("intro\n" + _FENCE + "\nbody\n"))
    assert " PREAMBLE " not in canonicalize(_FENCE + "\nbody\n")
