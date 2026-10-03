"""The pre-commit hook template, run for real (BR-G12, BUG-A16, BUG-A17).

The hook is the last check on an author's machine, and its failure mode is the one the
engine's own rules exist to prevent: reporting green over work it never validated. A
grep over the script's text cannot show that — the defects were in what the script
*did* with a particular commit — so these build a throwaway git repo and run it.

Skipped where `bash` or `git` is missing; both ship with Git for Windows and every CI
runner this repo uses.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parent.parent
_HOOK = _ROOT / "templates" / "spec-repo" / "pre-commit"

def _bash():
    """Git's own bash where there is one. On Windows a bare `bash` on PATH is usually
    WSL's launcher, which fails with no distribution installed."""
    git = shutil.which("git")
    if git:
        for rel in ("../bin/bash.exe", "../../bin/bash.exe", "../usr/bin/bash.exe"):
            candidate = (Path(git).parent / rel).resolve()
            if candidate.is_file():
                return str(candidate)
    return shutil.which("bash")


_BASH = _bash()

pytestmark = pytest.mark.skipif(
    not (_BASH and shutil.which("git")), reason="needs bash and git"
)


def _node(header: dict) -> str:
    return "```json\n" + json.dumps(header, indent=2) + "\n```\n\n# Node\n"


def _universe_files(root: str) -> dict:
    base = {"version": "1.0", "status": "active", "owned_by": "t"}
    return {
        f"{root}/demo/characters/character.c.md": _node({"id": "character.c", "type": "character", **base}),
        f"{root}/demo/locations/location.l.md": _node({"id": "location.l", "type": "location", **base}),
        f"{root}/demo/objects/object.o.md": _node({"id": "object.o", "type": "object", **base}),
        f"{root}/demo/scenes/scene.s.md": _node({
            "id": "scene.s", "type": "scene", **base, "primary_character": "character.c",
            "location": "location.l", "object": "object.o"}),
    }


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)


def _repo(tmp_path: Path, root: str, toml: bool) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q")
    _git(repo, "config", "user.email", "t@example.com")
    _git(repo, "config", "user.name", "t")
    if toml:
        (repo / ".story-complete.toml").write_text(f'universes_root = "{root}"\n', encoding="utf-8")
    for rel, text in _universe_files(root).items():
        path = repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "seed", "--no-verify")
    return repo


def _run_hook(repo: Path, tmp_path: Path, context_body: str = "") -> subprocess.CompletedProcess:
    """Run the template against the SOURCE tree's engine, never an installed copy."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    py = Path(sys.executable).as_posix()
    shims = {
        "nsm-validate": f'exec "{py}" -c "import sys; from nsm import _cli; sys.exit(_cli.main())" "$@"\n',
        "nsm-context": context_body + f'exec "{py}" "{(_ROOT / "tools" / "nsm_context.py").as_posix()}" "$@"\n',
    }
    for name, body in shims.items():
        shim = bin_dir / name
        shim.write_text("#!/usr/bin/env bash\n" + body, encoding="utf-8", newline="\n")
        shim.chmod(0o755)  # a no-op on Windows; on Linux an unexecutable shim is "Permission denied"
    hook = tmp_path / "pre-commit"
    # The checkout may carry CRLF; bash does not forgive a trailing \r.
    hook.write_bytes(_HOOK.read_bytes().replace(b"\r\n", b"\n"))
    env = dict(os.environ, PYTHONPATH=str(_ROOT), PATH=f"{bin_dir.as_posix()}{os.pathsep}{os.environ['PATH']}")
    return subprocess.run([_BASH, hook.as_posix()], cwd=repo, capture_output=True, text=True, env=env)


@pytest.mark.parametrize("root,toml", [("universes", False), ("universe", True), ("spec/universes", True)])
def test_a_commit_that_only_deletes_a_referenced_node_is_validated(tmp_path, root, toml):
    """BUG-A16: `--diff-filter=ACM` hid deletions, so deleting `object.o` — which
    `scene.s` references — staged nothing the hook could see and it exited 0."""
    repo = _repo(tmp_path, root, toml)
    _git(repo, "rm", "-q", f"{root}/demo/objects/object.o.md")
    proc = _run_hook(repo, tmp_path)
    assert "validating universe: demo" in proc.stdout, (
        f"the hook never validated the universe a delete-only commit touched:\n"
        f"{proc.stdout}\n{proc.stderr}")
    assert proc.returncode != 0, "a dangling reference was committed past the hook"


@pytest.mark.parametrize("root,toml", [("universes", False), ("universe", True), ("spec/universes", True)])
def test_the_hook_finds_universes_under_whatever_root_the_repo_declares(tmp_path, root, toml):
    """BUG-A17: the prefix came from `realpath --relative-to` (GNU-only) with a guessed
    `universes` fallback, so on macOS a declared root matched no staged path."""
    repo = _repo(tmp_path, root, toml)
    path = repo / root / "demo" / "scenes" / "scene.s.md"
    path.write_text(path.read_text(encoding="utf-8") + "\nedited\n", encoding="utf-8")
    _git(repo, "add", "-A")
    proc = _run_hook(repo, tmp_path)
    assert "validating universe: demo" in proc.stdout, proc.stdout + proc.stderr
    assert proc.returncode == 0, proc.stdout + proc.stderr


def test_deleting_a_whole_universe_does_not_block_on_nothing_to_validate(tmp_path):
    repo = _repo(tmp_path, "universes", False)
    # A second universe keeps `universes/` on disk after the delete; with none left, an
    # engine running from the source tree falls back to its own universes/ beside it.
    keep = repo / "universes" / "keep" / "characters" / "character.k.md"
    keep.parent.mkdir(parents=True)
    keep.write_text(_node({"id": "character.k", "type": "character", "version": "1.0",
                           "status": "active", "owned_by": "t"}), encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", "second universe", "--no-verify")
    _git(repo, "rm", "-rq", "universes/demo")
    proc = _run_hook(repo, tmp_path)
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert "no longer exists" in proc.stdout


def test_an_unresolvable_prefix_blocks_instead_of_guessing(tmp_path):
    """A prefix the hook cannot compute is the unresolvable-root case, and BR-G12 says
    that is blocking — never a substituted default. The engine is made to answer
    `root` but not `root --relative-to`, the shape a stale engine on a colleague's
    machine would have."""
    repo = _repo(tmp_path, "universe", True)
    path = repo / "universe" / "demo" / "scenes" / "scene.s.md"
    path.write_text(path.read_text(encoding="utf-8") + "\nedited\n", encoding="utf-8")
    _git(repo, "add", "-A")
    stale = 'case "$*" in *--relative-to*) echo "unrecognized arguments" >&2; exit 2;; esac\n'
    proc = _run_hook(repo, tmp_path, context_body=stale)
    assert proc.returncode != 0, "the hook passed a commit it could not locate the universes for"
    assert "validating universe" not in proc.stdout


def test_the_hook_does_not_carry_a_hardcoded_fallback_prefix():
    code = "\n".join(line for line in _HOOK.read_text(encoding="utf-8").splitlines()
                     if not line.lstrip().startswith("#"))
    assert "realpath --relative-to" not in code
    assert '|| echo "universes"' not in code
