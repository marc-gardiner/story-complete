#!/usr/bin/env python3
# Copyright (c) 2026 Marc Gardiner. All rights reserved.
# SPDX-License-Identifier: LicenseRef-PolyForm-Internal-Use-1.0.0
# The engine is source-available for internal business use only.
# See LICENSE (engine) and docs/LICENSING.md (what each license covers).
"""
Engine and schema version reporting.

The engine's guarantee is that an author's machine and the merge gate run identical
logic. That guarantee is unfalsifiable if you cannot ask either one which version it
is running — so `--version` is not a convenience, it is what makes the pin checkable.
"""

import sys as _sys
from pathlib import Path as _Path

_HERE = _Path(__file__).resolve().parent
if str(_HERE) not in _sys.path:
    _sys.path.insert(0, str(_HERE))

import tomllib
from pathlib import Path
from typing import Optional

_PYPROJECT = _HERE.parent / "pyproject.toml"

UNKNOWN = "unknown"


def _from_pyproject(path: Path) -> Optional[str]:
    if not path.is_file():
        return None
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, OSError):
        return None
    version = (data.get("project") or {}).get("version")
    return str(version) if version else None


def _from_installed_metadata() -> Optional[str]:
    try:
        from importlib.metadata import PackageNotFoundError, version
        return version("story-complete")
    except (ImportError, PackageNotFoundError):
        return None


def engine_version() -> str:
    """The version of the engine that is actually running.

    A vendored pyproject.toml beside the engine wins over installed package metadata,
    for the same reason the hooks prefer the vendored tools: in the engine's own repo
    the working copy is the truth, and a developer who has just bumped the version must
    see the bump rather than whatever was last pip-installed. When the engine is
    installed into a spec repo there is no pyproject beside it, and the metadata is the
    only answer — and the right one.

    Returns "unknown" when neither source can be read. That is a real answer, not a
    silent one: it says the version could not be determined rather than inventing one.
    """
    return _from_pyproject(_PYPROJECT) or _from_installed_metadata() or UNKNOWN


def schema_version() -> str:
    """The schema version this engine enforces.

    Reported alongside the engine version because they move independently: a spec repo
    hitting a new Pass 1 block needs to know which of the two changed under it.
    """
    from _common import _load_yaml_sections
    data = _load_yaml_sections(_HERE / "meta.schema.yaml")
    return str(data.get("version") or UNKNOWN)


def version_string(tool: str) -> str:
    return f"{tool} {engine_version()} (schema {schema_version()})"
