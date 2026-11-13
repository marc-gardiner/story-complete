---
version: next
status: proposed
priority: low
created: 2026-11-13
threshold: T2-file-at-leverage-size
---

# Split oversized files

## Why it matters
1 production file(s) are at twice this project's line limit (500) — past the point where splitting is leverage rather than churn

## Measurement
MAX_LINES=1019 MAX_LINES_FILE=tools/nsm_context.py (futures-ledger reading 1, init-impl-project)

**Observed in**: init-impl-project
