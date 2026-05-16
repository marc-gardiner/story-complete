# Story Complete — Maintenance and Contributing

---

## Maintenance Triggers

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
2. Update the schema version reference in `CLAUDE.md` → Current Universe Status
3. Update the `schema_version` example in `nsm/test/README.md`
4. Run the full test corpus — all fixtures must pass before the version bump merges
