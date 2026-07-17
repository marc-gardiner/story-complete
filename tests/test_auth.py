"""Unit tests for tools/auth.py — API key validation."""
import asyncio
import os
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

import tools.auth as auth


@pytest.fixture(autouse=True)
def clear_cache():
    auth._cache.clear()
    yield
    auth._cache.clear()


@pytest.fixture(autouse=True)
def supabase_env(monkeypatch):
    monkeypatch.setenv("SUPABASE_URL", "https://test.supabase.co")
    monkeypatch.setenv("SUPABASE_SERVICE_ROLE_KEY", "test-service-key")


def _mock_client(status_code, json_data):
    resp = MagicMock()
    resp.status_code = status_code
    resp.json.return_value = json_data
    client = AsyncMock()
    client.get = AsyncMock(return_value=resp)
    client.__aenter__ = AsyncMock(return_value=client)
    client.__aexit__ = AsyncMock(return_value=None)
    return client


# ── _hash_key ────────────────────────────────────────────────────────────────

def test_hash_key_is_64_char_hex():
    result = auth._hash_key("my-api-key")
    assert len(result) == 64
    assert all(c in "0123456789abcdef" for c in result)


def test_hash_key_deterministic():
    assert auth._hash_key("key") == auth._hash_key("key")


def test_hash_key_different_inputs_differ():
    assert auth._hash_key("key-a") != auth._hash_key("key-b")


# ── validate_key ─────────────────────────────────────────────────────────────

def test_validate_key_invalid_key():
    with patch("tools.auth.httpx.AsyncClient", return_value=_mock_client(200, [])):
        valid, reason, record = asyncio.run(auth.validate_key("bad-key"))
    assert not valid
    assert reason == "invalid_key"
    assert record is None


def test_validate_key_http_error():
    with patch("tools.auth.httpx.AsyncClient", return_value=_mock_client(500, [])):
        valid, reason, record = asyncio.run(auth.validate_key("bad-key"))
    assert not valid
    assert reason == "invalid_key"


def test_validate_key_ok():
    row = {"id": "1", "tier": "free", "quota": 100, "expires_at": None}
    with patch("tools.auth.httpx.AsyncClient", return_value=_mock_client(200, [row])):
        valid, reason, record = asyncio.run(auth.validate_key("good-key"))
    assert valid
    assert reason == "ok"
    assert record == row


def test_validate_key_expired():
    row = {"id": "2", "tier": "free", "quota": 100, "expires_at": "2020-01-01T00:00:00Z"}
    with patch("tools.auth.httpx.AsyncClient", return_value=_mock_client(200, [row])):
        valid, reason, record = asyncio.run(auth.validate_key("expired-key"))
    assert not valid
    assert reason == "key_expired"
    assert record is None


def test_validate_key_not_expired():
    row = {"id": "3", "tier": "pro", "quota": 1000, "expires_at": "2099-12-31T23:59:59Z"}
    with patch("tools.auth.httpx.AsyncClient", return_value=_mock_client(200, [row])):
        valid, reason, record = asyncio.run(auth.validate_key("future-key"))
    assert valid
    assert reason == "ok"


def test_validate_key_cache_hit_skips_httpx():
    row = {"id": "4", "tier": "free", "quota": 100, "expires_at": None}
    with patch("tools.auth.httpx.AsyncClient", return_value=_mock_client(200, [row])):
        asyncio.run(auth.validate_key("cached-key"))
    with patch("tools.auth.httpx.AsyncClient") as mock_cls:
        valid, reason, record = asyncio.run(auth.validate_key("cached-key"))
        mock_cls.assert_not_called()
    assert valid
    assert reason == "ok"
