---
version: next
status: proposed
priority: low
created: 2026-11-13
threshold: T3-import-count
---

# Reduce module coupling

## Why it matters
one production file now imports 19 modules (limit 15) — the coupling that makes a file hard to move

## Measurement
MAX_IMPORTS=19 MAX_IMPORTS_FILE=tools/mcp_server.py (futures-ledger reading 1, init-impl-project)

**Observed in**: init-impl-project
