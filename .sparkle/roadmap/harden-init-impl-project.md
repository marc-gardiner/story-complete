---
version: next
status: proposed
priority: low
created: 2026-11-13
---

# Harden the implementation-project setup tool

## Why it matters
- **An OSError after the up-front checks is not caught** — a read-only or full output disk prints a Python traceback and can leave `story-spec/` with one new file and one stale one, so an implementation session reads a mixed export without knowing it.
- **`CLAUDE.md` presence is checked with `exists()`, not `is_file()`** — a folder named `CLAUDE.md` in the project counts as "exists, left unchanged", so the project gets no template and the message says it is fine.

## Measurement
HOTSPOTS=tools/init_impl_project.py

**Observed in**: init-impl-project
