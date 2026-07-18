# Story Complete — Maintenance and Contributing

---

## First Contribution

### Prerequisites

- Python 3.9+
- PyYAML: `pip install -r tools/requirements.txt`

### Run the validator

```bash
# Validate all universes
python nsm/validate.py

# Validate a single universe
python nsm/validate.py --universe career-compass

# Run the full regression suite (required before any PR)
python nsm/validate.py --test
```

All fixtures must pass before opening a PR. This is the pre-PR gate.

### Create a new node

1. Read `nsm/meta.schema.yaml` and `nsm/meta.connection-types.yaml` — never infer the schema from an example file.
2. Read `docs/AUTHORING.md` for the full node format and authoring templates.
3. Name the file using the convention: `{prefix}.{kebab-case-name}.md` in the correct subfolder (see `CLAUDE.md` → File Naming Convention).
4. Run `python nsm/validate.py --universe {universe}` and resolve any errors before committing.

### Create a new universe

1. Create `universes/{name}/` with subfolders: `characters/`, `locations/`, `objects/`, `scenes/`, `stories/`, `rules/`.
2. Author `universes/{name}/universe.{name}.md` as the governance node.
3. Add a fixture under `nsm/test/` to anchor the new universe's assertions (see `nsm/test/README.md`).

### Open a PR

1. Run `python nsm/validate.py --test` — all fixtures must pass.
2. Follow the commit convention in `CLAUDE.md` → Git Commit Conventions.
3. Any scene with a `contradicts` connection is merge-blocked until resolved.

---

## Maintenance Triggers

### Universe Self-Model

After any capability change — new Pass 3 checks, new schema fields, new meta files, new serializer flags, changed outcomes, or retired features — inspect `universes/story-complete/` for necessary updates and run `python nsm/validate.py --universe story-complete`. The story-complete universe is the self-model of the product. It must remain current with every shipped capability. Drift is a documentation failure.

### Scalability Constraints

Update `nsm/meta.scalability-constraints.yaml` whenever:
- A new experimental pattern is introduced
- A known risk threshold is reached or validated
- A mitigation is proven or disproven
- The universe exceeds 20 nodes (triggers scheduled review)

Run a full graph integrity check after:
- Any new scene, story, or object is merged
- Any meta schema changes
- Any reasoning module prompt is updated (also increment `prompt_version`)
- Any rule assertion threshold changes

---

## Adding a New Test Fixture

See `nsm/test/README.md` for the fixture format, `expected.yaml` schema, file conventions, and the full fixture index.

Steps:
1. Create a subdirectory named `test.{property-being-tested}` under `nsm/test/`
2. Add the minimum node files needed to isolate the property under test
3. Add `expected.yaml` declaring expected pass/fail per pass with exact field paths and failure reasons
4. Run `python nsm/validate.py --test` and confirm the new fixture passes
5. Add the fixture to the index table in `nsm/test/README.md`

---

## Schema Version Changes

When bumping the schema version in `nsm/meta.schema.yaml`:
1. Add a changelog entry at the top of the `changelog:` block
2. Update the schema version reference in `CLAUDE.md` → Directory layout (the `meta.schema.yaml` version annotation under the `nsm/` bullet)
3. Update the `schema_version` example in `nsm/test/README.md`
4. Regenerate the authoring guide: `python tools/nsm_context.py guide` — a stale guide fails CI (BR-G10)
5. Run the full test corpus — all fixtures must pass before the version bump merges
