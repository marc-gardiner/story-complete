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

# The same fence the node parser recognises (_node_io._JSON_BLOCK_RE): the first
# ```json block in the file is the header. Kept in agreement with the parser and
# with _canonical — a file the loader admits with one header must be rewritten
# and hashed as that same header.
_JSON_BLOCK_RE = re.compile(r"```json\s*\n(.*?)\n```", re.DOTALL)


def rewrite_header(raw: str, header: dict) -> str:
    """Replace the header fence contents with the re-serialized header, leaving
    every other byte of the file untouched. Key order is preserved (dicts keep
    insertion order). The content hash is indifferent to header formatting — it
    parses and key-sorts — so this rewrite can never rot a signature; keeping
    the body byte-identical is what keeps the diff readable."""
    norm = raw.replace("\r\n", "\n")
    m = _JSON_BLOCK_RE.search(norm)
    if m is None:
        raise ValueError("node has no ```json header fence to rewrite")
    serialized = json.dumps(header, indent=2, ensure_ascii=False)
    return norm[: m.start(1)] + serialized + norm[m.end(1):]
