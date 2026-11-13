"""Tests for tools/init_impl_project.py — one command to scaffold an implementation project.

The spec is `scene.implementation-project-initialized`; its `## Expected Outcomes` are the
assertions below. Two seams: `init_project()` called in-process, and the script run as a
subprocess (the runpy entry, the exit codes the shell sees, stdout/stderr as the user reads
them). The subprocess runs are kept to the happy path, the two failures and `--help`.

The failure tests assert the output folder does not exist afterwards: the point of the
ordering is that both pre-checks run before the first write, so a check placed after the
`mkdir` must fail them.

Real universe (`three-pigs`), not a synthetic one: the export and the serializer are the
engine's own, and a hand-made fixture would not catch writing the wrong export to a file.
"""
import json
import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

from nsm._common import CONFIG_FILENAME, UniverseRootError
from nsm._node_io import load_nodes
import tools.init_impl_project as _tool
from tools.init_impl_project import init_project

_ROOT = Path(__file__).resolve().parent.parent
_THREE_PIGS = _ROOT / "universes" / "three-pigs"
_TEMPLATE = _ROOT / "templates" / "CLAUDE.md"
_TOOL = _ROOT / "tools" / "init_impl_project.py"

pytestmark = pytest.mark.skipif(
    not _THREE_PIGS.is_dir(),
    reason="reference universes are not present (engine installed without its corpus)",
)

_SCENE = "scene.implementation-project-initialized"


def _run_script(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(_TOOL), *args],
        cwd=cwd, capture_output=True, text=True,
    )


def _broken_root_repo(tmp_path: Path) -> Path:
    """A repo whose config declares a universes_root that does not exist (BR-G12)."""
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / CONFIG_FILENAME).write_text(textwrap.dedent('universes_root = "does-not-exist"\n'))
    return repo


# ─── AC-ERROR-1 / AC-ERROR-2: fail before any write ──────────────────────────
# Written first on purpose: they pin the ordering the rest of the design depends on.

@pytest.mark.scene(_SCENE, asserts=[f"{_SCENE}/o4"], kind="adversarial",
                   nfr_checks=["rule.determinism-boundary"])
def test_unknown_universe_exits_1_and_creates_nothing(tmp_path, capsys):
    out = tmp_path / "impl"
    code = init_project("no-such-universe", out)
    captured = capsys.readouterr()
    assert code == 1
    assert "Error: universe directory not found:" in captured.err
    assert "no-such-universe" in captured.err
    assert "Traceback" not in captured.err
    assert not out.exists()


def test_unknown_universe_leaves_an_existing_empty_output_empty(tmp_path):
    out = tmp_path / "impl"
    out.mkdir()
    assert init_project("no-such-universe", out) == 1
    assert list(out.iterdir()) == []


@pytest.mark.scene(_SCENE, asserts=[f"{_SCENE}/o4"], kind="adversarial",
                   nfr_checks=["rule.determinism-boundary"])
def test_unresolvable_root_exits_2_and_creates_nothing(tmp_path, monkeypatch, capsys):
    repo = _broken_root_repo(tmp_path)
    out = tmp_path / "impl"
    monkeypatch.chdir(repo)
    code = init_project("three-pigs", out)
    captured = capsys.readouterr()
    assert code == 2
    assert captured.err.startswith("Error: ")
    assert "universes_root" in captured.err
    assert "Traceback" not in captured.err
    assert not out.exists()


def test_script_unknown_universe_exits_1_with_message_and_no_folder(tmp_path):
    out = tmp_path / "impl"
    proc = _run_script(_ROOT, "--universe", "no-such-universe", "--output", str(out))
    assert proc.returncode == 1, proc.stderr
    assert "Error: universe directory not found:" in proc.stderr
    assert "Traceback" not in proc.stderr
    assert not out.exists()


def test_script_unresolvable_root_exits_2_with_message_and_no_folder(tmp_path):
    repo = _broken_root_repo(tmp_path)
    out = tmp_path / "impl"
    proc = _run_script(repo, "--universe", "three-pigs", "--output", str(out))
    assert proc.returncode == 2, proc.stderr
    assert proc.stderr.startswith("Error: ")
    assert "universes_root" in proc.stderr
    assert "Traceback" not in proc.stderr
    assert not out.exists()


# ─── AC-ENTRY-1: discoverable, refuses an incomplete call ────────────────────

def test_script_help_names_both_flags_and_missing_flag_writes_nothing(tmp_path):
    helped = _run_script(_ROOT, "--help")
    assert helped.returncode == 0, helped.stderr
    assert "--universe" in helped.stdout and "--output" in helped.stdout

    out = tmp_path / "impl"
    no_output = _run_script(_ROOT, "--universe", "three-pigs")
    no_universe = _run_script(_ROOT, "--output", str(out))
    for proc in (no_output, no_universe):
        assert proc.returncode != 0
        assert "usage:" in proc.stderr
    assert not out.exists()


# ─── AC-HAPPY-1: a fresh project gets both spec files and the template ───────

@pytest.mark.scene(_SCENE, asserts=[f"{_SCENE}/o1", f"{_SCENE}/o2"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary"])
def test_fresh_project_gets_both_spec_files_and_the_template(tmp_path, capsys):
    out = tmp_path / "impl"
    code = init_project("three-pigs", out)
    stdout = capsys.readouterr().out
    assert code == 0
    spec = out / "story-spec"
    assert (spec / "context.md").stat().st_size > 0
    assert (spec / "universe.json").stat().st_size > 0
    assert (out / "CLAUDE.md").read_bytes() == _TEMPLATE.read_bytes()

    lines = stdout.splitlines()
    assert len(lines) == 3, stdout
    assert lines[0].startswith("three-pigs: context exported -> ")
    assert str(spec / "context.md") in lines[0]
    assert lines[1].startswith("three-pigs: ") and "nodes," in lines[1]
    assert "[JSON valid]" in lines[1] and str(spec / "universe.json") in lines[1]
    assert lines[2] == f"CLAUDE.md written -> {out / 'CLAUDE.md'}"


def test_script_fresh_project_exits_0_and_writes_everything(tmp_path):
    out = tmp_path / "impl"
    proc = _run_script(_ROOT, "--universe", "three-pigs", "--output", str(out))
    assert proc.returncode == 0, proc.stderr
    assert (out / "story-spec" / "context.md").stat().st_size > 0
    assert (out / "story-spec" / "universe.json").stat().st_size > 0
    assert (out / "CLAUDE.md").read_bytes() == _TEMPLATE.read_bytes()
    lines = proc.stdout.splitlines()
    assert lines[0].startswith("three-pigs: context exported -> ")
    assert "[JSON valid]" in lines[1]
    assert lines[2].startswith("CLAUDE.md written -> ")


# ─── AC-HAPPY-2: an existing CLAUDE.md is kept ───────────────────────────────

@pytest.mark.scene(_SCENE, asserts=[f"{_SCENE}/o3"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary"])
def test_existing_claude_md_is_kept_and_story_spec_is_still_written(tmp_path, capsys):
    out = tmp_path / "impl"
    out.mkdir()
    mine = out / "CLAUDE.md"
    mine.write_bytes(b"# my project\n")
    os.utime(mine, ns=(1_000_000_000_000_000_000, 1_000_000_000_000_000_000))
    mtime_before = mine.stat().st_mtime_ns

    code = init_project("three-pigs", out)
    stdout = capsys.readouterr().out
    assert code == 0
    assert mine.read_bytes() == b"# my project\n"
    assert mine.stat().st_mtime_ns == mtime_before
    assert (out / "story-spec" / "context.md").stat().st_size > 0
    assert (out / "story-spec" / "universe.json").stat().st_size > 0
    assert "CLAUDE.md exists, left unchanged" in stdout
    assert "CLAUDE.md written" not in stdout


# ─── AC-HAPPY-3: a re-run refreshes the spec export ──────────────────────────

@pytest.mark.scene(_SCENE, asserts=[f"{_SCENE}/o1", f"{_SCENE}/o3"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary"])
def test_rerun_replaces_a_stale_export_and_keeps_the_installed_claude_md(tmp_path, capsys):
    out = tmp_path / "impl"
    assert init_project("three-pigs", out) == 0
    capsys.readouterr()
    context, universe = out / "story-spec" / "context.md", out / "story-spec" / "universe.json"
    context.write_text("STALE-SENTINEL", encoding="utf-8")
    universe.write_text("STALE-SENTINEL", encoding="utf-8")

    assert init_project("three-pigs", out) == 0
    stdout = capsys.readouterr().out
    assert "STALE-SENTINEL" not in context.read_text(encoding="utf-8")
    assert context.read_text(encoding="utf-8").startswith("# NSM Authoring Context")
    assert "STALE-SENTINEL" not in universe.read_text(encoding="utf-8")
    assert json.loads(universe.read_text(encoding="utf-8"))["nodes"]
    assert "CLAUDE.md exists, left unchanged" in stdout
    assert "CLAUDE.md written" not in stdout


# ─── AC-HAPPY-4: unrelated content in the output folder is left alone ────────

def test_unrelated_files_in_the_output_folder_are_untouched(tmp_path):
    out = tmp_path / "impl"
    (out / "src").mkdir(parents=True)
    app = out / "src" / "app.py"
    app.write_bytes(b"print('hi')\n")

    assert init_project("three-pigs", out) == 0
    assert app.read_bytes() == b"print('hi')\n"
    added = sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file())
    assert added == ["CLAUDE.md", "src/app.py", "story-spec/context.md",
                     "story-spec/universe.json"]


# ─── AC-VERIFY-1: each file holds the right export ───────────────────────────

@pytest.mark.scene(_SCENE, asserts=[f"{_SCENE}/o1"], kind="happy-path",
                   nfr_checks=["rule.determinism-boundary"])
def test_universe_json_is_the_full_graph_and_context_md_is_the_authoring_view(tmp_path):
    out = tmp_path / "impl"
    assert init_project("three-pigs", out) == 0

    data = json.loads((out / "story-spec" / "universe.json").read_text(encoding="utf-8"))
    engine_ids = set(load_nodes(_THREE_PIGS))
    assert {n["id"] for n in data["nodes"]} == engine_ids
    assert data["edges"], "universe.json carries no edges"
    scenes = [n for n in data["nodes"] if n["type"] == "scene"]
    assert scenes and all("expected_outcomes" in n["sections"] for n in scenes)

    context = (out / "story-spec" / "context.md").read_text(encoding="utf-8")
    for heading in ("## 1. Character State Continuity", "## 2. Satisfiable World State",
                    "## 3. Graph Gaps", "## 4. Schema Quick Reference"):
        assert heading in context, f"context.md is missing {heading}"
    # The two exports must not be swapped or merged: the full graph is JSON, this is not.
    assert '"nodes"' not in context and '"edges"' not in context


# ─── Adversarial verification (build Step 8b) ────────────────────────────────
# Each test below failed against a hand-broken variant of tools/init_impl_project.py
# that the tests above let through. Log: .sparkle/.test-logs/adversarial-init-impl-project-phase-1.md

# adversarial: kills the variant that checks the universe path with exists() instead of is_dir()
def test_universe_name_that_is_a_file_under_the_root_exits_1_and_creates_nothing(
        tmp_path, monkeypatch, capsys):
    repo = tmp_path / "repo"
    (repo / "u").mkdir(parents=True)
    (repo / "u" / "notes.md").write_text("not a universe\n", encoding="utf-8")
    (repo / CONFIG_FILENAME).write_text('universes_root = "u"\n', encoding="utf-8")
    monkeypatch.chdir(repo)
    out = tmp_path / "impl"
    assert init_project("notes.md", out) == 1
    assert "Error: universe directory not found:" in capsys.readouterr().err
    assert not out.exists()


# adversarial: kills the variant that reads templates/CLAUDE.md from the current directory
def test_template_comes_from_the_tool_not_the_current_directory(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    shutil.copytree(_THREE_PIGS, repo / "universes" / "three-pigs")
    (repo / CONFIG_FILENAME).write_text('universes_root = "universes"\n', encoding="utf-8")
    (repo / "templates").mkdir()
    (repo / "templates" / "CLAUDE.md").write_bytes(b"# DECOY template in the cwd\n")
    monkeypatch.chdir(repo)
    out = tmp_path / "impl"
    assert init_project("three-pigs", out) == 0
    assert (out / "CLAUDE.md").read_bytes() == _TEMPLATE.read_bytes()


# adversarial: kills the variant that prints its own text in place of the engine's root error
def test_root_failure_prints_the_engines_message_verbatim_and_runs_no_exporter(
        tmp_path, monkeypatch, capsys):
    def _fail(*_a, **_k):
        raise UniverseRootError("sentinel: root could not be honoured")

    def _must_not_run(*_a, **_k):
        raise AssertionError("an exporter ran after the root failed")

    monkeypatch.setattr(_tool, "resolve_universes_dir", _fail)
    monkeypatch.setattr(_tool, "export_context", _must_not_run)
    monkeypatch.setattr(_tool, "serialize_universe", _must_not_run)
    out = tmp_path / "impl"
    assert init_project("three-pigs", out) == 2
    captured = capsys.readouterr()
    assert captured.err == "Error: sentinel: root could not be honoured\n"
    assert captured.out == ""
    assert not out.exists()


# adversarial: kills the variant that installs CLAUDE.md before the exports run
def test_a_failed_export_does_not_install_claude_md(tmp_path, monkeypatch):
    def _boom(*_a, **_k):
        raise OSError("disk full")

    monkeypatch.setattr(_tool, "serialize_universe", _boom)
    out = tmp_path / "impl"
    try:
        code = init_project("three-pigs", out)
    except OSError:
        code = None
    assert code != 0
    assert not (out / "CLAUDE.md").exists()


# adversarial: an empty/"." name resolves to the root itself; a name with a separator
# escapes it. Real trigger: an unset shell variable, `--universe "$NAME"`.
@pytest.mark.parametrize("name", ["", ".", "three-pigs/characters", "three-pigs/.."])
def test_universe_name_not_a_direct_child_of_the_root_exits_1_and_creates_nothing(
        tmp_path, capsys, name):
    out = tmp_path / "impl"
    code = init_project(name, out)
    captured = capsys.readouterr()
    assert code == 1
    assert "Error: universe directory not found:" in captured.err
    assert not out.exists()


# adversarial: Windows drops a trailing space when it opens a path, so "three-pigs " passes
# is_dir() and resolve() yet names no folder the root lists. Real trigger: a pasted name or a
# quoted shell variable with a trailing space. The export used to exit the process (SystemExit)
# after the output folder was made, so a SystemExit counts as its exit code here.
@pytest.mark.parametrize("name", ["three-pigs "])
def test_a_name_windows_maps_onto_a_universe_exits_1_and_creates_nothing(tmp_path, name):
    out = tmp_path / "impl"
    try:
        code = init_project(name, out)
    except SystemExit as exc:
        code = exc.code
    assert code == 1
    assert not out.exists()


def _link_dir(target: Path, link: Path) -> None:
    """A directory symlink, or on Windows without the symlink privilege, a junction."""
    try:
        os.symlink(target, link, target_is_directory=True)
    except OSError:
        if sys.platform != "win32":
            pytest.skip("cannot create a directory symlink here")
        import _winapi
        try:
            _winapi.CreateJunction(str(target), str(link))
        except OSError:
            pytest.skip("cannot create a directory link here")


# adversarial: kills the variant that compares the resolved universe parent with the unresolved root
def test_a_universe_root_reached_through_a_link_still_exports(tmp_path, monkeypatch):
    real = tmp_path / "real-universes"
    shutil.copytree(_THREE_PIGS, real / "three-pigs")
    repo = tmp_path / "repo"
    repo.mkdir()
    _link_dir(real, repo / "universes")
    monkeypatch.chdir(repo)
    out = tmp_path / "impl"
    assert init_project("three-pigs", out) == 0
    assert (out / "story-spec" / "context.md").stat().st_size > 0
    assert (out / "story-spec" / "universe.json").stat().st_size > 0


# adversarial: kills the variants that check containment without resolving the universe path
def test_a_universe_linked_in_from_outside_the_root_exits_1_and_creates_nothing(
        tmp_path, monkeypatch, capsys):
    elsewhere = tmp_path / "elsewhere"
    shutil.copytree(_THREE_PIGS, elsewhere)
    repo = tmp_path / "repo"
    (repo / "u").mkdir(parents=True)
    (repo / CONFIG_FILENAME).write_text('universes_root = "u"\n', encoding="utf-8")
    _link_dir(elsewhere, repo / "u" / "shared")
    monkeypatch.chdir(repo)
    out = tmp_path / "impl"
    assert init_project("shared", out) == 1
    assert "Error: universe directory not found:" in capsys.readouterr().err
    assert not out.exists()


# adversarial: kills the variants that drop, loosen (strip, rstrip "/", lower-case) or defer the
# exact-name check. Each alias opens the three-pigs folder, but without the check the export is
# labelled with the alias ("Three-Pigs", "three-pigs/") in universe.json and the context.md heading.
# "three-pigs/" and "./three-pigs" alias the folder on every platform; the rest on Windows only.
@pytest.mark.parametrize("name", ["Three-Pigs", "THREE-PIGS", "three-pigs/", "./three-pigs",
                                  "three-pigs/.", "three-pigs::$INDEX_ALLOCATION"])
def test_an_alias_of_a_universe_name_exits_1_and_creates_nothing(tmp_path, capsys, name):
    out = tmp_path / "impl"
    try:
        code = init_project(name, out)
    except SystemExit as exc:
        code = exc.code
    assert code == 1
    assert "Error: universe directory not found:" in capsys.readouterr().err
    assert not out.exists()


# adversarial: kills the variant that lists the root by Path.stem instead of Path.name
def test_a_universe_folder_name_with_a_dot_exports(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    shutil.copytree(_THREE_PIGS, repo / "u" / "three-pigs.v2")
    (repo / CONFIG_FILENAME).write_text('universes_root = "u"\n', encoding="utf-8")
    monkeypatch.chdir(repo)
    out = tmp_path / "impl"
    assert init_project("three-pigs.v2", out) == 0
    assert (out / "story-spec" / "universe.json").stat().st_size > 0


# adversarial: kills the variant that checks the exact name last. On Windows is_dir() on
# "three-pigs::$DATA" raises PermissionError, so an unlisted name must be refused before the
# filesystem is asked about it.
def test_an_unlisted_stream_name_is_refused_before_the_filesystem_is_asked(tmp_path, capsys):
    out = tmp_path / "impl"
    assert init_project("three-pigs::$DATA", out) == 1
    assert "Error: universe directory not found:" in capsys.readouterr().err
    assert not out.exists()
