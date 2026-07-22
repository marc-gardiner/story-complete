"""The MCP tool surface — path confinement and transport safety.

Every tool here accepts caller-supplied strings and turns them into filesystem paths.
That is the whole of this module's risk: `universe_content` keys become write
destinations and `schema_file` becomes a read destination, so both must be confined
before they touch disk.

BUG-03, BUG-18 and BUG-19 of the 2026-07-21 sweep
(`docs/plans/bug-hunt-remediation-2026-07-21.md`).
"""

import json

import pytest

pytest.importorskip("mcp")

from tools.mcp_server import NSM_DIR, get_schema, main  # noqa: E402


# ─── BUG-19 — get_schema path confinement ────────────────────────────────────

def test_get_schema_refuses_an_absolute_path(tmp_path):
    """`NSM_DIR / rel` discards NSM_DIR when rel is absolute — the BUG-03 trap on
    the read side. The basename allowlist does not help: the caller chooses it."""
    outside = tmp_path / "meta.secrets.yaml"
    outside.write_text("stolen: true\n", encoding="utf-8")

    result = json.loads(get_schema(str(outside)))

    assert "error" in result, (
        f"get_schema returned the contents of {outside}, a file outside nsm/. The "
        "allowlist checks only the basename, and pathlib discards the left operand "
        "when the right is absolute."
    )


def test_get_schema_refuses_a_traversal_out_of_nsm(tmp_path):
    """`../../…/meta.x.yaml` satisfies `path.name.startswith("meta.")` and resolves
    anywhere on disk."""
    outside = tmp_path / "meta.secrets.yaml"
    outside.write_text("stolen: true\n", encoding="utf-8")

    import os
    rel = os.path.relpath(outside, NSM_DIR)
    result = json.loads(get_schema(rel))

    assert "error" in result, (
        f"get_schema followed the traversal {rel!r} out of nsm/ and returned the file."
    )


def test_get_schema_refuses_a_non_meta_file_in_nsm():
    """The allowlist must be checked before existence, so a caller cannot use the
    error text to distinguish files that exist from files that do not."""
    result = json.loads(get_schema("../pyproject.toml"))
    assert "error" in result


def test_get_schema_still_serves_the_meta_files():
    """Confinement must not break the tool. Every meta file in nsm/ stays readable."""
    for path in sorted(NSM_DIR.glob("meta.*.yaml")):
        served = get_schema(path.name)
        assert not served.startswith('{"error"'), f"{path.name} became unreachable"
        assert served == path.read_text(encoding="utf-8")


# ─── BUG-18 — no transport binds without authentication ──────────────────────

@pytest.mark.parametrize("transport", ["streamable-http", "sse"])
def test_a_network_transport_refuses_to_start(monkeypatch, transport):
    """The server has no authentication backend, so it must not open a port.

    It previously bound with no middleware whenever `SUPABASE_URL` was unset —
    auth as a side effect of an unrelated environment variable. The Supabase
    backend is gone; the refusal is what replaces it.
    """
    monkeypatch.setenv("MCP_TRANSPORT", transport)
    monkeypatch.setenv("MCP_HOST", "0.0.0.0")

    with pytest.raises(SystemExit) as exc:
        main()

    assert exc.value.code == 2


def test_the_refusal_names_the_transport_and_why(monkeypatch, capsys):
    monkeypatch.setenv("MCP_TRANSPORT", "streamable-http")

    with pytest.raises(SystemExit):
        main()

    message = capsys.readouterr().err
    assert "streamable-http" in message
    assert "stdio" in message


def test_no_auth_backend_remains_importable():
    """`tools/auth.py` and the API-key middleware are deleted, not disabled.

    A dormant auth path is one environment variable away from being trusted again,
    which is exactly how BUG-18 happened.
    """
    import tools.mcp_server as server

    assert not hasattr(server, "_ApiKeyMiddleware")
    with pytest.raises(ModuleNotFoundError):
        import tools.auth  # noqa: F401
