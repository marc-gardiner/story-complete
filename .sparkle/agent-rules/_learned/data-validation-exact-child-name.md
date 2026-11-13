---
derived_from: [init-impl-project]
evidence_count: 1
last_validated: 2026-11-13
kind: judgment
paths: ["tools/"]
priority: low
auto_generated: true
---

# Check a user-given name against the root's own listing

- Accept a user-given universe or folder name only when it equals the name of a direct child of the root (`name in {p.name for p in root.iterdir() if p.is_dir()}`); never by joining it onto the root and calling `is_dir()`, which lets `""`, `"."`, `"a/.."` and, on Windows, a trailing space or dot through.
