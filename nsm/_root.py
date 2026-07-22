#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
NSM — universe root resolution (BR-G12) and path confinement.

Where the engine looks for the universes it governs, and why a declared root
that cannot be honoured is always fatal. Split out of _common.py; every public
name is re-exported there.

`confine()` lives here because this module already had the only correct
containment check in the repo (`_root_from_config`, which refuses a declared
root resolving outside the repository). Every other caller-supplied path — MCP
`universe_content` keys, `get_schema` filenames — must go through the same one.
"""

import sys
import tomllib
from pathlib import Path, PurePosixPath
from typing import Optional

# Directory of the engine package; the in-repo fallback is universes/ beside it.
_NSM_DIR = Path(__file__).resolve().parent


# ─── Universe root resolution (BR-G12) ───────────────────────────────────────
#
# The engine governs products that already exist, and a product that already
# exists already has a directory layout — one its own tooling refers to by path.
# Demanding that every adopting repo restructure itself to suit the validator is
# an adoption tax charged before the tool has shown any value.
#
# So a spec repo may declare where its universes live. Only the *anchor* moves:
# beneath the root, one directory per universe, each containing characters/,
# locations/, objects/, scenes/, stories/, rules/. The folder structure is the
# ontology, and an ontology each repo may rename is not one.
#
# The rule this enforces is the failure mode, not the config. A declared root that
# does not resolve is a hard stop — never a quiet fall back to the default, and
# never a green run over zero universes. That is exactly what a hardcoded
# `universes/` did to Chronium's `universe/` layout: hooks matched no files and
# exited successfully, so an author could work for an hour believing they were
# being checked. A validator that silently checks nothing is worse than no
# validator, because it is trusted.

CONFIG_FILENAME = ".story-complete.toml"


class UniverseRootError(Exception):
    """The universe root was declared and could not be honoured. Always fatal."""


# ─── Path confinement ────────────────────────────────────────────────────────
#
# BUG-03 / BUG-19 of the 2026-07-21 sweep. `base / rel` looks like a join and is
# not: pathlib DISCARDS the left operand when the right is absolute, so any
# caller who supplies `C:/Windows/Temp/x` or `/etc/x` names a path of their own
# choosing, and `../../x` escapes by traversal. Both were reachable from the MCP
# server's inline `universe_content` and from `get_schema`.
#
# One helper, used by every filesystem access built from external input. Two
# implementations of a containment check is one implementation and one hole.


class PathEscapeError(ValueError):
    """A caller-supplied path resolved outside the directory it must stay in."""


def _is_within(base: Path, target: Path) -> bool:
    """True when `target` is `base` itself or sits beneath it. Both must already
    be resolved — the caller does that, because resolution is what collapses the
    `..` segments this predicate would otherwise have to reason about."""
    return base == target or base in target.parents


def confine(base: Path, rel: str, *, what: str = "path") -> Path:
    """Join `rel` onto `base` and prove the result landed strictly beneath it.

    Raises PathEscapeError naming the offending input. An absolute `rel` is
    rejected on its own terms rather than being allowed to fail the containment
    check by accident, so the message names the real problem.

    Strictly beneath: `base` itself is refused. Every caller is naming a file
    inside the directory, and `""`, `"."` and `"a/.."` all resolve to the
    directory — which is not a file, and would surface as an IsADirectoryError
    from somewhere far away instead of an error about the input that caused it.
    (`_is_within` is the looser predicate, for the declared-root check where the
    root legitimately IS the repository.)
    """
    if not str(rel).strip():
        raise PathEscapeError(f"{what} is empty (BUG-03)")
    if PurePosixPath(str(rel).replace("\\", "/")).is_absolute() or Path(rel).is_absolute():
        raise PathEscapeError(
            f"{what} must be relative to {base}, got an absolute path: {rel!r} (BUG-03)"
        )

    base = base.resolve()
    target = (base / rel).resolve()
    if target == base or not _is_within(base, target):
        raise PathEscapeError(
            f"{what} escapes {base}: {rel!r} resolves to {target} (BUG-03)"
        )
    return target


def _find_config(start: Path) -> Optional[Path]:
    """Walk up from `start` looking for the repo's config file.

    Walking up matters: hooks and CLI runs fire from wherever the author happens
    to be standing, which is rarely the repo root.
    """
    for directory in (start, *start.parents):
        candidate = directory / CONFIG_FILENAME
        if candidate.is_file():
            return candidate
    return None


def _root_from_config(config: Path) -> Optional[Path]:
    """Read `universes_root` from the config file, or None if it declares none.

    Every failure here raises. The file exists and names a root; if we cannot act
    on exactly what it says, the only safe move is to stop.
    """
    try:
        # tomllib is stdlib at >=3.11, which pyproject already requires. The local
        # tier must stay installable with no dependency beyond PyYAML.
        data = tomllib.loads(config.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, OSError) as exc:
        raise UniverseRootError(f"{config} could not be parsed: {exc}") from exc

    if "universes_root" not in data:
        return None  # The file may exist for other reasons. Default applies.

    declared = data["universes_root"]
    if not isinstance(declared, str):
        raise UniverseRootError(
            f"{config}: universes_root must be a string, got {type(declared).__name__}"
        )
    if not declared.strip():
        raise UniverseRootError(f"{config}: universes_root is empty")
    if PurePosixPath(declared.replace("\\", "/")).is_absolute() or Path(declared).is_absolute():
        raise UniverseRootError(
            f"{config}: universes_root must be relative to the config file, got '{declared}'. "
            "An absolute path does not survive the trip from an author's machine to CI, and "
            "the two agreeing is the whole point of the pin."
        )

    repo_root = config.parent.resolve()
    target = (repo_root / declared).resolve()

    if not _is_within(repo_root, target):
        raise UniverseRootError(
            f"{config}: universes_root '{declared}' resolves outside the repository ({target})"
        )
    if target.exists() and not target.is_dir():
        raise UniverseRootError(f"{config}: universes_root '{declared}' is not a directory")
    if not target.is_dir():
        raise UniverseRootError(
            f"{config}: universes_root '{declared}' does not exist ({target}). "
            "Refusing to fall back to a default — a run that validates nothing must not "
            "report success."
        )
    return target


def resolve_universes_dir(start: Optional[Path] = None) -> Path:
    """Locate the universe root to operate on.

    Precedence, highest first:
      1. `universes_root` in .story-complete.toml, found by walking up from `start`.
      2. `universes/` under `start` — the repo the author is actually standing in.
      3. `universes/` beside the engine — the in-repo case, where the engine sits
         next to the universes it validates and the author is somewhere below the
         root (e.g. running from nsm/), so (2) found nothing.

    (`--path` outranks all three, but it never reaches here: it bypasses resolution
    entirely.)

    (2) precedes (3) so that the repo in front of you always wins over the engine's
    own universes. When the engine is pip-installed, (3) is site-packages and never
    matches anyway; in-repo at the root, the two are the same directory. The order
    only decides the case where they differ — and there, the author's repo is the
    answer they meant.

    Raises UniverseRootError if a root is declared and cannot be honoured.
    """
    start = (start or Path.cwd()).resolve()

    config = _find_config(start)
    if config is not None:
        declared = _root_from_config(config)
        if declared is not None:
            return declared

    in_cwd = start / "universes"
    if in_cwd.is_dir():
        return in_cwd

    beside_engine = _NSM_DIR.parent / "universes"
    if beside_engine.is_dir():
        return beside_engine
    return in_cwd


# ─── One answer to a broken root, for every entry point ──────────────────────
#
# BR-G12 reserves exit 2 for "the engine is misconfigured", distinct from exit 1
# ("your repo has a problem"), and the caller has to be able to tell them apart.
# Seven CLIs need that; four had hand-copied the try/except and three had not, in
# three different ways (BUG-10, BUG-11). So the handling lives here, once.
#
# Two shapes, because the entry points genuinely have two:
#
#   resolve_root_or_exit()  — the root is needed now. Report and exit.
#   try_resolve_root()      — the root is resolved at module import, where raising
#                             produces an import-time traceback from a command the
#                             author has not finished typing. Hold the error; the
#                             subcommand reports it. `--help` and `--path` must keep
#                             working in a repo whose config is broken, and they
#                             cannot if the import already failed.
#
# The second shape is the one that went wrong twice: nsm_context deferred the error
# into a variable nothing ever read, and serialize did not defer at all.

def resolve_root_or_exit(start: Optional[Path] = None) -> Path:
    """Resolve the universe root, or print one line and exit 2."""
    try:
        return resolve_universes_dir(start)
    except UniverseRootError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc


def try_resolve_root(
    start: Optional[Path] = None,
) -> tuple[Optional[Path], Optional[str]]:
    """Resolve at import time without raising: `(root, None)` or `(None, error)`.

    Whoever holds the error MUST report it before using the root. `report_root_error`
    is the other half; a deferral nothing reads is worse than no deferral, because it
    turns a one-line message into a `NoneType` traceback further downstream.
    """
    try:
        return resolve_universes_dir(start), None
    except UniverseRootError as exc:
        return None, str(exc)


def report_root_error(error: Optional[str]) -> None:
    """Exit 2 with `error` if there is one. The other half of `try_resolve_root`."""
    if error is not None:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(2)
