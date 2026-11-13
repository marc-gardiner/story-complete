---
version: next
status: proposed
priority: low
created: 2026-11-13
---

# Set up the quality checks that need something first

## Why it matters
- `supply-chain` — needs the nightly CI workflow that runs it and records its reading; would catch: Are its dependencies free of known vulnerabilities?
- `licence-compliance` — needs an allow-list of the licences the project accepts; would catch: Is every dependency's licence one the project allows?
- `tech-debt-freshness` — needs the nightly CI workflow that runs it and records its reading; would catch: Are dependencies current, and is known debt shrinking?
- `diff-coverage` — needs a coverage command and its Report: path in profile.md § Commands › Coverage; would catch: Are the lines this change wrote covered by a test?
- `flake-detection` — needs the nightly CI workflow that runs it and records its reading; would catch: Do the tests give the same answer on every run?
