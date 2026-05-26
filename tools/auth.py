"""
tools/auth.py — API key validation for hosted mode.

Active only when SUPABASE_URL is present in the environment.
Local/stdio mode bypasses auth entirely — this module is never imported
in that path.

Keys are stored as SHA-256 hashes in Supabase; the plaintext key is
never stored server-side.  Validated keys are cached in-process for
60 seconds to avoid a Supabase round-trip on every tool call.
"""
from __future__ import annotations

import hashlib
import os
import time
from datetime import datetime, timezone
from typing import Optional

import httpx

# key_hash -> (api_keys row dict, monotonic expiry time)
_cache: dict[str, tuple[dict, float]] = {}
_CACHE_TTL = 60.0


def _hash_key(raw: str) -> str:
    return hashlib.sha256(raw.encode()).hexdigest()


async def validate_key(raw_key: str) -> tuple[bool, str, Optional[dict]]:
    """
    Validate a raw API key against Supabase api_keys.

    Returns (valid, reason, record).
      valid:  True if the key is known and not expired.
      reason: 'ok' | 'invalid_key' | 'key_expired'
      record: the api_keys row dict if valid, else None.
    """
    key_hash = _hash_key(raw_key)
    now = time.monotonic()

    cached_record, cache_exp = _cache.get(key_hash, (None, 0.0))
    if cached_record is not None and now < cache_exp:
        return True, "ok", cached_record

    supabase_url = os.environ["SUPABASE_URL"]
    service_key = os.environ["SUPABASE_SERVICE_ROLE_KEY"]

    async with httpx.AsyncClient(timeout=5.0) as client:
        resp = await client.get(
            f"{supabase_url}/rest/v1/api_keys",
            headers={
                "apikey": service_key,
                "Authorization": f"Bearer {service_key}",
            },
            params={
                "key_hash": f"eq.{key_hash}",
                "select": "id,tier,quota,expires_at",
            },
        )

    if resp.status_code != 200 or not resp.json():
        return False, "invalid_key", None

    record: dict = resp.json()[0]

    if record.get("expires_at"):
        exp_dt = datetime.fromisoformat(record["expires_at"].replace("Z", "+00:00"))
        if exp_dt < datetime.now(timezone.utc):
            return False, "key_expired", None

    _cache[key_hash] = (record, now + _CACHE_TTL)
    return True, "ok", record
