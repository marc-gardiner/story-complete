"""The engine can report which version of itself is running.

The product's guarantee is that an author's machine and the merge gate run identical
logic. A pin nobody can read is not a pin — so the point of these tests is that the
reported version is the *real* one, not that the flag exists.
"""
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

from nsm._version import UNKNOWN, engine_version, schema_version, version_string

REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture
def pyproject_version():
    data = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    return data["project"]["version"]


def test_engine_version_matches_pyproject(pyproject_version):
    """pyproject is the single source of truth; the engine must not report a fork of it."""
    assert engine_version() == pyproject_version


def test_engine_version_is_not_unknown():
    assert engine_version() != UNKNOWN


def test_schema_version_matches_meta_schema():
    import yaml
    text = (REPO_ROOT / "nsm" / "meta.schema.yaml").read_text(encoding="utf-8")
    declared = yaml.safe_load(text.split("\n---")[0])["version"]
    assert schema_version() == str(declared)


def test_version_string_names_the_tool_and_both_versions(pyproject_version):
    s = version_string("nsm-validate")
    assert s.startswith("nsm-validate ")
    assert pyproject_version in s
    assert schema_version() in s


class TestCliSurface:
    def _run(self, script, *args):
        return subprocess.run(
            [sys.executable, str(REPO_ROOT / script), *args],
            capture_output=True, text=True, timeout=60,
        )

    def test_nsm_validate_reports_version(self, pyproject_version):
        done = self._run("nsm/validate.py", "--version")
        assert done.returncode == 0
        assert pyproject_version in done.stdout

    def test_nsm_context_reports_version(self, pyproject_version):
        done = self._run("tools/nsm_context.py", "--version")
        assert done.returncode == 0
        assert pyproject_version in done.stdout

    def test_both_tools_report_the_same_engine(self):
        """Two commands, one engine. If they disagree, the install is broken."""
        a = self._run("nsm/validate.py", "--version").stdout.split(" ", 1)[1]
        b = self._run("tools/nsm_context.py", "--version").stdout.split(" ", 1)[1]
        assert a == b
