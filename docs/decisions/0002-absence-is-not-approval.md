# ADR 0002 — Absence is not approval

**Status:** permanent · **Enforced by:** BR-S18, BR-G16, BR-G15 · **Shipped:** v0.4.0

## Decision

A validator's silence must never be given for free. Anything the engine failed
to read is a loud failure, never a quiet absence:

- **BR-S18** — a file the naming convention declares a node (`scene.`, `character.`, …) whose JSON header cannot be parsed is a blocking Pass 1 failure naming the file. The discriminator is the **filename**, not the content: `scene.foo.md` must parse; `README.md` is invisible whatever it contains.
- **BR-G16** — a meta file that cannot be parsed is fatal, never an empty registry. An empty registry does not skip a check; it disables one while the universe reports clean.
- **BR-G15** — a fixture validates the universe it declares; a stale path fails rather than silently scanning whatever is present.

## Why

Both failure modes were demonstrated on `three-pigs`. Unreferenced broken node:
one trailing comma, `Overall: PASS`, the file never named — the author was told a
clean universe contained a scene that did not exist to the tool. Referenced
broken node: four blocking errors on four *innocent* files ("referenced node does
not exist") while the actually-broken file sat unnamed on disk. A node the loader
drops is governed by no rule in the catalogue, so BR-S18 is the entry condition
for every other rule.

## Consequences

- `parse_node` returns a `NodeFile(parse_error=…)` for node-named files, never `None`; the loader keys broken nodes by filename (they have no id — that is what is wrong with them).
- Pass 1 blocks and short-circuits the rest of the checks for that node; Passes 2–4 never meet an empty header.
- The same stance produced BR-G12 (ADR 0004): a run that validated nothing must not report success.
