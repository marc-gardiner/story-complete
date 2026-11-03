#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
Stamp stable outcome IDs into scene `expected_outcomes[]` — Priority 7, slice 1.

The structured outcome format (schema v1.13) gives every expected outcome a stable ID of
the form `{scene-id}/o{n}` — the join key every Continuity conformance capability reads.
Nobody hand-numbers ~250 scenes, so this tool does it mechanically and deterministically.

For each scene:
  - If it already declares `expected_outcomes[]`, an entry whose `id` is already a
    well-formed `{scene-id}/o{n}` KEEPS it — outcome IDs are stable under reordering and
    deletion (BR-S20), and they are the join key test manifests and immutable
    eval_results are written against. Only an entry with no id, a hand-authored semantic
    id, or a duplicate gets a new one, numbered upward from the highest n already used,
    so it can never collide with a survivor. Every other field is preserved. (This
    restamped every entry by array position until BUG-D02: deleting o1 and re-running
    turned o2 into o1, silently re-attaching every recorded verdict to the wrong
    requirement.)
  - Otherwise, parse the `## Expected Outcomes` prose section into top-level bullets and
    insert `expected_outcomes[]` = [{id, outcome}] in list order, one entry per bullet.

The insertion is SURGICAL: it touches only the outcome IDs (restamp) or inserts one new
block just before the header's `connections` key (create), leaving every other byte —
formatting, key order, ASCII escaping, line endings — exactly as the author wrote it. It
does NOT re-serialize the whole header the way nsm._node_write.rewrite_header does, because
this is a bulk migration of existing content: normalizing the reference universes' headers
(some compact, some `\\u`-escaped, some raw UTF-8) would bury the one change that matters
under thousands of lines of reformatting. The eval-writer (slice 3) writes fresh nodes and
reuses _node_write; the backfill preserves existing ones.

Deterministic and idempotent: a second run finds every id well-formed and changes nothing. Severity and telemetry are NOT synthesized here — they are
populated in slice 2 alongside the observability export, after the telemetry pass is scoped
to the universe that owns the instrumentation registry.

Usage:
    python tools/backfill_outcome_ids.py                     # every in-repo universe
    python tools/backfill_outcome_ids.py --universe three-pigs
    python tools/backfill_outcome_ids.py --path /path/to/universe/chronium
    python tools/backfill_outcome_ids.py --dry-run           # report, write nothing
"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from nsm._common import resolve_root_or_exit

# The same fence the parser, canonicalizer, and header-writer recognise.
_JSON_BLOCK_RE = re.compile(r"```json\s*\n(.*?)\n```", re.DOTALL)

# The two per-bullet severity conventions the reference prose uses. Both are stripped from
# the outcome text; the value is deliberately NOT recorded in slice 1. A `**bold**` lead-in
# that is not a severity marker (e.g. `**The house holds**`) is preserved.
_SEVERITY_TRAILING_RE = re.compile(r"\s*`severity:\s*\w+`\s*$", re.IGNORECASE)
_SEVERITY_LEADING_RE = re.compile(r"^\*\*severity:\s*\w+\*\*\s*[—–-]?\s*", re.IGNORECASE)


def _clean_bullet(text: str) -> str:
    text = _SEVERITY_TRAILING_RE.sub("", text)
    text = _SEVERITY_LEADING_RE.sub("", text)
    return text.strip()


def _parse_expected_outcomes_prose(body: str) -> list[str]:
    """Return the top-level bullets of the `## Expected Outcomes` section, in order.

    A bullet begins with `-` or `*` at column 0. A non-empty line that does not begin a
    bullet is a wrapped continuation of the current one; a blank line ends the current
    bullet. Both severity conventions are stripped from each bullet's text.
    """
    m = re.search(
        r"^##\s+Expected Outcomes\s*\n(.*?)(?=^##\s|\Z)", body,
        re.MULTILINE | re.DOTALL,
    )
    if not m:
        return []
    bullets: list[str] = []
    current: str | None = None
    for line in m.group(1).splitlines():
        bullet = re.match(r"^[-*]\s+(.*)$", line)
        if bullet:
            if current is not None:
                bullets.append(current.strip())
            current = bullet.group(1)
        elif line.strip() == "":
            if current is not None:
                bullets.append(current.strip())
                current = None
        elif current is not None:
            current += " " + line.strip()
    if current is not None:
        bullets.append(current.strip())
    return [c for c in (_clean_bullet(b) for b in bullets) if c]


def _render_block(outcomes: list[dict], ensure_ascii: bool) -> str:
    """The `  "expected_outcomes": [ ... ],` text, indented to sit as a header key."""
    value = json.dumps(outcomes, indent=2, ensure_ascii=ensure_ascii)
    first, *rest = value.split("\n")
    indented = first + "".join("\n  " + line for line in rest)
    return f'  "expected_outcomes": {indented},'


def _insert_before_connections(header_text: str, block: str) -> str | None:
    """Insert block as a new key line immediately before the top-level `connections` key."""
    m = re.search(r'^  "connections":', header_text, re.MULTILINE)
    if not m:
        return None
    return header_text[:m.start()] + block + "\n" + header_text[m.start():]


_EXPECTED_OUTCOMES_KEY_RE = re.compile(
    r'^([ \t]*)"expected_outcomes"\s*:\s*', re.MULTILINE
)


def _array_span(header_text: str, start: int) -> int | None:
    """End offset (exclusive) of the JSON array beginning at `start`, or None.

    Bracket-counting with string awareness, because an outcome's text may legitimately
    contain `[`, `]` or an escaped quote. The header has already parsed as JSON, so a
    failure here means the key is not an array — which the caller treats as "cannot
    rewrite" rather than guessing.
    """
    if start >= len(header_text) or header_text[start] != "[":
        return None
    depth = 0
    in_string = False
    escaped = False
    for i in range(start, len(header_text)):
        ch = header_text[i]
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
        elif ch == '"':
            in_string = True
        elif ch == "[":
            depth += 1
        elif ch == "]":
            depth -= 1
            if depth == 0:
                return i + 1
    return None


def _rerender_outcomes(header_text: str, outcomes: list[dict],
                       ensure_ascii: bool) -> str | None:
    """Replace the whole `expected_outcomes` array with a re-rendered one.

    Used only when an entry has no `id` to replace. Re-rendering is churn, which is why
    the surgical path exists — but the churn is bounded to the one key being changed,
    and there is no text to substitute when the key is simply absent.
    """
    m = _EXPECTED_OUTCOMES_KEY_RE.search(header_text)
    if not m:
        return None
    start = m.end()
    end = _array_span(header_text, start)
    if end is None:
        return None
    indent = m.group(1)
    value = json.dumps(outcomes, indent=2, ensure_ascii=ensure_ascii)
    first, *rest = value.split("\n")
    rendered = first + "".join("\n" + indent + line for line in rest)
    return header_text[:start] + rendered + header_text[end:]


def _planned_ids(scene_id: str, existing: list) -> list[str]:
    """The id each entry should carry: its own if well-formed and first, else a fresh one.

    Fresh ids start above the highest n any well-formed id already uses, so a new id can
    never equal a survivor's — including one a later entry keeps (BUG-D02).
    """
    canonical = re.compile(r"^" + re.escape(scene_id) + r"/o([1-9]\d*)$")
    used = [int(m.group(1)) for e in existing
            if isinstance(e.get("id"), str) and (m := canonical.match(e["id"]))]
    next_n = max(used, default=0) + 1
    seen: set[str] = set()
    planned: list[str] = []
    for entry in existing:
        oid = entry.get("id")
        if isinstance(oid, str) and canonical.match(oid) and oid not in seen:
            planned.append(oid)
        else:
            planned.append(f"{scene_id}/o{next_n}")
            next_n += 1
        seen.add(planned[-1])
    return planned


def _restamp_ids(header_text: str, scene_id: str, existing: list) -> tuple[str, bool] | None:
    """Rewrite each expected_outcomes entry's id to {scene-id}/o{n} in place.

    Only for entries that already carry an id. The needle is built from the *existing*
    id, so an entry without one produced `"id": null` — not in the file — and the count
    check refused the whole scene. The tool whose stated job is stamping missing IDs
    therefore worked only on entries that already had one (BUG-17). The caller sends
    those scenes down the re-render path instead; this function keeps the ambiguity
    guard, which was always right.
    """
    new_text = header_text
    changed = False
    if any(not isinstance(entry, dict) for entry in existing):
        return None  # non-dict entry can't be surgically restamped; fail loudly
    for entry, new in zip(existing, _planned_ids(scene_id, existing)):
        old = entry.get("id")
        if old == new:
            continue
        needle = f'"id": {json.dumps(old)}'
        if new_text.count(needle) != 1:
            return None  # ambiguous or unfindable — refuse rather than corrupt the file
        new_text = new_text.replace(needle, f'"id": {json.dumps(new)}')
        changed = True
    return new_text, changed


def backfill_scene(path: Path, dry_run: bool) -> str:
    """Backfill one scene file. Returns 'changed', 'unchanged', 'skipped', or 'error:<msg>'."""
    # Read bytes and decode ourselves: read_text() applies universal-newline translation,
    # which would strip CRLF before we could detect it and silently flip the file to LF.
    raw = path.read_bytes().decode("utf-8")
    had_crlf = "\r\n" in raw
    norm = raw.replace("\r\n", "\n")
    m = _JSON_BLOCK_RE.search(norm)
    if not m:
        return "skipped"  # not a parseable node — BR-S18 governs it elsewhere
    header_text = m.group(1)
    try:
        header = json.loads(header_text)
    except json.JSONDecodeError as exc:
        return f"error:{exc}"
    if not isinstance(header, dict) or header.get("type") != "scene":
        return "skipped"
    scene_id = header["id"]

    # Match the file's own ASCII-escaping style so anything written reads like the rest
    # of the header (the repo mixes raw UTF-8 and \\u escaping, file by file).
    ensure_ascii = not any(ord(c) > 127 for c in header_text)

    existing = header.get("expected_outcomes")
    if isinstance(existing, list) and existing:
        if any(not isinstance(entry, dict) for entry in existing):
            return "error:could not restamp existing outcome ids unambiguously"

        if all(entry.get("id") for entry in existing):
            # Every entry has an id to replace: surgical textual rewrite, so a header
            # with compact inline arrays keeps them and the diff stays small.
            result = _restamp_ids(header_text, scene_id, existing)
            if result is None:
                return "error:could not restamp existing outcome ids unambiguously"
            new_header_text, changed = result
            if not changed:
                return "unchanged"
        else:
            # At least one entry has no `"id"` key, so there is nothing to substitute.
            # Re-render the array with the id first on each entry and every other key
            # preserved in its original order (BUG-17).
            stamped = [
                {"id": oid, **{k: v for k, v in entry.items() if k != "id"}}
                for entry, oid in zip(existing, _planned_ids(scene_id, existing))
            ]
            if stamped == existing:
                return "unchanged"
            new_header_text = _rerender_outcomes(header_text, stamped, ensure_ascii)
            if new_header_text is None:
                return "error:could not locate the expected_outcomes array to rewrite"
    else:
        prose = _parse_expected_outcomes_prose(norm[m.end():])
        if not prose:
            return "skipped"  # no outcomes to stamp
        outcomes = [{"id": f"{scene_id}/o{i}", "outcome": text}
                    for i, text in enumerate(prose, start=1)]
        block = _render_block(outcomes, ensure_ascii)
        new_header_text = _insert_before_connections(header_text, block)
        if new_header_text is None:
            return "error:no top-level connections key to insert before"

    new_norm = norm[:m.start(1)] + new_header_text + norm[m.end(1):]
    updated = new_norm.replace("\n", "\r\n") if had_crlf else new_norm
    if not dry_run:
        path.write_text(updated, encoding="utf-8", newline="")
    return "changed"


def _refuse(scope: Path, why: str) -> None:
    """An explicit scope that holds nothing to stamp is a mistake, not a clean run.

    `--universe nope` used to process zero scenes and exit 0 (BUG-D11) — the
    green-over-nothing failure BR-G19 removed from every validator entry point.
    """
    print(f"Error: {why}: {scope} (BR-G19: a run over nothing is not a success)",
          file=sys.stderr)
    raise SystemExit(2)


def _scene_files(args) -> list[Path]:
    if args.path:
        base = Path(args.path).resolve()
        if not base.is_dir():
            _refuse(base, "--path is not a directory")
        found = sorted(base.glob("**/scenes/*.md"))
        if not found:
            _refuse(base, "no scene files under --path")
        return found
    root = resolve_root_or_exit()
    if args.universe:
        universe = root / args.universe
        if not universe.is_dir():
            _refuse(universe, f"universe '{args.universe}' not found")
        found = sorted((universe / "scenes").glob("*.md"))
        if not found:
            _refuse(universe, f"universe '{args.universe}' holds no scene files")
        return found
    return sorted(root.glob("*/scenes/*.md"))


def main() -> int:
    ap = argparse.ArgumentParser(description="Stamp stable outcome IDs into scenes.")
    ap.add_argument("--universe", help="a single universe under the resolved root")
    ap.add_argument("--path", help="an explicit universe directory (e.g. a consuming repo)")
    ap.add_argument("--dry-run", action="store_true", help="report changes, write nothing")
    args = ap.parse_args()

    # The root error is reported by the shared handler inside _scene_files, which
    # exits 2 — one implementation for all seven CLIs (BR-G12).
    scenes = _scene_files(args)

    tally = {"changed": 0, "unchanged": 0, "skipped": 0, "error": 0}
    for path in scenes:
        result = backfill_scene(path, args.dry_run)
        if result.startswith("error:"):
            tally["error"] += 1
            print(f"  ERROR   {path.name}: {result[6:]}")
        else:
            tally[result] += 1
            if result == "changed":
                verb = "would stamp" if args.dry_run else "stamped"
                print(f"  {verb:<12} {path.name}")

    print(
        f"\n{tally['changed']} changed, {tally['unchanged']} already stamped, "
        f"{tally['skipped']} with no outcomes, {tally['error']} errors "
        f"(across {len(scenes)} scene files)."
    )
    return 1 if tally["error"] else 0


if __name__ == "__main__":
    sys.exit(main())
