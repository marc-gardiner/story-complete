#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
NSM — the one way the engine writes a fact into a node.

The engine records facts about the graph (a ratification signature today, an
eval_result write-back when Continuity lands); it never authors content. This
module is the shared mechanics of that act: rewrite a node's JSON header while
leaving every other byte of the file untouched. nsm-ratify uses it now;
eval-writer reuses it rather than becoming a second header-rewriting
implementation with its own subtle differences.
"""

import json
import re
from pathlib import Path

# The same fence the node parser recognises (_node_io._JSON_BLOCK_RE): the first
# ```json block in the file is the header. Kept in agreement with the parser and
# with _canonical — a file the loader admits with one header must be rewritten
# and hashed as that same header.
_JSON_BLOCK_RE = re.compile(r"```json\s*\n(.*?)\n```", re.DOTALL)


# ─── File IO that does not translate line endings ────────────────────────────
#
# `Path.read_text()` opens in universal-newline mode, so CRLF becomes LF *in the
# returned string* — the original is gone before any write is reached. `write_text()`
# then translates LF to os.linesep. The two cancel on Windows and do not on Linux, so
# a write flattened CRLF files to LF on CI while passing locally, and separately
# rewrote LF files as CRLF on Windows. Both are the same defect: a write changing line
# endings it was never asked to touch (BR-W3).
#
# `newline=""` disables translation in both directions. Bytes in, bytes out.
#
# This pair lived in `_rename.py`, because that is where the defect was found. Every
# other write path — ratify, unsign — went through `rewrite_header` below, which kept
# its own translation, so a one-line approval fact produced a whole-file diff on any
# CRLF-authored node (BUG-06). It lives beside the rewriter now, because the rewriter
# is what needs it.

def read_node(path: Path, errors: str = "strict") -> str:
    # `Path.read_text()` only grew a `newline` parameter in 3.13; pyproject requires
    # 3.11, so the file object is opened directly rather than depending on it.
    with path.open("r", encoding="utf-8", errors=errors, newline="") as fh:
        return fh.read()


def write_node(path: Path, text: str) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def rewrite_header(raw: str, header: dict) -> str:
    """Replace the header fence contents with the re-serialized header, leaving
    every other byte of the file untouched. Key order is preserved (dicts keep
    insertion order). The content hash is indifferent to header formatting — it
    parses and key-sorts — so this rewrite can never rot a signature; keeping
    the body byte-identical is what keeps the diff readable.

    **Line endings survive.** The fence regex is written against LF, so the text is
    normalised to work on and then restored to whatever it arrived as. Returning LF
    unconditionally is what made `nsm-ratify` rewrite every line of a CRLF-authored
    file (BUG-06) — the defect BR-W3 had already removed from the rename path, whose
    comment names both directions of it.

    A file with mixed endings is normalised to CRLF, matching the reference
    implementation in `tools/backfill_outcome_ids.py`. Mixed endings are already a
    damaged file; picking the majority convention is not worth a second code path.
    """
    had_crlf = "\r\n" in raw
    norm = raw.replace("\r\n", "\n")
    m = _JSON_BLOCK_RE.search(norm)
    if m is None:
        raise ValueError("node has no ```json header fence to rewrite")
    serialized = json.dumps(header, indent=2, ensure_ascii=False)
    out = norm[: m.start(1)] + serialized + norm[m.end(1):]
    return out.replace("\n", "\r\n") if had_crlf else out
