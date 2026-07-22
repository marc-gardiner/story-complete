#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
NSM — rename a node and every reference to it, as one operation (BR-W1).

The first graph-mediated *write*. Everything else the engine writes records a fact
about a node (`nsm-ratify`, the eval-writer); this changes the graph's shape.

Why it exists: renaming a node meant hand-editing every file that referenced it, with
no help finding them and a Pass 2 failure waiting for the one you missed. The edits are
mechanical and the set is knowable, which is the definition of work a tool should do.

**Why it does not walk edges.** The obvious implementation asks the graph who points at
the node. It would be wrong. The edge model does not carry every reference: `applies_to`
on a rule, `assertions[].subject` / `subjects[]` / `target` on a universe, and header-level
`depends_on` all hold node IDs and produce no edge. An edge-driven rename would miss them
and leave exactly the dangling references it exists to prevent — the failure mode being
automated away, reintroduced by the automation.

So the rewrite is a **structural walk of the header**: every string equal to the old ID,
wherever it sits, becomes the new one. Exhaustive by construction, and it stays correct
when someone adds an ID-bearing field the graph does not model. The graph is used for
what it is good at — reporting what will be touched, and verifying afterwards that no
reference survived.

**What it deliberately does not do.** It does not re-sign. Renaming changes node content,
which invalidates any `ratified` signature on the renamed node and on every node that
referenced it (BR-S19). Re-signing on the author's behalf would be forging an approval
nobody gave. The invalidated signatures are reported by name so they can be renewed
deliberately.

It does not rewrite prose. A node ID in prose is documentation, and a blind string
replacement through free text is how a rename corrupts a sentence. Occurrences are
reported instead, so the author can decide.
"""

if __package__ in (None, ""):  # executed as a script: python nsm/_rename.py
    # Re-enter through the package so relative imports work, then hand over. Every
    # other module with a main() carries this shim; this one did not, so
    # `python nsm/_rename.py` failed at the first relative import — the only entry
    # point in the repo that could not be run the way its siblings can.
    import runpy
    import sys
    from pathlib import Path as _Path
    sys.path.insert(0, str(_Path(__file__).resolve().parent.parent))
    runpy.run_module("nsm._rename", run_name="__main__")
    raise SystemExit(0)


import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from ._graph import UniverseGraph
# TYPE_PREFIXES is the same map Pass 1 infers a node's type from (BR-S1); reusing it
# is what keeps a renamed id one the validator will accept.
from ._node_io import TYPE_PREFIXES, NodeFile, load_nodes

_KEBAB_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


# ─── File IO that does not translate line endings ────────────────────────────
#
# `Path.read_text()` opens in universal-newline mode, so CRLF becomes LF *in the
# returned string* — the original is gone before any write is reached. `write_text()`
# then translates LF to os.linesep. The two cancel on Windows and do not on Linux, so
# a rename flattened CRLF files to LF on CI while passing locally, and separately
# rewrote LF files as CRLF on Windows. Both are the same defect: a rename changing
# line endings it was never asked to touch (BR-W3).
#
# `newline=""` disables translation in both directions. Bytes in, bytes out.

def _read(path: Path, errors: str = "strict") -> str:
    # `Path.read_text()` only grew a `newline` parameter in 3.13; pyproject requires
    # 3.11, so the file object is opened directly rather than depending on it.
    with path.open("r", encoding="utf-8", errors=errors, newline="") as fh:
        return fh.read()


def _write(path: Path, text: str) -> None:
    with path.open("w", encoding="utf-8", newline="") as fh:
        fh.write(text)


class RenameError(Exception):
    """The rename cannot be performed. Nothing has been written."""


@dataclass
class RenamePlan:
    """What a rename would do. Produced without touching disk, so it can be shown."""
    old_id: str
    new_id: str
    old_path: Path
    new_path: Path
    # node_id -> number of references rewritten in that node's header
    referencing: dict = field(default_factory=dict)
    # nodes whose `ratified` signature this rename invalidates
    invalidated_signatures: list = field(default_factory=list)
    # node_id -> count of occurrences left in prose, which are NOT rewritten
    prose_mentions: dict = field(default_factory=dict)
    # path -> new file text, computed up front so the write phase cannot fail halfway
    _writes: dict = field(default_factory=dict, repr=False)

    @property
    def reference_count(self) -> int:
        return sum(self.referencing.values())

    def summary(self) -> str:
        lines = [f"{self.old_id}  ->  {self.new_id}",
                 f"  file:       {self.old_path.name} -> {self.new_path.name}",
                 f"  references: {self.reference_count} in {len(self.referencing)} node(s)"]
        for nid in sorted(self.referencing):
            lines.append(f"                {nid} ({self.referencing[nid]})")
        if self.invalidated_signatures:
            lines.append(f"  ratified signatures invalidated: "
                         f"{len(self.invalidated_signatures)} — re-sign deliberately")
            for nid in sorted(self.invalidated_signatures):
                lines.append(f"                {nid}")
        if self.prose_mentions:
            total = sum(self.prose_mentions.values())
            lines.append(f"  prose mentions NOT rewritten: {total} in "
                         f"{len(self.prose_mentions)} node(s) — review by hand")
            for nid in sorted(self.prose_mentions):
                lines.append(f"                {nid} ({self.prose_mentions[nid]})")
        return "\n".join(lines)


def _replace_in(value, old: str, new: str) -> tuple:
    """Structurally replace every string equal to `old`. Returns (value, count).

    Walks lists and dicts to any depth. Dict *keys* are left alone: no schema uses a
    node ID as a key, and rewriting one would silently restructure a header rather than
    re-point a reference.
    """
    if isinstance(value, str):
        if value == old:
            return new, 1
        # Derived identifiers. An outcome id is `{scene-id}/o{n}` (BR-S20), so a scene
        # rename that only replaced whole-string matches left every outcome id on the
        # renamed scene carrying the old prefix — and Pass 1 blocks on exactly that.
        # Found by renaming a real scene, not by the synthetic fixture, which had no
        # expected_outcomes: a derived identifier looks like ordinary data until the
        # rule that derives it fires.
        if value.startswith(old + "/"):
            return new + value[len(old):], 1
        return value, 0
    if isinstance(value, list):
        out, n = [], 0
        for item in value:
            r, c = _replace_in(item, old, new)
            out.append(r); n += c
        return out, n
    if isinstance(value, dict):
        out, n = {}, 0
        for k, v in value.items():
            r, c = _replace_in(v, old, new)
            out[k] = r; n += c
        return out, n
    return value, 0


# The first ```json fence is the header — the same one the parser reads.
_JSON_FENCE_RE = re.compile(r"```json\s*\n(.*?)\n```", re.DOTALL)


def _rewrite_raw(raw: str, old: str, new: str) -> tuple:
    """Re-point references by editing the header text, not by re-serializing it.

    Re-serializing was the obvious implementation and it was wrong for a reason that
    only shows at scale: json.dumps(indent=2) expands compact inline arrays, so
    renaming one node reformatted the header of every file referencing it. Renaming an
    object in career-compass rewrote 15 files, almost entirely as formatting churn.

    A spec change being a reviewable diff is why the files are the durable form at all.
    A tool that turns a 15-line rename into a 200-line reformat spends the product's
    main advantage to save itself some work.

    So the edit is textual and surgical: the exact quoted value "old" becomes "new",
    inside the header fence only. Matching the closing quote makes it a whole-value
    replacement rather than a substring one — "scene.one" cannot match inside
    "scene.one-more", and an id embedded in a longer description is left alone, exactly
    as the structural walk leaves it alone. A value followed by ':' is a dict key and is
    skipped for the same reason the walk skips keys.

    Byte-for-byte everywhere else, including line endings.
    """
    m = _JSON_FENCE_RE.search(raw)
    if m is None:
        raise RenameError("node has no ```json header fence")
    # Whole quoted value, optionally carrying a `/suffix` — the derived-identifier form
    # (`{scene-id}/o{n}`, BR-S20). Requiring the closing quote is what keeps this a
    # whole-value replacement: "scene.one" cannot match inside "scene.one-more".
    pattern = re.compile('"' + re.escape(old) + r'(/[^"]*)?"(?!\s*:)')
    header_text = m.group(1)
    rewritten, count = pattern.subn(
        lambda mo: '"' + new + (mo.group(1) or "") + '"', header_text)
    return raw[: m.start(1)] + rewritten + raw[m.end(1):], count


def _validate_new_id(new_id: str, node: NodeFile) -> None:
    """The new ID must be one Pass 1 would accept for this node's type (BR-W1)."""
    ntype = node.node_type
    prefix = TYPE_PREFIXES.get(ntype)
    if prefix is None:
        raise RenameError(f"unknown node type '{ntype}' — cannot derive a valid prefix")
    if not new_id.startswith(prefix):
        raise RenameError(
            f"new id '{new_id}' does not start with '{prefix}', which a {ntype} node "
            f"requires (BR-S1). A rename may not change a node's type."
        )
    slug = new_id[len(prefix):]
    if not slug:
        raise RenameError(f"new id '{new_id}' has no name after the '{prefix}' prefix")
    if not _KEBAB_RE.match(slug):
        raise RenameError(
            f"new id '{new_id}' is not kebab-case after the prefix — got '{slug}'. "
            f"Use lowercase words separated by single hyphens."
        )


def plan_rename(nodes: dict, old_id: str, new_id: str) -> RenamePlan:
    """Compute the whole rename without writing anything.

    Every failure is raised here, before a byte is written, so the write phase has
    nothing left to decide.
    """
    if old_id == new_id:
        raise RenameError(f"'{old_id}' and '{new_id}' are the same id")
    node = nodes.get(old_id)
    if node is None:
        raise RenameError(f"no node with id '{old_id}' in this universe")
    if node.parse_error:
        raise RenameError(
            f"'{old_id}' could not be parsed (BR-S18) — fix the header before renaming"
        )
    if new_id in nodes:
        raise RenameError(
            f"'{new_id}' already exists. A rename may not merge two nodes; "
            f"resolve the collision first."
        )
    _validate_new_id(new_id, node)

    old_path = node.path
    new_path = old_path.parent / f"{new_id}.md"
    if new_path.exists():
        raise RenameError(f"{new_path.name} already exists on disk")

    plan = RenamePlan(old_id=old_id, new_id=new_id,
                      old_path=old_path, new_path=new_path)

    for nid, other in nodes.items():
        if other.parse_error:
            # Cannot rewrite a header that would not parse. Refuse the whole rename
            # rather than half-do it: a broken file that mentions the old id is a
            # dangling reference this tool would have created.
            raw = _read(other.path, errors="replace")
            if old_id in raw:
                raise RenameError(
                    f"'{nid}' has an unreadable header (BR-S18) and mentions "
                    f"'{old_id}' — fix it first, or the rename leaves a stale reference"
                )
            continue

        # The structural walk decides *what* the header must become. It is exhaustive
        # by construction and independent of formatting.
        expected, count = _replace_in(other.header, old_id, new_id)
        if count == 0:
            continue

        raw = _read(other.path)
        was_signed = bool(other.header.get("ratified"))

        # The textual edit performs it without reformatting anything else.
        new_raw, textual = _rewrite_raw(raw, old_id, new_id)

        # Two independent implementations of the same intent, so agreement is evidence
        # rather than assumption. A mismatch means the surgical edit and the structural
        # walk disagree about what a reference is — which is the one situation where
        # writing anything would be guessing.
        try:
            actual = json.loads(_JSON_FENCE_RE.search(new_raw).group(1))
        except (json.JSONDecodeError, AttributeError) as exc:
            raise RenameError(
                f"rewriting '{nid}' produced an unparseable header: {exc}"
            ) from exc
        if actual != expected:
            raise RenameError(
                f"refusing to rewrite '{nid}': the textual edit and the structural "
                f"walk disagree about the result. This is a bug in the rename, not in "
                f"your universe — please report it with this node."
            )
        if textual != count:
            raise RenameError(
                f"refusing to rewrite '{nid}': replaced {textual} reference(s) "
                f"textually but the header walk found {count}."
            )

        if nid != old_id:
            plan.referencing[nid] = count
        if was_signed:
            plan.invalidated_signatures.append(nid)

        target = new_path if nid == old_id else other.path
        plan._writes[target] = new_raw

    # Prose is reported, never rewritten — see the module docstring.
    for nid, other in nodes.items():
        if other.parse_error:
            continue
        hits = other.prose.count(old_id)
        if hits:
            plan.prose_mentions[nid] = hits

    return plan


def apply_rename(plan: RenamePlan) -> None:
    """Write the plan. All files or none.

    Contents were computed in `plan_rename`, so nothing here can fail for a reason the
    plan did not already catch. The rollback covers what remains — a disk error partway
    through — because a half-applied rename is worse than a refused one: it is a
    universe where some references point at a node that no longer exists.
    """
    written: list = []
    originals: dict = {}
    try:
        for path, text in plan._writes.items():
            if path.exists():
                originals[path] = _read(path)
            _write(path, text)
            written.append(path)
        if plan.old_path.exists() and plan.old_path != plan.new_path:
            plan.old_path.unlink()
    except OSError as exc:
        for path in written:
            if path in originals:
                _write(path, originals[path])
            elif path.exists():
                path.unlink()
        raise RenameError(f"rename failed and was rolled back: {exc}") from exc


def verify_rename(universe_dir: Path, old_id: str, new_id: str) -> list:
    """Re-read from disk and confirm the rename is complete. Returns problems found.

    The structural walk is exhaustive by construction, so this should always be empty.
    It runs anyway: 'should be' is the reasoning that put the BR-DP1 bug in the corpus,
    and a write operation that cannot check its own result is asking to be trusted.
    """
    problems: list = []
    nodes = load_nodes(universe_dir)
    if old_id in nodes:
        problems.append(f"{old_id} still exists as a node")
    if new_id not in nodes:
        problems.append(f"{new_id} does not exist after the rename")
    for nid, node in nodes.items():
        if node.parse_error:
            continue
        _, count = _replace_in(node.header, old_id, new_id)
        if count:
            problems.append(f"{nid} still holds {count} reference(s) to {old_id}")
    graph = UniverseGraph.build(nodes)
    if any(old_id in (e["source"], e["target"]) for e in graph.edges):
        problems.append(f"the graph still carries an edge touching {old_id}")
    return problems


def rename_node(universe_dir: Path, old_id: str, new_id: str,
                dry_run: bool = False) -> RenamePlan:
    """Plan, apply and verify. The one entry point every caller should use."""
    nodes = load_nodes(universe_dir)
    plan = plan_rename(nodes, old_id, new_id)
    if dry_run:
        return plan
    apply_rename(plan)
    problems = verify_rename(universe_dir, old_id, new_id)
    if problems:
        raise RenameError(
            "rename applied but verification failed — the universe may be inconsistent:\n  "
            + "\n  ".join(problems)
        )
    return plan


# ─── CLI ──────────────────────────────────────────────────────────────────────

def _universe_of(root: Path, node_id: str) -> Optional[Path]:
    """Which universe directory under `root` declares this node.

    A rename is scoped to one universe, because a node ID is only unique within one.
    Renaming across a root that holds several would let a reference in universe B be
    rewritten because universe A happened to use the same id.
    """
    for candidate in sorted(p for p in root.iterdir() if p.is_dir()):
        if node_id in load_nodes(candidate):
            return candidate
    return None


def main(argv: Optional[list] = None) -> int:
    import argparse
    import sys

    from ._common import resolve_root_or_exit
    from ._version import version_string

    parser = argparse.ArgumentParser(
        description="Rename a node and every reference to it, as one operation (BR-W1).",
        epilog="Prose mentions are reported, never rewritten. Ratified signatures the "
               "rename invalidates are reported, never renewed.",
    )
    parser.add_argument("--version", action="version",
                        version=version_string("nsm-rename"))
    parser.add_argument("old_id", metavar="OLD_ID", help="the node to rename")
    parser.add_argument("new_id", metavar="NEW_ID", help="its new id, same type prefix")
    parser.add_argument("--dry-run", "-n", action="store_true",
                        help="show what would change and write nothing")
    parser.add_argument("--universe", "-u", metavar="NAME", default=None,
                        help="universe to rename within (default: the one declaring OLD_ID)")
    parser.add_argument("--path", "-p", metavar="DIR", default=None,
                        help="explicit universes root (overrides resolution)")
    args = parser.parse_args(argv)

    if args.path:
        root = Path(args.path).resolve()
        if not root.is_dir():
            print(f"Error: path '{args.path}' is not a directory", file=sys.stderr)
            return 1
    else:
        # BR-G12: a declared root that does not resolve is exit 2, never a fallback.
        root = resolve_root_or_exit()

    universe_dir = root / args.universe if args.universe else _universe_of(root, args.old_id)
    if universe_dir is None or not universe_dir.is_dir():
        print(f"Error: no universe under {root} declares '{args.old_id}'", file=sys.stderr)
        return 1

    try:
        plan = rename_node(universe_dir, args.old_id, args.new_id, dry_run=args.dry_run)
    except RenameError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(plan.summary())
    print()
    if args.dry_run:
        print("dry run — nothing written")
    else:
        print(f"renamed in {universe_dir.name}. "
              f"Run nsm-validate --universe {universe_dir.name} to confirm.")
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
