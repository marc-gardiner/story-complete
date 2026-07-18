# Supabase schema — hosted tier (Goal #10)

Extracted from ROADMAP Goal #10 (2026-07-17). Conditional on the Cowork connector decision.

```sql
-- Users managed by Supabase Auth (built-in)

create table api_keys (
  id           uuid primary key default gen_random_uuid(),
  user_id      uuid references auth.users not null,
  key_hash     text not null unique,       -- SHA-256 of the issued key; never store plaintext
  name         text,                       -- user-assigned label (e.g. "CI pipeline")
  tier         text not null default 'free' check (tier in ('free', 'pro', 'api')),
  quota        integer not null default 1000, -- calls per month
  created_at   timestamptz not null default now(),
  last_used_at timestamptz,
  expires_at   timestamptz
);

create table usage_events (
  id           uuid primary key default gen_random_uuid(),
  key_id       uuid references api_keys not null,
  tool_name    text not null,             -- e.g. validate_universe, continuity_test_suite
  universe_id  text,                      -- user-supplied identifier; not a FK
  called_at    timestamptz not null default now(),
  server_side_tokens integer default 0   -- non-zero only for paid Pass 4 / Continuity calls
);

create index on usage_events (key_id, called_at);
```

Row-level security: users may only read their own `api_keys` and `usage_events` rows. Key hashes are written server-side only; the plaintext key is shown once at issuance and never stored.
