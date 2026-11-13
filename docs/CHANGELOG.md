# Story Complete — Changelog

All notable changes to the Story Complete validator, schema, and corpus.
Entries follow the section order: Added → Changed → Fixed → Removed.

Released entries at v0.5.0 and earlier name the conformance arms **Marionette**, the
name they carried when those releases shipped. The name is retired — see
[ADR 0007](decisions/0007-continuity-not-marionette.md). Historical entries are left as
written; a changelog records what was true at the time.

---

## [Unreleased — one command starts an implementation project] — 2026-11-13

`python tools/init_impl_project.py --universe <name> --output <dir>` now sets up an
implementation project in one step: the spec export in `story-spec/` and a `CLAUDE.md` that
describes it. Before, that was two manual steps in `docs/SETUP.md`, and the `CLAUDE.md` they
installed told sessions that `story-spec/context.md` held the whole graph when it holds only the
authoring view.

### Added
- **`tools/init_impl_project.py`**: writes `story-spec/context.md` (the authoring export) and
  `story-spec/universe.json` (every node and edge), and copies `templates/CLAUDE.md` to
  `<dir>/CLAUDE.md` only when the project has none. `story-spec/` is rewritten on every run; an
  existing `CLAUDE.md` is kept and reported. An unknown universe exits 1 and an unresolvable
  universe root exits 2 (BR-G12), both before anything is written. It calls the two exporters
  in-process and runs no validator. The ROADMAP item spelled it `init-impl-project.py`; the
  file name uses an underscore, like the other tools.
- `scene.implementation-project-initialized` in the self-model, attached to
  `object.authoring-context`.

### Changed
- `templates/CLAUDE.md` now says what each `story-spec/` file holds, and points sessions at
  `story-spec/universe.json` for node IDs and each scene's `## Expected Outcomes`.
- `docs/SETUP.md` § "Starting an Implementation Project": the manual export and copy steps are
  replaced by the one command, the conventions table gains a `story-spec/universe.json` row, and
  the wrong claim that `context.md` holds all nodes and connections is gone.

### Removed
- The "Implementation Project Templates" item from `docs/ROADMAP.md` (it moved here).

---

## [Unreleased — SPIDR is Mike Cohn's] — 2026-11-07

The SPIDR gate now uses Mike Cohn's five splits: Spike, Paths, Interfaces, Data, Rules
([source](https://www.mountaingoatsoftware.com/blog/five-simple-but-powerful-ways-to-split-user-stories)).
It had read S as "Split" and P as "Performance", while `meta.invest-gate.yaml` already named
Cohn's five, so the engine disagreed with itself. P is now a new check, for a story that carries
more than one path through a fork; the quantitative-rule check that used to be P now counts as R.
**Breaking under `docs/VERSIONING.md`:** a story that already triggered two dimensions in a spec
repo can now reach three through P and be blocked. No reference universe is blocked; three carry
a two-dimension soft signal and now say why in `decision_log`. `nsm-validate` exits 0 on WARN.

### Added
- **BR-SP8 `spidr.p-multiple-paths`** (inform): a scene that leads to two or more participating
  scenes in the same story's `scenes[]`, so the user can go more than one way within it.
  `leads_to` is read from both ends of the edge, as the branching check reads it (BUG-C15). A
  retired target does not count, and neither does a branch into another story, which is already
  split. Fixtures `test.spidr-p-multiple-paths` and `test.spidr-p-retired-path` (corpus is 133);
  unit tests for a fork, a single path, a fork declared only through `follows_from`, a retired
  path and a branch into another story.
- `decision_log` entries on the three reference stories that carry a two-dimension soft signal:
  `story.assault-on-castle-ravenloft` (Curse of Strahd), `story.design-validation`
  (Requirements Conflict), and `story.validation-driven-iteration` (self-model; it already
  carried a P + R soft signal under the old letters, with no entry). Any `decision_log` also
  silences the scope-narrowing inform for an undocumented `follows_from`, so each story gains a
  second entry giving that dependency's reason, taken from its own `entry_conditions`, rather
  than silencing it by accident.

### Changed
- **`nsm/meta.spidr-gate.yaml` is version 2.0.** S is Spike (what the team must learn before it
  can size the story; Pass 4 only, as Split was). P is Paths.
- **BR-SP1 is `spidr.r-quantitative-rule`, dimension R.** A rule with `escalation_threshold` is a
  measurable bound a first story can relax and a later one enforce, which is Cohn's rules split.
  Same condition, same participation guard (BUG-C14). Fixtures renamed:
  `test.spidr-p-quantitative` → `test.spidr-r-quantitative`, and
  `test.spidr-p-dimension-retired-rule` → `test.spidr-r-dimension-retired-rule`. A story that
  triggered both the quantitative check and more than two rules now counts one dimension (R), not
  two (P and R).
- The letters now match in `meta.story-taxonomy.yaml`, `meta.domain-vocabulary.yaml`,
  `meta.reasoning-modules.yaml` (the Pass 4 module's S), `docs/BUSINESS-RULES.md`,
  `docs/README.md`, `docs/AUTHORING.md`, the self-model's `rule.spidr-gate`, and the Plausible
  README (its quantitative inform is now SPIDR R).
- `tests/test_pass3_spidr.py` builds the real `UniverseGraph` rather than passing a dict, since
  the P check reads `leads_to` through `graph.targets`.
- Four fixtures' expectations move with the new P check: `test.branching-outcomes-required-fail`
  and `-via-follows-from` (their fork's two targets are in the story, so P informs), and
  `test.golden-requirements-conflict` and `test.golden-story-complete` (the new P informs, the
  Requirements Conflict story's 1-dimension inform becoming a 2-dimension warn, and the
  scope-narrowing informs the new `decision_log` entries answer).

### Fixed
- The self-model's `rule.spidr-gate` section heading and dimension lines showed `â€"` for each
  dash (text that had been decoded with the wrong encoding); the rewritten lines use a real dash.

---

## [Unreleased — the hooks and the merge gate tell the truth] — 2026-11-03

The editor hook now shows Claude the findings it blocks on, and says so when it could not
validate at all; before, both reached only a debug log and every edit looked clean. The
pre-commit hook now checks what is being committed, not what is on disk. A story's typed
entry condition must point at something real, the same rule scenes already followed. Outcome
IDs no longer shift when an outcome is deleted. Sixteen fixes from the 2026-11-03 bug hunt
([plan](plans/bug-hunt-remediation-2026-11-03.md)). No reference universe is newly blocked,
and no content hash changes.

### Added
- **BR-I23: a typed story entry condition must resolve** (block; genre-overridable through
  `precondition_satisfiability`). A story's `entry_conditions[]` entry with `source` and
  `outcome` must name a participating node that declares that outcome, as BR-I8 already
  required of scene preconditions. A typo'd source passed silently (BUG-D05). Fixture
  `test.story-entry-condition-unresolved` (corpus is 131); BR-S24's empty-outcome check now
  covers story entry conditions too.
- `tests/test_protect_files.py`, `tests/test_workflows.py`, and a ratchet in
  `tests/test_ratchets.py` that fails on any `.get("pass_threshold", default)`.

### Changed
- **The protected-file fence watches shell commands** (BUG-D15). A Bash or PowerShell command
  that names a protected file and writes to it (`sed -i`, a redirect, `tee`, `rm`, `git
  checkout`, a Python `open(..., 'w')`) is blocked like an Edit. It reads command text, so it
  is a speed bump, not a wall; its limits are written down in BUSINESS-RULES § Protected File
  Fence, whose file list now matches the hook's (it was missing three files).

### Fixed
- **The editor hook's findings never reached Claude** (BUG-D01). It printed them to stdout
  with exit 0, which Claude Code sends to its debug log. Blocking findings now go to stderr
  with exit 2.
- **A validator crash in the editor hook looked like a clean pass** (BUG-D06). A missing
  `nsm-context`, a non-zero exit other than 1, or unreadable output now says "This edit was
  NOT validated".
- **The editor hook validated nothing in a default-layout spec repo** (BUG-D16). It resolved
  the root from the edited file's folder; it now uses the project directory.
- **The fence blocked without saying why** (BUG-D07). Its reason went to stdout; Claude only
  sees stderr for a block.
- **Pre-commit validated the working tree, not the commit** (BUG-D04); **missed the universe
  a node was moved out of** (BUG-D03); and **validated nothing when the root path held a
  regex character** such as `+` (BUG-D08).
- **The backfill renumbered outcome IDs by position** (BUG-D02), so deleting `o1` re-keyed
  every recorded verdict. Well-formed IDs now stay; new ones count up from the highest in use
  (BR-S20). It also **exited 0 on a universe that does not exist** (BUG-D11); now exit 2.
- **Continuity crashed on `pass_threshold: null`** for a scene with no test result
  (BUG-D09).
- **Adding a final newline after trailing spaces changed a node's hash** (BUG-D10). ADR 0006
  records it as the third correction; no existing hash moves.
- **The release workflow could overwrite a published wheel** (`--clobber`, BUG-D12); **the
  merge gate asked for a pip cache a spec repo cannot key** (BUG-D13); **action inputs were
  pasted into shell scripts** instead of passed through `env:` (BUG-D14).

---

## [Unreleased — the roadmap's last open bugs] — 2026-11-03

A loop between two stories now blocks the way a loop between two scenes always has, and
`nsm-context root` now exits 2 (not 1) when it cannot find the universes, the same as every
other command. No reference universe had a story loop, so nothing that validated before is
newly blocked.

### Added
- Fixture `test.circular-story-follows-from` (corpus is 130).

### Fixed
- **Circular `follows_from` among stories was never detected** (BR-I2). The rule says "any
  scene or story transitively follows from itself", but check 3.1 only ever got the scenes, so
  story A following story B following story A validated clean. Pass 3 now runs the same check
  over every participating story, including stories deferred for an unauthored scene: a loop is
  wrong however finished its scenes are.
- **`nsm-context root` exited 1 on an unresolvable root** (BR-G12). Both of its root failures
  (a declared root that does not exist, and a root outside `--relative-to DIR`) now exit 2, the
  code BR-G12 keeps for "the root could not be resolved". Exit 1 stays reserved for "a universe
  failed validation". The pre-commit hook only tests for non-zero, so it behaves the same.

### Removed
- `httpx` and `uvicorn` as direct dependencies in `requirements.txt`; both still arrive through
  `mcp`. The lockfiles keep every pin; only their `# via` comments changed.

---

## [Unreleased — the known-bug backlog is closed] — 2026-10-03

The validator, hook and serializer no longer pass over things they never checked. Eleven open
bugs from the 2026-08-28 sweep and two from the 2026-07-21 sweep are fixed, so a misspelt
universe assertion, a deleted node, a `v1`/`v1.0` milestone mix-up and a condition nothing
can satisfy each now show up as a finding instead of a green run. Schema v1.21.

### Added
- **BR-A1** (Pass 4): an assertion naming a subject that is not a node is a block, against the
  universe node. One check ahead of the dispatch covers every assertion type (BUG-A12).
- **BR-S24** (Pass 1): a scene precondition whose `outcome` key is `null`, blank or not a string
  is a block (BUG-33). Fixture `test.precondition-empty-outcome`.
- `assertion_type` vocabulary and an `assertions[].type` row in `enum_enforcement`, so BR-S17 blocks
  a misspelt assertion type at Pass 1 (BUG-A13). Drift tests tie the vocabulary to the
  documented types and to the Pass 4 branches.
- `nsm-context root --relative-to DIR` — the root as a repo-relative path, or exit 1 if it is not
  inside DIR (exit 2 since 2026-11-03). The pre-commit hook uses it.
- `fixture_count` in `nsm/test/CORPUS.yaml`; `--test` fails when the count on disk differs (BUG-A18).
- Fixtures `test.milestone-spelling-equivalence`, `test.condition-satisfied-only-by-unauthored`,
  `test.pass4-unresolved-subject`, `test.pass4-unknown-assertion-type`,
  `test.precondition-empty-outcome` (corpus is 129).
- `tests/test_pre_commit_hook.py` runs the hook template against a throwaway git repo, and
  `tests/test_canonical.py` pins the content-hash form. A ratchet makes `_header._is_typed_precondition`
  the only definition of a typed precondition.

### Changed
- **Milestones have one ordering** (BUG-A08, A09, A15; BR-I17): trailing `.0` is insignificant
  (`v1` = `v1.0`), a pre-release sorts before its release (`v2.0-rc1` < `v2.0`), a blank milestone is
  evergreen everywhere. `--as-of v1` no longer stubs every `v1.0` node. The boundary report counts
  equivalent spellings as one milestone. Format documented on `scene.milestone` / `story.milestone`.
- **BR-I13** blocks a condition whose `satisfied_by` names only stub, draft or deprecated scenes,
  and says which (BUG-A11).
- **Pass 4** no longer skips an assertion it cannot evaluate: an unresolvable subject is BR-A1, an
  unhandled type is a block (BUG-A12, A13). Two unit tests that asserted the old silence were rewritten.
- **The pre-commit hook** validates commits that only delete nodes (`ACMRD`) and asks the engine for
  its path prefix instead of `realpath --relative-to` plus a guessed fallback; a prefix it cannot get
  blocks the commit (BUG-A16, A17).
- **The serializer** resolves a condition-sourced typed precondition to the condition's `assertion`
  instead of `resolved: null` (BUG-32), and shares the validator's typed-precondition test.
- **Content hash** (ADR 0006 § Second correction): text before a header fence is hashed under a
  length-prefixed boundary, so moving a line across the fence rots the hash (BUG-A14). A node with no
  preamble hashes exactly as before — 1,037 of 1,053 hashable files unchanged; the 16 that move are
  unsigned, so no signature is affected.
- `universes/curse-of-strahd/scenes/scene.vallaki-arrival.md`: its one `"outcome": null` now names
  `vallaki-journey-begun`, matching the other condition-sourced preconditions.

### Fixed
- `_pass2` read a node's status four ways that returned `None` for `status: null` where
  `node_status` returns `active`, skipping BR-DP2. It now asks `_participation.header_status`, and
  the ratchet matches the read whatever the local variable is called (BUG-A10).
- The BUG-A10 repro asks Pass 2 directly rather than the whole pipeline: since BUG-A06 a null status
  is blocked at Pass 1 and Pass 2 never runs for that node.

---

## [Unreleased — a null list field no longer crashes the validator] — 2026-10-02

A node with `"follows_from": null` (or `null` in any other list field) used to end the run
with an uncaught `TypeError` traceback that named no node and no field. A null list is now
read the same as an absent one, so validation carries on.

### Fixed
- **Every list-valued header read is null-safe** (BUG-A07). Thirty-four
  `.get(key, [])` / `.get(key, {})` reads across `nsm/` and `tools/` became
  `.get(key) or []`, because the default only applies when the key is *absent*. Covers
  `secondary_characters`, all connection lists (including the variable-keyed loop in Pass 2),
  `scenes`, `rules`, `tags`, `preconditions`, `produced_by`, `connections`, and the
  visualiser's `world_change` / `emotional_arc`.
- Null is treated as absent, as BR-S23 already says. No new finding is raised for it; a
  Pass 1 "list field must be a list" check was not added.

### Added
- Ratchet `test_list_header_fields_are_read_null_safe` (AST sweep over `nsm/` and `tools/`)
  fails on any new unguarded read of a header field; non-header reads are allow-listed.
- BUG-A07's repro test is un-gated and now runs in the normal suite.

---

## [Unreleased — an empty required reference no longer passes validation] — 2026-10-02

A scene whose `primary_character`, `location` or `object` is `null`, `""` or whitespace is
now blocked. Before, it validated clean and quietly dropped out of object coverage,
character coverage and focalization.

### Changed
- **BR-S1 (Pass 1) tests the value, not just the key** (BUG-A06, ruled 2026-09-24). A
  required field that is present but `null`, `""` or whitespace blocks, with wording
  separate from "absent". Empty lists/objects are not caught, because some required list
  fields (a stub story's `scenes`) may legitimately be empty. No corpus node changes.
- **Pass 2 reports an empty reference instead of skipping it** for a scene's
  `primary_character` / `location` / `object`, a story's `character` and an eval_result's
  `scene_id`. Either half now catches the case on its own.

### Added
- Fixture `test.schema-empty-required-field`; Pass 2 unit tests for the three sites.

### Fixed
- BUG-A06. Its repro test is un-gated and now runs in the normal suite.

---

## [Unreleased — a blank resolution_note no longer clears a contradiction] — 2026-10-02

A scene with a `contradicts` connection stays merge-blocked until **both** scenes carry a
real `resolution_note`. A key with no text in it no longer counts as a documented decision.

### Changed
- **BR-I5 now reads the value, not the key, and checks both endpoints** (BUG-A04, ruled
  2026-09-24). `resolution_note: ""`, whitespace-only and `null` all leave the block in
  place; a note on only one of the two scenes also leaves it in place. If the other scene is
  missing or a stub, only the declaring scene is checked (Pass 2 reports the broken link).
  The two real `contradicts` edges in the corpus are both downgraded to warn by the
  `contract` genre, so no existing verdict changes.
- The self-model scene `scene.contradiction-flagged` now says the same thing the code does.

### Added
- Fixtures `test.contradiction-empty-note`, `test.contradiction-one-sided-note`,
  `test.contradiction-resolved`; unit tests for blank notes on either endpoint.

### Fixed
- BUG-A04. Its repro test is un-gated and now runs in the normal suite.

---

## [Unreleased — partial runs never read as pass] — 2026-10-02

A Continuity run whose results cover only part of the suite no longer reports a clean
`pass` over the part nothing judged. It names those scenes, blocks the ones with no
results at all, and stops claiming it answered pass/fail.

### Changed
- **BR-CT8 also fires when the suite ran but none of a scene's covering tests has a
  result** (block). Before, the check skipped such a scene. The BR-CT8 next-instruction
  now reads "Make the tests covering … run and pass", which fits both cases.
- **`answered` drops `pass/fail` whenever `conformance_unknown` is non-empty.** No new
  report fields; report version stays `1.1` (ruling (b), 2026-09-24).
- **The eval writer skips only scenes Layer 3 could not run on.** A scene listed as
  unknown because one outcome had no result still gets its `eval_result`, with that
  outcome recorded as `unknown`. Otherwise the new listing would have thrown away real
  evidence, including failures.

### Fixed
- **BUG-A01 — Continuity reported `pass` over outcomes it never judged.** Take a manifest
  with results for some scenes but not others. It is not collection-only, so the report
  claimed `answered: [coverage, pass/fail]`. A scene whose covering tests had no result
  was skipped by BR-CT8, and its outcomes became `unknown` while `conformance_unknown`
  stayed empty. The run then said `pass`, over a test whose real verdict could have been
  a failure. Now any scene with an unjudged outcome is listed in `conformance_unknown`
  (which already makes the result at least `warn`). Collection-only runs are unchanged:
  they already say they did not answer pass/fail. The repro in
  `tests/test_bughunt_repro_2026_08_28.py` is un-gated. Self-model outcome
  `partial-run-never-reads-as-pass` on `object.test-continuity`.

---

## [Unreleased — reference shape check] — 2026-09-25

A header field written in the wrong shape (a list where a node ID belongs) now gets a
finding that names the field, instead of a traceback that ends the run.

### Added
- **BR-S23** — reference-valued header fields must have the shape later passes read them
  with: `primary_character`, `location`, `object` are strings, `secondary_characters`
  entries are strings, and `context_refs` is an object of string node IDs. Blocking, Pass 1.
  Fixture `test.reference-shape-invalid`. Shape rule for `context_refs` recorded in
  `meta.variable-injection.yaml`.

### Fixed
- BUG-B01: a malformed `context_refs` crashed variable resolution with a `TypeError`.
- BUG-B02: a list- or object-valued scene reference crashed Pass 2 with an unhashable-type
  `TypeError`. Both repros (`tests/test_bughunt_repro_2026_09_25.py`) are un-gated.

---

## [Unreleased — ratification disabled] — 2026-09-24

Ratification is not earning its place. Source control already records who authorised a
change and what changed, and a reviewed pull request is the approval, tied to real
accounts, where a signature's `by` is free text. What a signature added on top was a
per-node check that approved content had not moved. In practice that turned every edit
to a signed node into a re-sign chore. Switched off, not removed.

### Added
- **`DISABLED` rule status** in `docs/BUSINESS-RULES.md`: implemented and kept, switched
  off by a recorded decision, not enforced and not required to have a covering fixture.
  `nsm/check_rule_coverage.py` excludes it alongside GAP and DEPRECATED.
- **A Pass 1 inform when signatures are present but unchecked**
  (`schema.ratification-disabled`): one inform on the universe node, e.g. *"2 of 4 nodes
  carry a ratified block — ratification is disabled, so none of these signatures is
  verified"*. A universe with no `ratified` block sees nothing. Accepted input that is not
  enforced has to say so (ADR 0002).
- `nsm-ratify` prints a notice on every signing run saying the validator will not verify
  the signature.

### Changed
- **BR-S19 is DISABLED. Behaviour change: editing a node that carries a `ratified` block
  is no longer a Pass 1 block, and neither is a malformed `ratified` block.** The
  "N of M nodes signed" coverage inform is replaced by the inform above. The switch is
  `nsm/_pass1.RATIFICATION_ENABLED`; `_p1_check_ratified` and the coverage inform are
  kept intact, and `tests/test_ratify.py` still runs their whole contract with the switch
  forced on, so switching back is proven to work. Re-enabling is a decision, not a fix,
  and BUG-A14 must be fixed first.
- **Schema v1.20.** `ratification_semantics` gains `status: disabled`, and its
  `stale_signature`, `unverifiable_signature` and `signature_coverage` severities read
  `disabled`. The `ratified` field description on every node type says it is accepted but
  not verified. No field added or removed; no existing node needs a change. The
  canonicalization is untouched: BR-S21 (`sealed`) and BR-CT6 still use it, and BR-S21
  stays ACTIVE because it protects evidence, not approval. The corpus pin and the
  generated authoring guide follow.
- Self-model: `object.ratification-signer`, `story.ratification`, `scene.node-ratified`
  and `scene.stale-signature-detected` are `deprecated`. `object.nsm-validator` replaces
  `stale-signature-blocked` and `signature-coverage-reported` with `signatures-not-verified`.
  Active references to the retired story are removed, so no BR-DP2 warning is left.
- `test.stale-ratification-signature` now proves the check is off: the stale node
  passes, and Passes 2–3 run and report the findings the old Pass 1 block used to hide.
- BR-W2 is unchanged — `nsm-rename` still never renews a signature it invalidates;
  `tests/test_rename.py` proves the broken signature would block with the switch on.

### Removed
- The Chronium migration item (re-sign 11 nodes under the engine hash). There is nothing
  to migrate to while the engine does not check signatures.

---

## [Unreleased — bug-hunt remediation: the 2026-08-28 sweep] — 2026-09-24

Fixes for BUG-A03, BUG-A05 and BUG-A02 in `docs/plans/bug-hunt-remediation-2026-08-28.md`.
Each fix landed behind its committed repro, which failed first for the diagnosed mechanism
and is now un-gated as a permanent regression test.

### Added
- **BR-S22 — node IDs are unique within a universe** (BUG-A05). **Behaviour change: two
  node files declaring the same `id` are now a blocking Pass 1 failure naming both
  files.** `load_nodes` keyed the graph on `id` with no collision guard, so the later file
  in path order silently replaced the earlier one — its world changes, preconditions and
  connections dropped, no diagnostic. The usual cause is copying a node file and editing
  the prose before the `id`. Outcome IDs (BR-S20) and manifest `test_id`s already had
  this guard; the graph's own primary key did not. The loader now keeps both: the first
  claimant under its id, the later one under its relative path with `duplicate_of` set,
  and `_p1_check_duplicate_id` blocks on it. Collisions are detected before the tag
  filter, because a duplicate is a fact about the universe on disk. New fixture
  `test.duplicate-node-id`. No universe in the corpus holds a duplicate, so no existing
  verdict changes. Tools that read `load_nodes` without validating (e.g. `nsm-serialize`)
  now see both files rather than one chosen silently.

### Fixed
- **BR-G19 now covers every entry point that produces a verdict** (BUG-A03).
  **Behaviour change: `nsm-validate --universe X` and `nsm-validate --path X` over a
  directory holding no node files now exit 2 instead of reporting `Overall: PASS`, exit
  0.** BR-G19 landed on the no-flag branch only, and `action.yml` runs the `--universe`
  form whenever a universe is named — so a spec repo whose named universe was empty (a
  sparse checkout, a bad merge, a renamed folder) had a required status check passing
  over zero nodes. All three branches of `_cli._main` now call one guard,
  `_refuse_empty`, instead of the no-flag branch carrying its own copy. The ratchet
  `test_every_entry_point_refuses_a_zero_node_scope` runs all three branches, in text
  and JSON, against an empty directory. `action.yml` needs no change: its validate step
  runs under `set -euo pipefail`, so exit 2 fails the check.
- **The pytest extractor no longer discards every class-based test's result** (BUG-A02).
  `run_suite` rebuilt each result's `test_id` from junit's dotted `classname`, turning
  `tests/test_x.py::TestG::test_b` into `tests/test_x/TestG.py::test_b`, a path that does
  not exist. `build_manifest` then filtered `results[]` down to ids in `tests[]`, so those
  results vanished from every manifest the extractor produced. That filter also meant
  the checker's own guard against unjoinable results never saw one. Now each junit case
  is matched to the node id `--collect-only` reported: collected ids are run forwards
  through pytest's own junit naming, never reverse-parsed. A junit case matching no
  collected test, or two collected tests junit cannot tell apart, stops extraction. The
  filter now drops only results for tests left out of `tests[]` because their scene
  could not be determined. Anything else reaches `parse_manifest`, which refuses it
  loudly. Also fixed while there: `_load_marked_tests` found a test's function by
  scanning top-level classes for its name. So a nested-class test was omitted despite
  naming its scene, and two classes sharing a method name both read the first one's
  docstring. It now follows the node id's own `Class::Nested::test` path. BUG-A01 (the
  report claiming `pass` over outcomes it never judged) is **not** addressed here and
  still needs a ruling. This fix removes its known cause, not the reporting hole.

---

## [Unreleased — bug-hunt remediation: the 2026-07-21 sweep] — 2026-07-22

Fixes for the findings in `docs/plans/bug-hunt-remediation-2026-07-21.md`. Every fix
landed behind a test that failed first, for the diagnosed mechanism.

### Removed
- **The hosted MCP transport, and the Supabase API-key backend with it** (BUG-18).
  `tools/auth.py`, `_ApiKeyMiddleware`, `tests/test_auth.py`, `Dockerfile`, `fly.toml`
  and `docs/reference/supabase-schema.md` are deleted; the `[mcp]` extra drops `httpx`
  and `uvicorn`. `nsm-mcp` serves stdio and exits 2 on any other transport.

  The branch read `if stdio: … elif SUPABASE_URL: add auth … else: bind anyway`, so a
  deployment that lost one environment variable bound publicly with **no authentication
  middleware at all** — over a tool surface that includes `rename_node`, which writes to
  disk. Auth as a side effect of an unrelated variable is not a default. Supabase is not
  the auth backend for this product, so the code that assumed one is gone rather than
  dormant: a disabled auth path is one environment variable away from being trusted
  again, which is how this happened. The self-model already described the shipped
  position — `object.nsm-validator`: "There is no hosted service, no API key, and no
  universe content transmitted anywhere."

  Phase 4 is shelved in ROADMAP.md, not deferred. Reviving it starts from an auth
  decision, not from this code.

### Changed
- **Schema v1.19** — `eval_result.outcome_detail[].result` gains `unknown`, and
  `pass_rate` is defined over the outcomes a layer actually judged. Documentation of
  what the writer records; no field added or removed, and no existing node changes.
- **Continuity report version 1.1** — adds `outcome_results` (scene → outcome ID →
  `pass|fail|skip|unknown`). Additive; every 1.0 field is still there.

### Added
- **BR-G21 — a scoping request the engine cannot honour is refused** (BUG-22).
  **Behaviour change:** `--perspective X` against a universe that does not declare
  `scoped_overlay: true` now exits 1 instead of validating the whole universe. The check
  was `if perspective and scoped_overlay:` with no else, so the flag was accepted,
  acknowledged with a stderr warning easy to miss in CI, and dropped — and the JSON
  result carried no record that the requested scoping had not happened, so a machine
  consumer could not tell a scoped run from an unscoped one. Both halves are closed
  because they serve different callers: the CLI exits 1 naming the universe and the
  missing declaration, and `validate_universe()` records `perspective_applied` in its
  result (`true`/`false` when a perspective was requested, absent when none was) for an
  embedder that never sees a CLI.
- **BR-G20 — a gate that cannot read its own inputs fails closed** (BUG-21).
  **Behaviour change:** `check_coverage` returned `passed=True` over a catalogue that
  parsed to zero rules, under the comment *"Don't block if catalog unreadable"*. So
  emptying `docs/BUSINESS-RULES.md`, corrupting it, or changing the table format enough
  that the row regex stopped matching disarmed the one gate guaranteeing every enforced
  rule has a covering fixture — and `validate.py --test` printed that warning among ~110
  lines of fixture output and exited 0. The two absences are told apart the way BR-G15
  already tells them apart for a fixture's universe path: the catalogue **file absent**
  is the installed-engine case and is skipped by the caller; **present and yielding zero
  rules** beside a live fixture corpus is damage. This is BR-G16 one layer out — that
  rule says a registry the engine validates *against* must not silently read empty; this
  one says a gate's own input must not either.
- **BR-G19 — a run that validated nothing is not a pass** (BUG-04, BUG-23). **Behaviour change:
  a run that was green over zero universes now exits 2.** BR-G12 closed this for a
  *declared* root; the default root had the same hole one layer in. `UNIVERSES_DIR
  .exists()` is true of an empty `universes/`, so the all-universes loop ran zero times,
  `overall_exit` stayed 0, and `nsm-validate` printed **nothing at all** and exited 0 —
  and `action.yml` issues exactly that command when no universe is named, so a spec repo
  could carry a required status check that was green over no nodes. In `--format json`
  it was worse: `{"universes": [], "summary": {"total": 0, "fail": 0}}` parses cleanly
  and reads as a pass to anything counting failures.

  Two states, told apart. **No universe yielded a node** exits 2 naming the root that
  was searched — the same code as an unresolvable root, because it is the same question
  unanswered. **A directory under the root that yielded no nodes** is named on stderr
  beside the universes that did validate: a half-empty root is a repository problem and
  a wholly empty one is a configuration problem, and they need different fixes.

  The self-model already claimed this behaviour — `object.nsm-validator`: "never reports
  success on a run that found no universes." The code had drifted from its own spec.

### Fixed
- **BUG-14 · adding a final newline invalidated every ratification signature.**
  `re.sub(r"\n+$", "\n", body)` collapses *one-or-more* trailing newlines to one, and a
  body with **none** has nothing to match, so it stayed unterminated:
  `hash(body) != hash(body + "\n")` while `hash(body + "\n") == hash(body + "\n\n")`. A
  node signed without a final newline reported BR-S19 stale the moment any
  end-of-file-fixer hook, editor-on-save or `git` normalisation added one — a signature
  invalidated by a change that alters no content, which is the one distinction the
  mechanism exists to make.

  **The stated canonical form did not change; the implementation now matches it.** ADR
  0006 fixes the form permanently, so this was verified before it was argued: 952
  hashable nodes in this repo, and every `.md` in Chronium, canonicalized both ways —
  **zero hash changes, zero signatures affected.** Recorded in ADR 0006 § One
  correction rather than applied quietly, because "fixed permanently" is worth nothing
  if corrections happen off the record. Chronium's `tools/lib/node-hash.mjs:53` carries
  the identical substitution and needs the same one-line change to stay byte-compatible.
- **BUG-05 · `eval_result` recorded per-outcome failures no layer observed.** Every
  outcome's result came from one scene-level boolean — `threshold_missed`, true when any
  BR-CT8 finding existed for the scene. BR-CT8 is computed from the pass rate over
  covering **tests** and carries no `outcome_id`, so the writer fanned it across every
  traceable outcome. A scene with 2 outcomes and 3 covering tests, 1 passing, threshold
  0.5 recorded `o1: fail, o2: fail, pass_rate: 0.0` although no layer observed either
  outcome failing. The inverse was worse: when the threshold was met, every outcome
  recorded `pass` with `pass_rate: 1.0` even though covering tests had failed. `pass_rate`
  was therefore always exactly 0.0 or 1.0 and never the observed rate — fabricated
  evidence in a node the architecture calls proof.

  Judged where the evidence is. `continuity_check._layer_3` now emits `outcome_results`
  (report version 1.1), joining each outcome through the tests that assert it to
  `results[test_id]`; the writer records them and refuses a report that carries none,
  because the only way to fill that gap is the inference being removed. Three ways an
  outcome goes unjudged are three recorded facts: `skip` (no test asserts it — BR-CT3
  blocks), `unknown` (asserted, but the suite reported no outcome), and neither counts
  toward `pass_rate`. A scene where nothing was judged is `inconclusive`, not a pass at
  0/0. Schema v1.19 documents it; the corpus holds no `eval_result`, so this was the
  last version at which the record's semantics could be corrected.
- **BUG-20 · the eval-writer silently dropped evidence for scenes it could not find.**
  `_scene_path` reconstructed `universe_dir/scenes/{scene_id}.md` while `load_nodes`
  rglobs, so a scene in a nested directory — or one whose filename differs from its
  declared `id` — was not found and the caller did a bare `continue`. A scene that *was*
  evaluated got no `eval_result` and no warning. Paths now come from the loaded graph,
  and a judged scene that still cannot be located raises: a missing input is not a
  reason to drop evidence quietly.
- **BUG-17 · the outcome-ID backfill refused the entries it exists to stamp.** The
  search needle was built from the entry's **existing** id, so an entry with none gave
  the needle `"id": null`, which is not in the file, and the count check failed the
  whole scene with "could not restamp existing outcome ids unambiguously". A scene
  declaring `expected_outcomes: [{"outcome": "..."}]` — the single input most in need of
  stamping — was refused, and the create path was unreachable for it because that path
  only runs when `expected_outcomes` is absent or empty. Where every entry has an id the
  rewrite stays surgical (no header reformatting churn); where one is missing there is
  nothing to substitute, so the `expected_outcomes` array alone is re-rendered, id
  first, every other key preserved in order.
- **BUG-02 · the radial view sorted stories alphabetically while claiming topological
  order.** `_topo_sort(story_ids, edges, "follows_from")` — but `build_edges` normalises
  `follows_from` to its inverse `leads_to`, so no edge of that type exists in any
  serialize payload. The sort saw zero edges, treated every story as a root, and
  returned `sorted(story_ids)`; the outer `sorted()` was then the only ordering that
  applied. `story.alpha` declaring `follows_from: [story.zulu]` was placed at 12 o'clock
  with `story.zulu` opposite it — the reverse of causal order. Dependency order now
  dominates, with earliest-contained-scene as the tie-break *within* it (ruled
  2026-07-22), which is what the comment always claimed. `visualize.py` and
  `mermaid_graph.py` were checked for the same assumption: neither has it —
  `mermaid_graph` reads connections off node headers and handles the inversion
  explicitly.
- **BUG-26 · `reachable_from` documented BFS and implemented DFS.** `queue.pop()` takes
  from the end. No current caller is affected — the return value is a set — which is
  precisely the problem: it is a correctness trap for the next distance- or
  path-sensitive traversal, written against a docstring that was wrong. Now a real BFS,
  and the order is observable through `walk_from()` so the claim is testable rather
  than asserted.
- **BUG-27 · `find_cycle` recursed per node.** Fine at this corpus's scale; a consuming
  repo with a `follows_from` chain past ~1000 hops got `RecursionError` out of the
  validator instead of a finding — a crash where the answer was "no cycle". Now an
  explicit stack, verified against a chain twice the recursion limit.
- **BUG-12 · `_find_project_root` never walked up; it returned the cwd.** The loop
  computed `parent = current.parent` and never assigned it back, so it tested the same
  directory ten times and fell through to `Path.cwd()`. `python
  nsm/check_rule_coverage.py` therefore found the catalogue only when the caller
  happened to be standing in the repo root and printed "catalog not found" from
  anywhere else. Masked in CI and in `validate.py --test`, which both pass the path
  explicitly. Verified fixed by running it from `nsm/`.
- **BUG-13 · a fixture could escape the `business_rule` gate entirely.** A fixture with
  no `business_rule` key fell into a regex fallback; if the file mentioned any BR ID
  *anywhere* — a comment, a `reason:` string — the fallback ran, found no line starting
  with `business_rule:`, and added the fixture to **neither** `coverage` **nor**
  `missing`. Only a fixture mentioning no BR ID at all was ever reported. `missing` is
  now the default outcome: every fixture lands in one bucket or the other, and there is
  no third branch.
- **BUG-23 · `--test` reported "All fixtures passed" when fixtures were skipped.** Skips
  were excluded from the denominator and the final line printed unconditionally
  whenever `failed == 0`, so a run where every golden fixture skipped printed
  `94/94 … All fixtures passed` and exited 0 — against CLAUDE.md's "all fixtures must
  pass". Latent in this repo (BR-G15 makes the skip path hard to reach) but it is the
  reporting layer of BUG-04's class. Extracted to `_fixture_summary()` so the wording
  is testable without arranging a corpus that skips.
- **BUG-06 · `nsm-ratify` rewrote the whole file to LF.** `rewrite_header` returned
  LF-normalised text and `_ratify` wrote it with `newline="\n"`, so signing a
  CRLF-authored node rewrote every line of it, body included — a one-line approval fact
  producing a whole-file diff on Windows or in any repo without `core.autocrlf`
  normalisation. This is verbatim the defect BR-W3 removed from `_rename.py`, whose
  comment names both directions of it; the fix landed on the rename path and not on its
  siblings. The newline-preserving `read_node`/`write_node` pair now lives in
  `_node_write.py` beside the rewriter that needs it, and `rewrite_header` restores
  whatever endings it was given. `_canonical.canonicalize` keeps its own CRLF→LF
  normalisation — that one is correct and load-bearing, because a content hash must be
  indifferent to line endings; only the *write* path had to stop translating.
- **BUG-10 · `nsm-context` tracebacked on the exact error it defers to prevent.**
  `UNIVERSES_ERROR` was assigned at import and **never read**, so `main()` did
  `UNIVERSES / args.universe` on `None` and raised `TypeError: unsupported operand
  type(s) for /` — the import-time traceback the deferral's own comment says it exists
  to replace — and exited 1 where BR-G12 reserves 2 for "the engine is misconfigured".
  A deferral nothing reports is worse than no deferral.
- **BUG-11 · three entry points could not run at all in a repo with a broken root.**
  `serialize.py` resolved the root at module scope with no guard, so `--help`
  tracebacked before argparse ran and `--path` — documented to override universe lookup
  entirely — could not be reached. `continuity_plan.main()` and `eval_writer.main()`
  called the resolver bare. Four CLIs handled this correctly by hand-copied
  try/except; three did not.
- **BUG-31 · `python nsm/_rename.py` failed at its first relative import** (found by the
  entry-point ratchet). Every other module with a `main()` carries the runpy re-entry
  shim; `_rename.py` did not, so it was the one entry point that could only be reached
  through its console script.
- **BUG-07 / BUG-08 · the serializer reported preconditions unresolved that the
  validator accepts.** `_pass3_graph` normalises hyphens on **both sides** of an outcome
  comparison; `serialize._resolve_preconditions` normalised only the key it looked up
  and then indexed a dict whose keys were raw (BUG-07), and the scene branch beside it
  normalised neither side (BUG-08). So `scene.authoring-context-exported` →
  `object.nsm-validator / validation-passed` validated clean and serialized
  `resolved: null` — all 17 of that object's outcome keys are kebab-case.
  `career-compass` escaped it only because `object.onboarding` happens to use
  snake_case. The description is what the Continuity setup chain reads, so the step
  silently lost its content. Across the corpus this moves 101 typed preconditions from
  94 resolved to 94 + the previously-broken set; the 7 that remain null are
  `condition.`-sourced, which the serializer has no branch for at all (reported
  separately).
- **BUG-30 · `universe` was joined onto the root unconfined** (found by the new
  confinement ratchet, not by the sweep). `UNIVERSES_DIR / universe` in `_universe_dir`
  and `root / universe` in `rename_node` are the same non-join as BUG-03: an absolute
  or traversing name resolved to any directory on disk, whose contents
  `serialize_universe` and `export_context` then returned — and which `rename_node`
  would have written to. Both now go through `confine`.
- **BUG-01 · the authoring export offered world state the validator rejects.**
  `_world_state_map`, `_character_state_map` and `_graph_gaps` all filtered on
  `status == "stub"`, while `nsm/_participation.participates` excludes `stub`, `draft`
  **and** `deprecated` and `_pass3_graph` refuses a non-participating precondition
  source. Verified against `universes/story-complete`: 7 pairs from
  `object.obsidian-plugin` and `scene.spec-validated-in-obsidian`, all `deprecated`,
  were offered to an authoring agent as satisfiable — and Pass 3 would then block a
  precondition sourced from any of them. The export and the validator now answer *what
  exists* with the same predicate. `_participation.py` exists because this rule had been
  hand-transcribed into 28 places; `nsm_context.py` was the 29th, which the BR-DP1 fix
  never reached.
- **BUG-24 · stub and retired scenes were reported as orphans.** Every other list in
  `_graph_gaps` is built from the participating subset; `scenes_not_in_any_story`
  iterated the raw dict, so a stub not yet placed in a story was reported as a gap —
  which is the normal state of a stub. False items on the list the agent is told to act
  on.
- **BUG-25 · `_graph_gaps` crashed on a non-string `preconditions[].source`.** Guarded
  by `isinstance(p, dict)` but not by the type of the value, so `{"source": null}` or
  `{"source": ["scene.a"]}` raised `AttributeError`. This tool is what an author reaches
  for *before* the universe validates, so it cannot assume Pass 1 has run.
- **BUG-15 · a `|` or a newline in a description corrupted the world-state table.**
  Descriptions were interpolated straight into a markdown row. `_oneline()` already
  escaped pipes and collapsed newlines, and was used only by the authoring guide; every
  interpolated cell in the export now goes through it. The export is a system-prompt
  injection artifact, so the ragged row was what the authoring agent read as its map of
  satisfiable world state.
- **BUG-28 · the export wrote into the directory the loader scans.** The default
  destination was `universe_dir / "{name}.context.md"`, and `load_nodes` rglobs that
  directory. Harmless for every current universe name — but a universe directory named
  `scene`, `story`, `character`, `object`, `location`, `rule`, `arc`, `condition` or
  `universe` produced e.g. `scene.context.md`, which the parser claims as a node, finds
  no header in, and blocks Pass 1 on permanently (BR-S18). Reachable through `--path`
  against a consuming repo's layout. The default is now *beside* the universe directory.
- **BUG-29 · `test_export_is_deterministic` passed by luck** (found while verifying the
  fixes above, not part of the original sweep). The export took two `datetime.now()`
  readings at second resolution, so the test failed whenever the two exports straddled a
  second boundary and passed the rest of the time. `export_context` now takes an optional
  `generated_at` that pins the one clock reading; a second test asserts the clock reaches
  exactly one line of the output and nothing else. A test that is right most of the time
  is not evidence of a property.
- **BUG-09 · a duplicate `results[]` entry turned a failed suite into a passing one.**
  `_check_tests` rejects a duplicate `test_id` with an explicit comment — *"the join
  silently produces the wrong answer rather than failing"* — and `_check_results` applied
  no such guard. `continuity_check` builds `{r["test_id"]: r["outcome"]}`, where the
  **last** entry wins, so a manifest reporting `t1: fail` then `t1: pass` — exactly what a
  retry-on-failure harness emits — recorded a pass and BR-CT8 never fired. Same guard,
  same wording, so the two failures read as one rule.
- **BUG-16 · an empty `results[]` claimed the suite answered pass/fail.**
  `collection_only` was `"results" not in manifest` — a key-presence test. A manifest
  carrying `"results": []` reported `answered: ["coverage", "pass/fail"]` while
  `_layer_3` found nothing to judge, so BR-CT8 could not fire for any scene and the run
  presented as clean. Now a content test. BR-CT8's catalogue row said "fires only when
  the manifest carries `results[]`"; it now says *non-empty*, which is what it always
  meant.
- **BUG-03 · `universe_content` could write anywhere on the filesystem.** Keys are
  client-supplied and were joined with `tmp_path / rel_path`; pathlib discards the left
  operand when the right is absolute, so `{"C:/Windows/Temp/x.md": …}` wrote to
  `C:/Windows/Temp/x.md` and `../../x.md` escaped by traversal. Reachable from
  `validate_universe`, `serialize_universe` and `export_context`.
- **BUG-19 · `get_schema` read any file on disk named `meta.*`.** The allowlist tested
  `path.name.startswith("meta.")` — the basename only — so a traversal or an absolute
  path pointed anywhere. It now matches against the `meta.*.yaml` files present in
  `nsm/`: membership in a known set, which has nothing left to bypass.

### Added
- **`nsm/_root.confine(base, rel)`** — one path-confinement helper for every filesystem
  access built from caller-supplied input, raising `PathEscapeError` on an absolute
  path, a traversal, or a target that is the base directory itself. Lifted from
  `_root_from_config`, which had the only correct containment check in the repo;
  both now share `_is_within`. Two implementations of a containment check is one
  implementation and one hole.
- **`tests/test_mcp_server.py`** — the MCP surface had no test module.
- **`nsm/_root.resolve_root_or_exit` / `try_resolve_root` / `report_root_error`** — one
  answer to a broken universe root for all seven CLIs, in the two shapes the entry
  points actually have: resolve-now (report and exit 2) and resolve-at-import (hold the
  error, and *report it*, which is the half BUG-10 dropped). The ratchet enumerates
  every root-resolving entry point and asserts each gives one line and exit 2, so an
  eighth CLI has to join the list rather than quietly inventing an eighth answer.
- **`nsm/_header.normalize_outcome_id`** — the single outcome-ID comparison form,
  replacing three identical `_norm = lambda` definitions in `serialize.py`,
  `_pass3_graph.py` and `_pass3_narrative.py`. A rule that must hold on *both sides* of
  a comparison is exactly the rule that must not be copied.
- **`tests/test_ratchets.py`** — the class-level guards. Five of the seventeen verified
  bugs were a correct fix that landed on one branch and not its sibling, so each ratchet
  makes the second copy fail the build: no local outcome normaliser; no module reading a
  node's `status` field to invent its own liveness predicate; no caller-supplied name
  joined onto a base path without `confine`. Every failure message names the BUG id, so
  the next hunt inherits the analysis rather than re-deriving it. The confinement ratchet
  found BUG-30 on its first run.

---

## [Unreleased — nsm-rename: the first graph-mediated write] — 2026-07-21

Renaming a node meant hand-editing every file that referenced it, with no help finding
them and a Pass 2 failure waiting for the one you missed. `nsm-rename` does it as one
operation.

This is the first engine write that changes the graph's **shape** — `nsm-ratify` and the
eval-writer record facts about a node. It is a *preferred* path, not an exclusive one: a
hand edit, a find-and-replace, and above all a merge resolution all reach the repository
without passing any API, which is why the validator remains the gate. What it buys is that
the edits it performs are complete, so a class of error stops being introduced rather than
merely caught.

### Added
- **`nsm/_rename.py`** and the `nsm-rename` console script. `--dry-run` prints the plan.
- **`rename_node` MCP tool** — the first tool on that server that writes. Defaults to
  `dry_run=True`: a write tool whose default is to write is one accidental call away from
  a change nobody asked for.
- **BR-W1..W4** (new BUSINESS-RULES Category 9b), `object.graph-writer` and
  `scene.node-renamed` in the self-model, `tests/test_rename.py` (25).

### Three implementations, two rejected — each for a reason worth keeping
**Edge-driven (rejected).** Asking the graph who points at the node misses every reference
the edge model does not carry: `applies_to` on a rule, `assertions[].subject` /
`subjects[]` / `target` on a universe, and header-level `depends_on`. Twenty-five such
references in the self-model alone. That rename leaves dangling references — the failure it
exists to prevent, reintroduced by the automation and now carrying the author's confidence.
The rewrite is a **structural walk of the header** instead: exhaustive by construction, and
still correct when a future schema adds an ID-bearing field the graph does not model.

**Re-serializing the header (rejected).** `json.dumps(indent=2)` produces correct content
and expands every compact inline array. One rename in career-compass reformatted **15
headers**, turning a 30-line diff into a few hundred lines of churn. A spec change being a
reviewable diff is why the files are the durable form at all. The write is textual and
surgical instead — byte-for-byte outside the changed references, line endings included, and
a rename followed by a rename back is byte-identical.

**What shipped** runs both: the structural walk decides what the header must become, the
textual edit performs it, and a disagreement refuses the rename rather than guessing.

### Found by testing on a real universe, not a fixture
Outcome ids are `{scene-id}/o{n}` (BR-S20) — **derived** from the node id rather than
references to it. Whole-string replacement left every outcome id on a renamed scene
carrying the old prefix, and Pass 1 blocked on it. The synthetic fixture had no
`expected_outcomes` and passed; renaming a real three-pigs scene failed immediately. A
derived identifier looks like ordinary data until the rule that derives it fires. BR-W4
covers it, and two universes are now renamed end-to-end in the test suite.

### Fixed — line endings were being translated in both directions
Caught by CI on Linux, where `test_crlf_line_endings_survive` failed. The diagnosis that
`write_text()` was to blame was half the story: **`read_text()` opens in universal-newline
mode**, so CRLF became LF *in memory* before any write was reached, and `write_text()` then
translated LF to `os.linesep`. On Windows the two cancelled and the test passed; on Linux
only the first happened and CRLF files were flattened. A write-side-only fix would have
produced LF on both platforms and failed everywhere.

The same pair had a second, unreported effect: on Windows a rename **rewrote LF files as
CRLF** — line endings changed that nobody asked to change (BR-W3), with no test watching
that direction. Both reads and writes now open with `newline=""`, so bytes in are bytes out.

The test is parametrised over both endings, which is what makes the platform accident
visible: the `lf` case fails against the old implementation even on Windows.

### What it deliberately will not do
- **Re-sign.** A rename invalidates any `ratified` signature on the node and on every node
  referencing it (BR-S19). Those are reported by name and left broken; renewing on the
  author's behalf would record an approval nobody gave.
- **Rewrite prose.** A node id in prose is documentation; blind replacement through free
  text corrupts sentences. Occurrences are counted and reported.
- **Merge nodes, or change a node's type.** Both are modelling decisions, not edits.

---

## [Unreleased — the graph layer: markdown becomes the serialized form] — 2026-07-21

Implements [the spec](plans/graph-layer-spec.md), all four slices. A universe is now
loaded into a typed node graph and validated from there; markdown files are the source of
truth and the serialized form, and the graph is what they deserialize into — rebuilt every
run, never persisted, and if the two disagree the files win.

Not a new architecture. `tools/serialize.py` already produced a typed edge list, and
Continuity's generation mode already read it *never raw markdown*; Passes 1–4 had simply
never followed. This closes that split.

**No finding changed.** Full validator output across all eight universes is byte-identical
to the pre-refactor baseline, verified after every slice. That is the whole contract of
this work: it makes the next ten checks cheap and mutually consistent, and produces nothing
the validator did not produce yesterday.

### Added
- **`nsm/_participation.py`** — one answer to *does this node participate in semantic
  checking?*, derived from the schema's own `stub_semantics` and `deprecated_semantics`
  blocks rather than restated. Replaces predicates that had **five disagreeing shapes**.
- **`nsm/_graph.py`** — `UniverseGraph`: nodes, typed adjacency, and traversal generic over
  edge type (`reachable_from`, `ancestors`, `find_cycle`, `index_by_target`). Implements
  the read-only mapping protocol, so a check resolving a reference just gets its lookup.
  No `__setitem__` — nothing may mutate the model mid-pass.
- **`tests/test_graph.py`** (28) — the equivalence that matters: the graph's edge set is
  exactly what `serialize.py` emits, for every universe. If those diverged, the serialized
  universe Continuity reads and the graph the validator checks would describe different
  worlds.

### Fixed — BR-DP1 was incomplete, and the fix is now structural
A `deprecated` scene in an active story's `scenes[]` was still blocked for an orphaned
precondition — the morning after BR-DP1 shipped. The rule had been applied to the Pass 3
partition, which governed **15 of 40** checks; the other 25 were handed the unpartitioned
node dict and re-filtered on `== "stub"` alone.

`c.nodes` no longer exists. Every check receives the graph, so a check **cannot** operate on
a partition it did not ask for. Two tests fail if a raw dict returns.

`test.deprecated-scene-in-active-story` covers the shape no universe contains — the reason
the byte-identical corpus diff that verified the original PR could not catch this. Recorded
in the spec as the standing caveat: byte-identical output is necessary, not sufficient.

### Removed
- `_upstream_story_closure` and `_get_story_predecessors` — the hand-rolled BFS written for
  the cross-story change is `graph.ancestors`
- the second copy of `dependency_objects`, the per-check `scene_homes` index, and the
  inline `all_active_scenes` rebuild
- edge construction from `tools/serialize.py`, which now imports it from `nsm/_graph.py`.
  One edge builder, and the dependency runs `tools → nsm`, never the reverse

### Changed
- **`object.nsm-validator`** (self-model) — records that the graph is what checks read, and
  why that makes lifecycle suppression structural rather than advisory.
- **`docs/plans/graph-layer-spec.md`** — closed out with a § 10 recording three departures
  from the plan, and one inline correction: the spec claimed `predecessors` was built twice.
  It was not. `_pass3_graph.py:399` is a scene-level ancestor walk, a different computation
  from the story-predecessor map — a third traversal rather than a duplicate of the second.
  Same argument, but not the same claim, and it should not have been overstated.

### Not done, deliberately
`_p3_check_circular_follows_from` was **not** ported to `find_cycle`. Its output is a cycle
*path* — order- and direction-sensitive, fixture-locked to an exact string — and `find_cycle`
walks the normalised edge direction, the reverse of the walk that produced it. Rewriting a
working check to re-emit identical text is churn with real regression risk and no
behavioural gain. The generic traversal exists and is tested; its payoff is the story-cycle
check that has yet to be written, which is the actual gap.

---

## [Unreleased — schema v1.18: a capability can be retired] — 2026-07-21

`status: deprecated` was unusable. Root cause was one line: Pass 3 partitioned on
`status not in ("stub", "draft")`, so retired nodes were treated as fully live.

### Fixed — BR-DP1, and it was two bugs, not one
Adding `deprecated` to that partition fixes both directions at once.

**The reported half:** a deprecated object still demanded a scene
(`every_object_has_scene` blocks), so a capability could not be marked retired unless a
scene was kept alive to exercise it — the graph had to keep asserting behaviour the
product no longer had. That is why `scene.spec-validated-in-obsidian` existed.

**The half nobody reported**, found by probe while fixing the first and the worse of the
two: a **deprecated scene still satisfied coverage for an active object**. A live
capability whose only test had been retired read as fully covered, silently. A check that
goes quiet exactly when coverage disappears is worse than one that never ran, because it
is trusted.

The precedent was already in the codebase — `tools/continuity_check.py` and
`tools/continuity_plan.py` both carry `_UNTESTABLE_STATUSES = frozenset({"stub",
"deprecated"})`, on the reasoning that a stub declares intent and a retired node declares
history, and neither declares behaviour. Pass 3 had not caught up.

### Added — BR-DP2, the half that keeps the exclusion honest
An `active` node holding a structural reference to a `deprecated` node now warns
(scene → object/location/character, story → `scenes[]`, object → `depends_on`,
condition → `satisfied_by`).

Without it, BR-DP1 would be a new silent hole: excluding retired nodes from Pass 3
silences every check that would have noticed something still pointing at them, so marking
a node retired would quietly retire the findings about everything depending on it. The
rule is **retirement is not complete until nothing references it**, and the warnings are
the burn-down list.

Warn, never block. Blocking would require every reference to be removed *before* the node
could be marked retired — and that window is precisely when the node's status is lying
about what the product still does. A deprecated node referencing another deprecated node
is consistent retirement and stays silent.

### Effect on the corpus
Two changes, both correct:
- the BR-I6 adversarial-coverage warning against `object.obsidian-plugin` is gone — asking
  a retired capability for a test is asking for a test of behaviour that no longer exists
- **telemetry coverage denominator fell from 104 to 100 outcomes.** The four outcomes of
  the deprecated `scene.spec-validated-in-obsidian` no longer count. Retirement had been
  inflating the denominator, making the live product's instrumentation coverage look worse
  than it is

No BR-DP2 warnings fired anywhere across the eight universes: the Obsidian retirement had
already deprecated both nodes together, which is what consistent retirement looks like.
The rule is a no-op today and will catch the next one.

`scene.spec-validated-in-obsidian` is no longer load-bearing. It may be deleted whenever
its history is no longer wanted — it is now consistent retirement rather than a workaround.

### Changed
- **`nsm/meta.schema.yaml` v1.17 → v1.18** — new `deprecated_semantics` block, written in
  the same shape as `stub_semantics` because it is the same property at the other end of
  the lifecycle. No node type changed and no field was added or removed.
- **BUSINESS-RULES Category 9** renamed *Stub Lifecycle* → *Node Lifecycle*; it now covers
  both ends.
- **`object.nsm-validator`** (self-model) — records the two-directional exclusion, the
  Pass 2 companion, and the coverage-denominator consequence.
- **`test.golden-story-complete`** — one expected warning removed, with a comment saying
  why its absence is the rule being demonstrated rather than a finding going missing.

### Added — fixtures
- `test.deprecated-object-no-scene` — the reported half; blocked before this change
- `test.deprecated-scene-not-coverage` — the silent half; **passed** before this change,
  which is the point
- `test.active-references-deprecated` — BR-DP2

---

## [Unreleased — typed preconditions reach across a story boundary] — 2026-07-21

Implements [the spec](plans/cross-story-preconditions-spec.md). BR-I1 always described
this rule; check 3.4 implemented a narrower one.

### Changed — BR-I1 now resolves against the story graph
`_p3_check_orphaned_preconditions` resolved a typed precondition only against
`story_scene_ids[:i]` — scenes earlier in the *same* story. It now also accepts any scene
of a story transitively upstream via `follows_from` / `leads_to`.

Position stays checked only *within* the consuming story. Across a boundary the upstream
story is treated as wholly executed, because the graph carries no global scene ordering
and inventing one would assert a sequence no author declared.

**Why it mattered:** the fallback was a prose precondition, and a prose precondition is not
a weaker typed one — it is outside the graph entirely, resolved by nothing and checked by
nothing. **85 of 190 preconditions in the corpus (45%) are prose.** The narrower rule was
pushing exactly the dependencies that most needed checking into the one form nothing checks.

**Episodic universes keep the old behaviour**, gated on the existing `coherence_model`
rather than a new flag: where stories are self-contained by design, reaching into another
story's outcome is the defect the check exists for. The two mechanisms are orthogonal and
the fixture asserts both — `coherence_model` decides whether the cross-story clause applies,
the genre's `check_overrides` decides how loudly the result is reported. In
`episodic-comedy` that is `precondition_satisfiability: warning`, so the finding lands as a
warning; the carve-out still fires.

**The failure message now names the fix.** When the source scene exists in a story that is
simply not declared upstream, the finding says so and names the edge to add. A bare
"unreachable" with no remedy is what teaches authors to reach for prose.

**No schema change** — the widened check reads edges that already existed. 34 of 45 stories
already declare `follows_from`, and `_get_story_predecessors()` was already there, built for
check 3.10 forty lines below.

**Verified as a pure capability addition:** full validator output across all eight universes
is byte-identical before and after. Findings can only disappear under a loosening, and none
did — authors had already worked around the limit in prose.

### Added
- `test.cross-story-precondition-resolvable` — the new capability; blocked before this change
- `test.cross-story-precondition-undeclared` — same shape without `follows_from`; **must
  still block**. Reachability comes from a declared edge, never from a scene merely existing
  somewhere in the universe
- `test.cross-story-precondition-episodic` — the carve-out's regression guard; without it the
  widening would silently apply to every genre
- `test.orphaned-precondition` passes **unchanged** — its scenes sit in one story with no
  story graph, so the widened rule must not rescue a real orphan

### Fixed
- **`rule.precondition-satisfiability`** (self-model) — its assertion described the narrow
  rule. Now states both resolution paths and the episodic exception.

### Found, not fixed — circular `follows_from` among stories is undetected
Check 3.1 reads scene edges only; a story cycle is legal today and nothing reports it. This
was assumed blocked while writing the traversal, which is why `_upstream_story_closure`
computes per-story BFS rather than a memoised DFS — on a cyclic graph a memoised walk
returns answers that depend on file iteration order, so two stories in one cycle would
disagree about what precedes them and a precondition would resolve or not by accident. The
traversal is correct under cycles regardless; the missing check is on ROADMAP.

---

## [Unreleased — schema v1.17: the prose skeleton loses what it was transcribing] — 2026-07-21

Step 1 of the decision recorded below: trim the required headings that duplicate header
fields, *then* warn on what survives. Warning first would have asked the corpus to answer
71 findings, some of them for headings this version deletes.

### Removed — seven required headings (schema v1.16 → v1.17)
`## Connections` from all six node types that declared it (character, location, object,
scene, story, condition), and `## World Change` from scene.

Both restate structured header data the validator already reads. `connections` is a typed,
validated edge block; `world_change` carries `{ id, description }` and is populated on
**148 of 148 scenes**. The prose settled it: of 328 `## Connections` sections in the
reference universes, the dominant body is variable injection reading the header back out —

```
- Follows from: {{connections.follows_from.0}}
- Leads to: {{connections.leads_to.0}}
```

which is not a second statement of the edge, it is a re-render of the first. The corpus had
already voted the same way: these were the two most-skipped sections (26 and 24 scenes) at a
time when nothing enforced any of them.

**A requirement was removed, not a section.** No node was edited, no backfill was needed, and
a node that keeps the heading stays valid — several carry a real gloss on an edge
("contrasts_with — same character, same location, different data submitted") and that is
still worth writing. It is simply no longer owed.

Drift against the declared skeleton fell from **71/354 nodes (20%) to 52/354 (15%)** with no
content written, and career-compass from 21 to 5. What is left is thin content rather than
bookkeeping: 44 of the 52 are in curse-of-strahd, mostly stories missing `## The Journey` and
scenes missing `## When It Goes Wrong`.

**Kept, having tested the same argument against each:** `## What It Depends On`,
`## How It Is Reached`, `## How It Is Broken` — `depends_on`, `satisfied_by` and
`violated_by` carry IDs only, so the prose carries the *why*. `## Expected Outcomes` —
`expected_outcomes` is complete and 93% migrated, but still optional with 11 prose-only
scenes, and Rule #2 makes this section the assertion list; revisit when the field becomes
required. All four `eval_result` sections — generated by `tools/eval_writer.py` and asserted
by `test_the_node_carries_the_required_narrative_sections`, so for that one node type the
skeleton is both live and machine-satisfied.

### Fixed
- **`scene.schema-consulted`** repeated the false claim that these headings gate Pass 1.
  Now describes what the field actually does, and names the one case that still bites
  regardless: for a scene the skeleton *is* the test (Rule #2), so skipping it ships a
  scene without one.
- **`nsm/test/CORPUS.yaml`** schema pin → 1.17.

---

## [Unreleased — the prose skeleton, and what documenting it turned up] — 2026-07-21

The generated authoring guide documented every header field and no prose section. An
author reading the field reference could not learn the `##` headings their node type is
supposed to carry — the guide is the file `docs/AUTHORING.md` and the spec-repo template
both point authors at, and neither of those names the headings either.

Writing it up established that the premise for the fix was wrong in the author's favour
and against the engine's. The roadmap recorded these sections as blocking at Pass 1. They
are not checked anywhere: `required_narrative_sections` appears in `meta.schema.yaml` and
in no line of validator code, and a character node carrying no prose at all validates
clean. So the guide documents them as unenforced, which is what they are.

### Added
- **Prose skeleton in the generated authoring guide** (`tools/nsm_context.py`,
  `render_guide`). Each node type's `required_narrative_sections` now renders beneath its
  required-field lines, plus a paragraph in *How to Read This* covering exact-match
  heading text and why a scene's skeleton is load-bearing even unenforced — `## Setup` is
  the fixture, `## Expected Outcomes` is the assertion list, `## When It Goes Wrong` is
  the adversarial case set (Rule #2). Seven node types gain a line; `arc`, `rule` and
  `universe` declare no sections and gain none. Regenerated under BR-G10.

### Changed
- **`object.authoring-context`** — the `authoring-guide-generated` outcome named fields,
  values, connections and taxonomy but not the prose skeleton the guide now emits. Records
  the unenforced status and why the guide states it rather than implying a check nobody
  wrote.
- **`docs/ROADMAP.md`** — the authoring-guide item is replaced by the enforcement gap it
  uncovered, carrying the measurement: 71 of 354 nodes (20%) are missing at least one
  declared section, all of it in career-compass (21/35) and curse-of-strahd (44/195), with
  the four newest universes at 100%. Recent authoring already follows the convention, so
  the backfill is bounded and the decision is which of three options to take — including
  the possibility that the schema over-declares, since the two most-missed scene sections
  (`## World Change`, `## Connections`) restate header fields Pass 3 already reads.

---

## [Unreleased — the three untested tools get tests] — 2026-07-21

Closing the gap the previous entry found. Self-model coverage moves from **10/24 scenes
and 31/100 outcomes to 13/24 and 44/100**.

### Fixed — `serialize.py --format jsonl` never succeeded
The serializer reads its output back and parses it to prove it wrote something valid.
That check parsed the **whole file** as one JSON document — which JSONL is not. So every
correct JSONL export was reported as corrupt and exited `1`. The bytes on disk were fine
the whole time; the verdict was wrong.

Found by the first test ever written against the serializer, which is the argument for
writing tests against a tool rather than only through it.

### Added
- **`tests/test_serialize.py`** (10) — `scene.universe-serialized`. Runs against a real
  reference universe, not a synthetic one: the serializer's job is to reproduce a
  directory of node files faithfully, and a fixture built to be easy to serialize would
  prove nothing about that. Asserts node identity rather than node count, both edge
  directions, that `follows_from` inverts into `leads_to` so every edge points the way
  causality runs, and that a slice is always a subset and never an invention.
- **`tests/test_nsm_context.py`** (9) — `scene.authoring-context-exported`. Covers the
  three ways this export fails silently: a character omitted (the agent continues an arc
  blind), a world-state pair omitted (the scene it would have unlocked never gets
  authored), and a stub's `world_change` offered as satisfiable (preconditions that pass
  the export and fail Pass 3). Also holds the 8 KB budget, which is a design constraint
  rather than an observation — the output is injected into a system prompt.
- **`tests/test_pass4.py`** (7) — `scene.universe-fixture-passes`. Pass 4 was exercised
  only through the fixture corpus, which asserts the outcome of whole runs rather than
  the behaviour of the assertion evaluator. Every assertion type is now shown to have a
  reachable failure path, because an assertion that cannot fail is not one.

### Two corrections to the previous entry's analysis
Doing the work showed that two of the five "real gaps" were miscategorised — both are
cases where the scene describes something the product deliberately does not do:
- **`scene.gherkin-exported`** describes a *Gherkin connector* writing
  `gherkin/{universe}/scene.{name}.feature` files. No such connector exists; the
  `--slice gherkin` flag emits the JSON an AI harness would build them from. This is an
  unbuilt capability (Phase 6), not an untested one.
- **`scene.summary-extracted`** says in its own prose that "the extraction is manual in
  Phase 3". It is a human reading serialized JSON, which puts it with the other human
  scenes, not with the tools.

### No universe contains a stub node
Every reference universe has zero `status: stub` nodes, so the stub gap list could not be
tested against the corpus at all and its test is synthetic by necessity. Pass 3's
stub-skipping and stub-in-active-story handling are in the same position. Logged in
ROADMAP Repository Health, along with the removal of a stale item that asked for five
`curse-of-strahd` stubs to be promoted — two are already `active` and three no longer
exist.

---

## [Unreleased — Continuity slice 4: the engine's suite becomes a conformance claim] — 2026-07-21

Tests only — no engine change, no schema change. Coverage of the self-model moves from
**2/24 scenes and 5/100 outcomes to 10/24 and 31/100**.

### Changed
- Thirty-six tests across seven files now declare the scene they cover with
  `@pytest.mark.scene(...)`. Ten scenes are covered: the three validator passes, both
  ratification scenes, both Continuity scenes, telemetry, contradiction flagging, and
  generation.
- `test_valid_signature_is_silent_and_counted` split into two. It asserted two separable
  claims — that a valid signature produces no finding, and that coverage is reported as an
  inform — and one test cannot claim two outcomes, because the extractor takes one scene
  per test.

### Added — a test for an outcome nothing exercised
`scene.stale-signature-detected/o4` ("re-signing the edited node clears the block") was
declared in the spec and asserted nowhere. Found by tagging, which is the mechanism working:
the scene said the engine did something and no test agreed.

### The honest ceiling — 14 scenes remain uncovered, and most of them always will be
Tagged only what a test genuinely asserts. A tag claiming an outcome the test does not
exercise is manufactured coverage, which is the exact dishonesty this arm exists to prevent.
The remainder splits three ways:

| Why uncovered | Scenes |
|---|---|
| **Human outcome — no test suite can assert it** | `schema-consulted`, `narrative-reviewed`, `node-authored`, `contradiction-resolved`, `ai-context-injected` |
| **Capability retired or not built** | `architecture-brief-generated` (Goal #5, retired), `node-drafted-with-ai` (planned module) |
| **Needs a live Cowork session** | `spec-validated-in-cowork`, `cowork-validation-silently-skipped` |
| **A real gap in this repo's tests** | `universe-serialized`, `authoring-context-exported`, `gherkin-exported`, `summary-extracted`, `universe-fixture-passes` |

**That last row is the finding.** `tools/serialize.py`, `tools/nsm_context.py export`, and
Pass 4 have **no Python tests at all** — nothing in `tests/` so much as imports
`serialize_universe` or `run_pass4`. Three shipped capabilities, exercised only indirectly
through the fixture corpus. The checker found that by being pointed at its own repo, which
is the argument for pointing it at one.

### What this does not yet prove
Layer 3 still has not executed against the self-model. BR-CT2 blocks on any active scene
without a covering test, so the run short-circuits at Layer 2 while any of the fourteen
remain — and five of them can never be covered. **The self-model cannot be used to
demonstrate the matcher until a scene can declare itself outside the machine-checkable
set.** That decision is logged in ROADMAP Goal #9; this pass measured how large the floor
is, which was the number the retired mappability probe was meant to produce.

---

## [Unreleased — Cowork authoring surface, steps 4-6: the plugin] — 2026-07-21

**BR-G18 is new and ACTIVE.** The PM authoring surface stops being a document someone is
supposed to paste and becomes an artifact they install.

### Added
- **`plugin/`** — a marketplace-installable Claude plugin: the authoring skill
  (`skills/story-complete-authoring/SKILL.md`) and the MCP server (`.mcp.json` → `nsm-mcp`).
  Both components are confirmed to load in Cowork.
- **`tools/build_plugin.py`** — assembles the plugin from
  `templates/cowork-project-instructions.md` and the engine version. Deterministic by
  construction: no timestamp, no environment, no filesystem-dependent ordering, so
  regenerating unchanged sources is byte-identical. `--check` reports missing, stale and
  orphaned files and exits 1.
- **BR-G18 (governance, ACTIVE)** — the committed plugin must match its sources.
  `tests/test_plugin_build.py`, 11 assertions, including both failure paths: a drift check
  that cannot fail is not a check.
- **A `Plugin conformance` CI job** — the drift check, then `claude plugin validate`. Our
  own tests assert our expectations of the manifest; that command asserts Anthropic's, and
  only the second one protects the person installing it. The CLI is deliberately unpinned:
  a conformance check against someone else's schema exists to notice when that schema
  moves.

### There is deliberately no `hooks/` directory
A plugin can declare hooks, and a hook is the only thing that would make validation
something the model cannot skip. **Plugin-scope hooks are not fired in Cowork** — the
session spawns the CLI with `--setting-sources user`, which drops them during discovery,
silently and with no error logged.

A validation hook shipped here would appear to check every edit and check none, and nobody
would find out, because the failure mode of a silent hook is silence. That is the failure
BR-G12 names, arriving from outside the engine. So the plugin claims feedback and nothing
more, **the merge gate is what enforces**, and `test_no_hooks_are_shipped` fails if anyone
adds one — they have to delete that test first, which is the conversation that needs to
happen.

---

## [Unreleased — Cowork authoring surface, step 3: the self-model catches up] — 2026-07-21

Corpus only — no engine change, no schema change. Goal #17 step 3.

### Fixed — the self-model was declaring a capability the product had killed
`object.obsidian-plugin` was `status: active`, declaring four outcomes for a surface the
roadmap retired ("users have authoring tools; building another one is the wrong bet"). The
self-model had been asserting a live capability for weeks after the decision that ended it.

### Added
- **`object.cowork-authoring-surface`** — the role the Obsidian plugin was specced for
  (close the authoring-validation gap for someone who does not live in a terminal) is real
  and still wanted; only the vehicle changed. It inherits the two outcomes that survive that
  change and drops the two that were Obsidian-specific: `graph-rendered` (`visualize.py`
  covers it without an editor) and `ai-assist-invoked` (which belonged to
  `object.llm-authoring-layer` all along).
- **`scene.spec-validated-in-cowork`** — the happy path, replacing the Obsidian scene.
- **`scene.cowork-validation-silently-skipped`** — the adversarial counterpart, and the
  reason this is not just a rename. It models the surface producing *no* finding and the
  author reading that silence as approval. Its expected outcomes are the three commitments
  that follow: a validation that did not run is reported as not-run and never as clean; no
  component of the surface claims to enforce; the merge gate reaches what the surface
  missed. This encodes the central constraint of Goal #17 into the graph rather than leaving
  it in prose.

### Changed
- `story.plugin-assisted-authoring` rewritten around both scenes. It **stops emitting the
  INVEST T warning** — the story now has the adversarial scene the criterion was asking for,
  which is the gate working rather than the gate being appeased.

### Two things this exercise surfaced about the engine
- **A typed precondition cannot cross a story boundary.** Pointing the new scenes at
  `scene.node-authored` with `{source, outcome}` blocked: the source must be in the same
  story's `scenes[]`, and pulling it in cascades to *its* upstream, and so on. The existing
  design already answered this — the story declares `entry_conditions` and the scene uses a
  prose precondition — so both scenes follow the pattern the retired scene used. Worth
  recording that the prose form is load-bearing here, not laziness.
- **`status: deprecated` is unusable on an object.** Pass 3's `every_object_has_scene` is
  blocking and does not skip deprecated nodes (only `stub` is skipped), so a retired
  capability cannot be marked retired unless a scene is kept alive to exercise it.
  `scene.spec-validated-in-obsidian` is therefore kept, also deprecated. Needs a rule
  decision rather than a workaround; not fixed here.

---

## [Unreleased — Continuity Priority 7, slice 3 steps 7/10: the write-back] — 2026-07-18

The loop closes. **BR-CT6 promotes GAP → ACTIVE; BR-S21 is new.** Steps 7 and 10 land
together because step 10 enforces immutability of what step 7 writes — shipping the
writer first would put unpoliced records in the corpus.

### Added
- **Schema v1.16 — `eval_result.outcome_block_sha`, required.** The scene's outcome-block
  hash at run time, and the entire mechanism of BR-CT6. Required rather than optional
  because an eval_result without one records a conformance claim with **no way to tell
  whether it still describes the scene** — a claim that can never expire and therefore
  can never be trusted.
- **Schema v1.16 — `eval_result.sealed`, optional** — `{ on, sha }`, the node's own
  content hash at write time, enforcing BR-S21.
- **BR-CT6 (Pass 3, warn)** — a scene whose latest `eval_result` hash no longer matches
  its current outcome block is *conformance unknown*, never passing. **Warn, not block,
  and the distinction is the point**: a stale claim is not a false one. The spec moved and
  the evidence has not caught up, which is answered by re-running the suite rather than by
  correcting a defect. What must never happen is the scene reading as *passing* on
  evidence about a different version of it.
- **BR-S21 (Pass 1, block)** — an `eval_result` whose `sealed.sha` no longer matches its
  content was edited after it was written. Narrow in the same way BR-S19 is: an *unsealed*
  record is a fact, not a defect.
- **`tools/eval_writer.py`** — one immutable node per evaluated scene. Only scenes the run
  actually judged get a record: a run that never reached Layer 3, or a
  conformance-unknown scene, records nothing, because writing one would **manufacture
  evidence of a run that did not happen** — the self-report Layer 0 exists to refuse. An
  unasserted outcome is recorded `skip`, never `pass`. A second run on the same day writes
  `-002`, because overwriting is the one thing an immutable record must not do.

### Closed — a claim the self-model was making that nothing enforced
`object.test-continuity` and `scene.conformance-report-produced` both stated that an
`eval_result` is never edited after creation. Nothing checked it, which made it
documentation rather than a rule — exactly the drift the required sequence exists to
catch, found in the self-model rather than in code. BR-S21 closes it.

### The exclusion-list change, and why it is not the change ADR 0006 forbids
`sealed` joins `ratified` and `status` in the fields excluded from the content hash, for
precisely the reason `ratified` is excluded: **a hash cannot include itself.**

ADR 0006 fixes the canonicalization permanently because changing it breaks every
signature ever written. Adding an exclusion is not that change: the exclusion is a dict
filter, so a node that does not carry the key hashes **identically** before and after.
Two tests hold this down — one runs the real canonicalizer with the pre-v1.16 exclusion
list restored and requires the same digest, and one asserts no non-`eval_result` node in
the corpus declares the field. Verified before the change: none did.

### Backfill
`outcome_block_sha` is a new required field, so the two existing fixtures carrying
`eval_result` nodes were backfilled. `test.spec-root-cause-chain` gets its scene's **real**
hash, so it does not become accidentally stale. `test.broken-eval-result-ref` gets a
placeholder: its `scene_id` deliberately does not resolve, and BR-CT6 correctly stays
silent there rather than piling a staleness finding on top of the broken reference Pass 2
exists to report.

### Verified end to end
`continuity_plan.py` → `continuity_check.py` → `eval_writer.py` against `plausible`:
4/4 scenes, 17/17 outcomes, `result: pass`, and four immutable `eval_result` nodes that
themselves validate clean under the new required field.

---

## [Unreleased — Continuity Priority 7, slice 3 steps 5/6/8: the checker] — 2026-07-18

The enforcement core. **BR-CT2, BR-CT3, BR-CT4, BR-CT5 promote GAP → ACTIVE; BR-CT8 is
new.** Steps 5, 6 and 8 land together because a checker with no report format cannot emit
anything, and a report format with nothing to report cannot be tested.

### Added
- **`tools/continuity_check.py`** — plan in, manifest in, report out. Pure and
  deterministic: no filesystem, no clock, no network, no LLM, the same shape `build_plan`
  has and for the same reason. A conformance claim that cannot be reproduced is not
  evidence.
- **Layer 2 (BR-CT2, block)** — references resolve **in both directions**. Every active
  scene needs a covering test, *and* a manifest entry naming a scene the spec does not
  contain is a broken reference rather than extra credit: it usually means the harness
  invented a scene ID, and the tests hanging off it cover nothing the spec asked for.
- **Layer 3** — **BR-CT3** (block) every outcome ID appears in some `asserts[]`;
  **BR-CT4** (warn) a scene with When It Goes Wrong cases has a covering test of
  `kind: adversarial`; **BR-CT5** (warn) every `rules_in_effect` rule is checked by a
  covering test; **BR-CT8** (block) the declared `pass_threshold` is met.
- **The violation contract** — every finding is a machine-readable object with a fixed
  field order (`rule`, `layer`, `severity`, `scene`, `outcome_id`, `expected`, `actual`),
  so two runs producing the same findings serialize identically and a consuming diff does
  not churn. `--format json` emits the objects; `--format agent` renders each to its next
  instruction **by deterministic template**; `--format text` is the same report without
  the imperative, because a person reading their own repo already knows how to add a test.
  The instruction text is never LLM-generated — a test asserts the rendering is a pure
  function of the findings, which is what that promise has to mean mechanically.

### Added — BR-CT8, because the plan named a check no rule owned
The layer taxonomy has always said Layer 3 respects the scene's declared
`pass_threshold`, but the catalogue had no ID for it. The one Layer 3 check that answers
*"does the suite pass?"* rather than *"does it cover?"* would have been implemented
against no rule — the drift the required sequence exists to prevent. It fires **only when
the manifest carries `results[]`**: a collection-only manifest can answer coverage but not
pass/fail, and reporting an unrun suite as passing is BR-G12's failure through another
door. A skip is not a pass.

### Notes
- **Layers short-circuit.** A Layer 2 failure stops the run before Layer 3, mirroring "if
  Pass 2 fails, Pass 3 is skipped". Otherwise every outcome of an unresolvable scene
  reports unasserted, burying the single reference error that caused all of them.
- **Conformance unknown is a state, not a pass.** A scene with no stable outcome IDs
  cannot be Layer-3 checked; it is listed under `conformance_unknown` and the run does not
  report `pass`.
- **Layer 4 is stated as `not-run`, not omitted.** An absent semantic layer must not read
  as a clean one. BR-CT7 ships with the layer it governs, in slice 4.
- **Exit code 1 on block, 0 on warn** — deterministic findings gate a merge; nothing else
  does (ADR 0003).

### Verified against Story Complete itself
The self-model is the first Continuity target, and the loop now closes on it end to end:
`continuity_plan.py` → `extract_pytest.py` → `continuity_check.py` reports **2/23 scenes
covered, 5/97 outcomes**, 21 blocking findings, each carrying the exact scene ID and a
templated instruction. That number is the honest current state of the self-model's test
coverage, and it is the first time the product has been able to say it.

---

## [Unreleased — Continuity Priority 7, slice 3 step 4: the manifest and its extractor] — 2026-07-18

The implementation-side input to a Continuity run, and the first honest producer of one.
**BR-CT1 promotes GAP → ACTIVE.**

### Added
- **`docs/CONTINUITY-MANIFEST.md`** — the manifest format spec. `provenance`, `tests[]`,
  optional `results[]`. Its spec-side counterpart is the plan `continuity_plan.py` emits;
  a conformance run is those two documents matched against each other.
- **`tools/continuity_manifest.py`** — Layers 0 and 1. **BR-CT1 (Layer 0) runs first and
  alone**: a manifest with no extraction provenance is rejected *unread*, because every
  later layer would otherwise be validating a self-report. The same harness that can
  override the spine can write a flattering manifest, and checking assertions against one
  produces a confident answer to the wrong question. Layer 1 is format conformance, and
  carries no BR ID — a manifest that does not parse is a malformed input, not a spec
  violation.
- **`tools/extract_pytest.py`** — the reference extractor, ~250 lines, client-side. Two
  rules an extractor for another runner should copy: *ask the runner, do not read the
  source* (`pytest --collect-only` reports what pytest will actually run), and *stamp your
  own provenance* (the tool that collected is the tool that signs). Maps tests to scenes
  via a `@pytest.mark.scene(...)` marker, falling back to outcome IDs in the docstring —
  the convention this repo's own suite already uses. **A test whose scene cannot be
  determined is omitted, never guessed**: a guessed mapping produces a green Layer 2 over
  a suite that does not cover what the report claims, which is the exact failure this
  layer exists to prevent.
- **The `scene` pytest marker registered** in `tests/conftest.py`, so the convention the
  engine ships has a canonical spelling.

### Decided — the manifest `kind` vocabulary (plan § 9, open until now)
**Reuse `coverage_role`'s vocabulary**, read from `enum_values.coverage_role` rather than
restated. `coverage_role` already answers exactly the question BR-CT4 asks — *what kind of
coverage is this?* — on the spec side. A manifest-side vocabulary would be a second
statement of the same distinction, and would need a translation table between spec-side
`adversarial` and implementation-side `negative` forever; the translation table is where
the drift would live (ADR 0005).

One vocabulary, one registry, **two enforcement points**: Pass 1 checks node headers
(BR-S16), Layer 1 checks the manifest, because a manifest is not a node and Pass 1 never
sees one. Adding a coverage role enforces it in both places.

### Changed — the BR coverage checker learned a second fixture home
`nsm/check_rule_coverage.py` scanned only `nsm/test/*/expected.yaml`, so an ACTIVE rule
whose fixture is a pytest module read as uncovered. Left alone, that forces an
implemented and enforced rule to be catalogued GAP — a false entry in the document that
is the single source of truth for what the engine enforces.

A pytest module now declares its rules with a module-level `BUSINESS_RULES = [...]`, the
direct parallel of `business_rule:` in an `expected.yaml`. **The rule is "every
machine-enforced rule has a covering fixture"; where the fixture lives is an
implementation detail of the check it covers.** Read by regex, not by import, so the
checker can still report on a module that does not import cleanly — which is when the
report matters most. A module with no declaration is not a failure: most test modules
cover engine behaviour carrying no BR ID, and `nsm/test/` fixtures stay under the
stricter rule because a universe fixture exists *only* to exercise a catalogued rule.

Machine-enforced count 84 → 85.

### Notes
- `method: static-analysis` is accepted but recorded as the weaker claim it is, for stacks
  with no collection API. The report says which was used rather than treating the two as
  equivalent.
- A manifest with no `results` is **collection-only**: it answers "does the suite cover
  what the spec declares?" but not "does it pass?". Recorded explicitly so an unrun suite
  cannot read as a clean one.
- The junit reader uses the stdlib XML parser rather than a regex. A self-closing
  `<testcase/>` (pytest's shape for a pass) has no children, and a regex scanning forward
  for `</testcase>` reads the *next* test's `<failure>` as this one's — reporting a passing
  test as failed. Caught by the extractor's own fixture.

---

## [Unreleased — Continuity Priority 7, slice 3 step 2: the fingerprint re-point] — 2026-07-18

The second of slice 3's three prerequisites, and the one with a permanent consequence
(`docs/plans/continuity-slice-3-implementation-plan.md` § 0.2). `nsm/test/baseline.py diff`
byte-identical across all eight universes.

### Changed
- **Schema v1.15 — the BR-CT6 outcome-block fingerprint re-pointed.**
  `nsm/_canonical.py::outcome_canonicalize` covered `world_change` + `pass_threshold` +
  the `## Expected Outcomes` **prose section**. It now covers **`expected_outcomes` +
  `world_change` + `pass_threshold`**, read from the header, with no prose at all.
  Schema v1.13 moved the machine-readable outcomes into the header array, and that array
  — not the prose — is what Layer 3 matches against, so the fingerprint was pointed at
  the human mirror while the checker read the contract. It would have reported stale on
  a typo fix and stayed silent on an `assertion_expression` that changed underneath a
  claim.
  **The timing is the whole point.** [ADR 0006](decisions/0006-ratification-canonicalization.md)
  freezes this scope permanently at the first `eval_result` that embeds a hash, and the
  eval-writer is two steps away. No `eval_result` node exists in any universe, so nothing
  recorded moves and no conformance claim is invalidated — this was the last moment the
  scope could be corrected, and it is now closed. ADR 0008 had already moved every
  prose-derived hash once by stripping 294 prose severity markers.
- **The contract has a home in the meta file**, not only an ADR:
  `meta.schema.yaml` § `ratification_semantics.outcome_block_canonicalization` states the
  scope, the reason prose is excluded, and the reason the whole array is covered. A rule
  that can never change belongs where the schema is authoritative (Rule #5).
- **Corpus schema pin** `nsm/test/CORPUS.yaml` → 1.15, and
  `docs/AUTHORING-GUIDE.generated.md` regenerated (BR-G10). One pin for 100 fixtures,
  which is what that file exists to make cheap.

### Why prose left the hash
The prose section and `expected_outcomes[]` are meant to mirror each other, and where
they drift the header is authoritative for conformance. Hashing the prose too would mean
every cosmetic edit — a reworded bullet, a fixed typo — invalidates every conformance
claim on that scene, and **a staleness signal that fires on cosmetic edits is one authors
learn to ignore**: the erosion BR-G14 names, arriving through the door BR-CT6 opens. The
cost is accepted explicitly: on a prose-only scene an outcomes edit no longer invalidates
the eval, but such a scene has no stable outcome IDs, so Layer 3 cannot run on it and its
conformance state is already *unknown* — there is no claim there to invalidate.

The **whole** `expected_outcomes` array is hashed rather than a chosen subset, because
under permanence the two errors are not symmetric: hashing too much causes a false
*stale* (one unnecessary re-run), hashing too little causes a false *valid* (a
conformance claim silently wrong about the current spec).

**Note for slice 3 step 7:** the plan reserved v1.15 for `eval_result.outcome_block_sha`.
That field now lands as **v1.16** — this change took v1.15, because documenting a
permanent hash contract is a schema semantics change and the checklist requires the bump.

---

## [Unreleased — Continuity Priority 7, slice 3 step 1: the genre gate] — 2026-07-18

The first of slice 3's three prerequisites (`docs/plans/continuity-slice-3-implementation-plan.md` § 0.1).
No validation finding changed on any universe — `nsm/test/baseline.py diff` is byte-identical
across all eight. The change is to a tool's applicability, not to the validator.

### Added
- **`continuity_applies` genre override key** (`meta.genre-profiles.yaml` v1.5) — gates the
  Continuity arm by genre. Default `suppressed`; `product-spec` opts in as `blocking`.
  Continuity checks a spec against a running implementation, so a genre with no
  implementation has nothing for it to say: a game campaign has no test suite, and every
  scene would be reported uncovered by a suite that was never meant to exist. That is the
  category error [ADR 0008](decisions/0008-every-outcome-is-load-bearing.md) corrected for
  telemetry, one level up. It is the first key governing *whether a capability runs* rather
  than a finding's severity, so it is the first to narrow `allowed_values` — a refusal is
  binary, and a `warning` value would name a half-run that does not exist.
- **`GenreNotApplicableError`**, alongside `SpecNotValidError` under a new
  `ContinuityRefused` base. A universe outside the genre is refused **by name, stating its
  genre and the genres that do apply** — never answered with an empty plan. An empty result
  is indistinguishable from a clean one, which is BR-G12's failure (absence read as
  approval) reached through a different door. The applicable-genre list in the message is
  derived from the registry, so it cannot drift from what it quotes.
- **story-complete invariant tests** — the self-model is the first and highest-priority
  Continuity target, asserted by invariants rather than bytes: every active scene covered,
  every outcome traceable, no unresolved templates, generation deterministic.

### Changed
- **The golden fixture moved from `three-pigs` to `plausible`** —
  `tests/golden/continuity-plan-plausible.json`, and the ROADMAP fixture name becomes
  `test.continuity-plausible`. Slice 2 shipped the golden before the genre constraint
  existed, so the canonical Continuity fixture was a `serialized-drama` universe the arm
  now refuses. `plausible` is `product-spec`, small (4 scenes, 17 outcomes), and external,
  so nothing in this repo's development churns it. The retired three-pigs golden is
  replaced by the more valuable assertion: that three-pigs is *refused*.
  `story-complete` was deliberately not made the golden — CLAUDE.md mandates it changes on
  every capability PR, and a golden regenerated reflexively has stopped catching anything.
- **The corpus sweep now asserts a two-valued outcome** — every universe must produce
  either a non-empty plan or a refusal naming its genre. Slice 2's only real bug was
  invisible to the golden and obvious the moment the whole corpus ran.
- **Category 11 preamble corrected** on two counts: the fixtures are pytest fixtures, not
  `nsm/test/test.continuity-*` universe fixtures (an `nsm/test/` fixture is a universe run
  through the passes, and Continuity is a tool taking *two* inputs — no universe directory
  can express a manifest), and the genre scope is now stated where the rules are.

### Fixed
- **ADR 0008 vocabulary drift in the Continuity spec.** `object.test-continuity`,
  `scene.test-suite-generated`, `scene.conformance-gap-detected`,
  `scene.conformance-report-produced`, `canonical-glossary.yaml`, and
  `docs/ARCHITECTURE.md` § layer taxonomy each still said "every **blocking** expected
  outcome" — a severity that no longer exists. Left standing it would have been read as
  the spec by whoever implements Layer 3 next. Every outcome is load-bearing; BR-CT3
  governs all of them.
- **Two surviving `BR-M` references** in `docs/BUSINESS-RULES.md` (ADR 0007's known limit:
  a rename that leaves a reference in the catalogue teaches the next author that both
  names are live). Released CHANGELOG entries keep the historical name by design.

---

## [Unreleased — Continuity Priority 7, slice 1: the structured outcome format] — 2026-07-17

The first slice of the Test Suite Validator (Goal #9), reshaped 2026-07-17 to the
ledger-before-matcher sequence: the stable outcome ID is the join key every later slice
reads (export, ledger, `--diff`, matcher), so it ships first. No validation finding
changed on any of the eight universes — `nsm/test/baseline.py` reports issue-set delta +0
across all of them; the backfill added content, not findings.

### Added
- **Schema v1.13** — `scene.expected_outcomes[]` documented as an optional structured
  header field (it was used by two career-compass scenes and read by the Pass 3 telemetry
  checks, but undocumented — the `decision_log` v1.9 situation). Each entry:
  `{ id, outcome, severity?, assertion_expression?, telemetry? }`. The `id` is the stable
  outcome identifier `{scene-id}/o{n}`. New enum `outcome_severity: [blocking, warning]`
  with an `expected_outcomes[].severity` row in `enum_enforcement`, so severity validates
  through the generic BR-S17 walker (no new code). Additive; no existing node required a
  change.
- **BR-S20** (Pass 1, block) — `expected_outcomes[].id` must be well-formed
  (`{scene-id}/o{n}`, positive-integer suffix) and unique within the scene. The suffix is
  not tied to list position: the ID is stamped once and is stable under reordering or
  deletion. Fires only where the optional field is present, so prose-only scenes stay
  valid (conformance unknown, not invalid). Implemented as a `PASS1_CHECKS` registry row;
  fixtures `test.outcome-id-wellformed`, `test.outcome-id-duplicate`.
- **`tools/backfill_outcome_ids.py`** — mechanical, deterministic, idempotent stamping of
  outcome IDs across a universe root (respects `.story-complete.toml`). Insertion is
  surgical: it restamps existing IDs or inserts one `expected_outcomes[]` block before the
  header's `connections` key, leaving every other byte — formatting, key order, ASCII
  escaping, CRLF — untouched, so a migration of existing content is not buried under
  whole-header reformatting. Strips both reference severity conventions
  (`` `severity: X` `` and `**Severity: X** —`) from outcome text.
- Self-model: `object.nsm-validator` gained the `outcome-id-malformed-blocked` outcome.
- **[ADR 0007](decisions/0007-continuity-not-marionette.md) + the corpus rename** — the
  conformance arms are **Continuity** (Test / Architecture / Experience Continuity),
  retiring "Marionette". The old name described the artifact under test rather than the
  thing testing it, and its puppetry metaphor claimed control over generation that the
  product boundary disclaims. Executed across 40 files: `BR-M1…BR-M7` → `BR-CT1…BR-CT7`,
  `object.test-suite-validator` → `object.test-continuity`,
  `story.marionette-conformance` → `story.continuity-conformance`, the `marionette` tag,
  the planned `test.continuity-*` fixture names, and the Pass 4 assertion. No finding
  changed on any universe; 100/100 fixtures and 405 tests green, and the BR coverage
  count is unchanged at 85 machine-enforced IDs. Released changelog entries keep the old
  name by design.
- **[`research/modelling-standards-map.md`](research/modelling-standards-map.md)** — what
  to borrow from existing modelling standards and in what order: vocabulary first (Design
  by Contract, guards, Event Modelling, SHACL shapes, EARS, C4), positioning second (lead
  with conformance harness, never with typed graph), interop last and demand-driven
  (Gherkin, ReqIF, SCXML as export targets, never as internal representation). Includes
  the prepared answer to "isn't this extended UML?" — the overlap is notation; the
  difference is direction of proof.
- **`borrowed_vocabulary`** in `universes/story-complete/canonical-glossary.yaml` — seven
  concepts Story Complete arrived at independently that already have durable names, each
  mapped to its origin and the field it describes: Design by Contract's
  precondition/postcondition/invariant (`preconditions` / `world_change` / rule nodes),
  the statechart **guard**, Event Modelling's **event** and **read model**
  (`world_change[].sets` / `condition.` nodes), SHACL **shapes** (the BR catalogue), EARS
  (`rule.assertion` phrasing), and C4 (Architecture Continuity's altitude). CLAUDE.md
  Rules #3 and #6 now name the contract explicitly. Prose convention only — no schema
  field, no validator change.

- **BR-G17** (governance, fatal) — a duplicate BR ID is a parse error naming the ID and
  every row that claims it. `check_rule_coverage.py` read the catalogue's IDs into a
  `set`, so two rows sharing an ID did not collide — they *merged*, one rule silently
  inheriting the other's fixture coverage while the run stayed green and the only symptom
  was a total that dropped. Found the hard way during the ADR 0007 rename: `BR-M1…BR-M7`
  were renamed onto `BR-C`, which was already Category 8 (Connection Governance, eight
  ACTIVE rules with live fixtures); seven IDs merged, `validate.py --test` reported PASS,
  and the machine-enforced count fell 85 → 78 with nothing naming the cause. This is
  BR-S20 one level up — there a duplicate outcome ID makes the test↔outcome join silently
  wrong, here it makes the rule↔fixture join silently wrong. Scoped to the `## Category N`
  tables, where rules are *defined*; the Gap Summary lists some of the same IDs again as
  cross-references, which is the document working. The parser raises
  `DuplicateRuleIdError`; the CLI renders it as a blocking failure rather than a
  traceback. Fixture `tests/test_br_id_uniqueness.py`; self-model outcome
  `duplicate-rule-id-blocked` on `object.nsm-validator`.

- **`tools/continuity_plan.py` — Continuity generation mode (Priority 7, slice 2).** Delivers
  `scene.test-suite-generated`'s two world changes and nothing beyond them:
  `test-stubs-emitted` and `coverage-map-computed`. Emits a **language-neutral test plan**
  — per scene, the setup chain (typed preconditions resolved through upstream
  `world_change`), one assertion per `expected_outcomes[]` entry carrying its stable
  outcome ID, adversarial cases from `## When It Goes Wrong`, NFR checks from
  `rules_in_effect`, and the declared `pass_threshold` — plus the coverage map that is the
  Layer 2/3 input. Not runnable test code: Story Complete produces validated input, the
  harness generates artifacts, and Layer 0 extraction is runner-native so the consumer's
  stack is not knowable here. Deterministic — no LLM, no wall-clock stamp — which is what
  makes the golden fixture possible. Validation runs **in-process** rather than trusting a
  record stamped into the export, because a stamp in a file is a self-report and rejecting
  self-reports is the principle Layer 0 is built on. Runs clean across all eight universes:
  146 scenes, 483 assertions, all traceable. Golden fixture
  `tests/golden/continuity-plan-three-pigs.json`.
- **`tools/serialize.py::resolve_variables`** — the variable resolver now implements all
  seven scopes `nsm/meta.variable-injection.yaml` declares. It had five, and no
  ID-chaining, so `{{secondary_characters.0.name}}`, `{{preconditions.0.outcome}}` and
  `{{connections.leads_to.0}}` survived into serialized prose as raw tokens. Found because
  the test plan shipped them into assertions, where a harness cannot check them. One
  implementation, shared by the serializer and the plan builder — two resolvers would
  drift. Pinned by `tests/test_variable_resolution.py`. Serializer output is byte-identical
  for existing exports (the gap only ever appeared under `--resolve-templates`).
- **`tools/serialize.py::build_universe_payload`** — extracted from `serialize_universe` so
  an in-process consumer can read the serialized form without a filesystem round trip.
  Behaviour-preserving; `serialize_universe` now calls it.

- **Schema v1.14 — `expected_outcomes[].severity` removed ([ADR 0008](decisions/0008-every-outcome-is-load-bearing.md)).**
  Every expected outcome is load-bearing: it must be asserted and, in a product genre, it
  must be observable. A severity gradient is an author-controlled opt-out from the
  enforcement the architecture exists to provide. Removed with it: the `outcome_severity`
  enum, its `enum_enforcement` row, 10 header declarations, and 294 prose `severity:`
  markers. If an outcome is not worth asserting it is not an expected outcome — delete it
  from the array and leave it in the prose.
- **`telemetry_binding_required` genre override** — observability is now opt-in per genre,
  defaulting to `suppressed`; only `product-spec` turns it on. The removed severity filter
  had been acting as an accidental opt-in: without it the telemetry check demanded
  production instrumentation for 401 outcomes in Curse of Strahd, a D&D campaign.
- **`nsm-validate --telemetry-gaps`** — lists every outcome with no telemetry binding,
  grouped by scene, in text or under a `telemetry_gaps` key in `--format json`. The
  actionable detail behind the BR-T4 coverage number. Honours the genre gate: where
  observability is suppressed it says so rather than listing a check that is not running.

### Removed
- **BR-T1 (`telemetry.unobservable-outcome`) retired.** It emitted one warning per outcome
  with no telemetry binding. Once every outcome counted, that was 165 warnings across the
  three product universes — 97 on the self-model alone at 0/97 instrumented — none
  clearable without authoring 97 bindings. That is the erosion BR-G14 names. BR-S19 had
  already decided this shape for the identical problem: an unsigned node produces a
  coverage inform, not a per-node finding, because it is a fact rather than a defect. An
  uninstrumented outcome is the same. BR-T4 reports the number; `--telemetry-gaps` lists
  the specifics.

### Changed
- The eight reference universes: 135 scenes gained an `expected_outcomes[]` array
  (`id` + `outcome`). career-compass's two hand-authored scenes were restamped from
  semantic IDs to the positional scheme, their `severity` and `telemetry` bindings
  preserved. Severity and telemetry are populated into the header in slice 2, after the
  telemetry pass is scoped to the universe that owns the instrumentation registry.

### Deferred (named, not lost)
- **Slice 3 must re-scope the BR-M6 staleness fingerprint.** `nsm/_canonical.py`
  `outcome_block_hash` currently hashes the `## Expected Outcomes` prose; now that the
  machine-readable outcomes live in the header field, that scope must be re-pointed at
  `expected_outcomes[]` before the first `eval_result` embeds a hash — after first write
  it is frozen (ADR 0006). Recorded in the schema v1.13 changelog and in the ADR.

---

## [Unreleased — repository simplification] — 2026-07-17

**No validator behaviour change** — proven, not asserted: `nsm/test/baseline.py` captured every universe's full JSON output before the work began, and every phase ended byte-identical to it. Plan: `.untracked/simplification-plan.md`.

### Added
- `docs/decisions/` — ADRs 0001–0006: one home per load-bearing decision (determinism boundary; absence-is-not-approval; inform severity; universe-root resolution; enum closure; ratification canonicalization). Other prose now states rules briefly and links
- `nsm/README.md` — meta-file index (file → owns → read by → drift guard) and module map
- `nsm/test/CORPUS.yaml` — one schema pin for the whole fixture corpus; a schema bump updates one file instead of 78 `expected.yaml` files. Per-fixture `schema_version` still overrides, for fixtures deliberately pinning old behaviour
- `nsm/test/baseline.py` — refactor invariant helper (`capture` / `diff`)
- `PASS1_CHECKS` / `PASS3_CHECKS` — the pass runners iterate declarative check tables (name, exercising fixtures, scope gating, invoke); `tests/test_check_registry.py` fails on a row naming an absent fixture
- `nsm/_canonical.py::outcome_block_hash` — the BR-CT6 fingerprint at outcome-block scope (`world_change` + `pass_threshold` + `## Expected Outcomes`), defined ahead of its consumer so no eval-writer invents a second scheme; not load-bearing until the first `eval_result` embeds one
- `nsm/_node_write.py` — the one way the engine writes a fact into a node header, extracted from `nsm-ratify` for reuse by the Continuity eval-writer

### Changed
- `nsm/` and `tools/` are regular packages: the identical 8-line sys.path bootstrap is gone from all 23 modules; internal imports are package-relative; directly-run files re-enter the package via a small runpy shim
- `_common.py` (785 lines, six concerns) split into `_root.py` / `_meta.py` / `_header.py` / `_variables.py` behind an 82-line re-export façade — no importer changed
- `validate_universe` iterates an ordered pass table (`_PASSES`) with declared gating — the seam the Continuity conformance pass registers into
- `docs/ROADMAP.md` 718 → 537 lines: completed-decision essays moved to CHANGELOG/ADRs/git history; Supabase schema to `docs/reference/`; every open item retained

### Fixed
- Latent `NameError` in the PyYAML import guard (referenced `_sys` after the bootstrap that defined it was removed years of edits ago)

---

## [v0.5.0 — the engine is the single signer] — 2026-07-17

**Engine 0.5.0 · Schema 1.12 · MINOR** — new capability that cannot fail an existing universe: `ratified` is additive and optional, and BR-S19 fires only on a node that carries one. A repo that signs nothing sees no new output of any kind.

`status: active` asserts authoring completeness — "not stub, not draft" — and is set by whoever wrote the file, which increasingly means an agent, in bulk. Nothing in the schema recorded that a human ever read a node. Chronium (the first real product to meet the validator) hit this at 252 nodes and built its own per-node signature in JavaScript because the engine had no hash to call; every node signed under that scheme was a byte-for-byte compatibility burden in waiting. Decided 2026-07-16 (ROADMAP § 15): adopt the mechanism, and **the engine owns the signing** — recording a signature is the same act as recording an eval result, a deterministic graph operation on the `nsm-validate` side of the line; authoring stays where it was put.

### Added
- **`ratified: { by, on, sha }`** (schema v1.12) — an additive optional field on every node type recording a human approval decision. Deliberately **orthogonal to `status`**: coupling them ("active implies signed") is campaign scaffolding, not schema semantics — it would relax stub enforcement wherever nodes are flipped to `draft` for a burn-down list, and fail every universe that has not opted in. The presence of the block *is* the ratification state. Semantics, fields, and limits documented in `meta.schema.yaml` § ratification_semantics
- **`nsm/_canonical.py`** — the canonicalization, fixed permanently, translated from Chronium's `tools/lib/node-hash.mjs`: header parsed and re-serialized deterministically (keys sorted recursively, 2-space indent, non-ASCII unescaped) with `ratified` and `status` excluded; body normalized only for CRLF→LF, per-line trailing whitespace, and trailing newlines; sha256 hex over the joined canonical string. No Unicode normalization — the bytes the human read are the bytes the hash covers. One deliberate divergence from the JS: text *before* the header fence is hashed too (Chronium anchored its fence at byte 0, so a preamble could not exist; the engine's parser accepts one, and a hash that ignored it would let an edit land in front of a signed header without rotting the signature). **One fingerprint, two consumers:** BR-M6 (Marionette staleness) consumes this same primitive at outcome-block scope when it is built
- **BR-S19 promoted GAP → ACTIVE** — Pass 1 blocks on a `ratified` block whose `sha` no longer matches the node's current content hash (the node was edited after it was signed), and on a block with no verifiable `sha` (a signature that cannot be verified asserts nothing checkable). **An absent block is not a finding** — unsigned is a fact, not a defect; *"nothing merges unless signed"* is the consuming repo's CI policy, not an engine rule (the same split BR-T4 makes)
- **Signature-coverage inform** — when a universe contains at least one validly signed node, Pass 1 emits one inform on the universe node: `signature coverage: N of M nodes signed`. Emitted only on opt-in, so no existing universe's output changes
- **`nsm-ratify <node-id>`** — the fourth console entrypoint alongside `nsm-validate` / `nsm-context` / `nsm-serialize`. Writes the signature (`--by` defaults to git `user.name`, `--on` to today); `--unsign` revokes it; `--path` overrides root resolution, which otherwise follows BR-G12 exactly like every other entrypoint. Refuses fuzzy id matches (signing the wrong node is worse than signing none), refuses nodes that fail BR-S18 (no trustworthy content to hash), and self-checks after writing that the recorded `sha` still matches — a failure there means the canonicalization contract is broken, and it will not write a signature that is stale at birth
- `nsm/test/test.stale-ratification-signature/` — stale blocks; valid is silent (and proves the exclusions: writing the signature did not invalidate it); unsigned is silent; coverage inform pinned at `1 of 4 nodes signed`
- `tests/test_ratify.py` — 19 tests pinning the canonicalization contract (exclusion list, reformat/CRLF/trailing-whitespace invariance, preamble coverage, edit sensitivity), the write path (idempotent sha, body preserved byte-for-byte, unsign), and the Pass 1 check end to end
- Self-model: `object.ratification-signer`, `scene.node-ratified`, `scene.stale-signature-detected`, `story.ratification`; `object.nsm-validator` gains `stale-signature-blocked` and `signature-coverage-reported` outcomes; universe assertion `assert.signer-declares-signing-outcome`; `character.engineering-lead` appears in the new story — signing is not authoring, and Priya is the character who does not author

### Changed
- `nsm/meta.schema.yaml` → v1.12 (additive; no backfill); `docs/AUTHORING-GUIDE.generated.md` regenerated (BR-G10); all 78 version-pinned fixtures updated to `schema_version: "1.12"`
- `test.golden-story-complete` — the self-model grew to 10 stories / 23 scenes / 10 objects; `story.ratification` carries the same intentional INVEST I warn as every other chained story in the pipeline

---

## [v0.4.0 — absence is not approval] — 2026-07-16

**Engine 0.4.0 · Schema 1.11 · BREAKING** — no schema change, but a node file that never validated now blocks. A repo whose node files all parse sees no new blocking finding; a repo carrying a malformed one goes green → red, and that is the finding rather than a regression.

Four rules, found one behind the other, all saying the same sentence. **A validator's silence is read as approval, so it must never be given for free.**

- **BR-S18** — a node file whose header cannot be parsed is a blocking failure, not an absence. *The content the engine validates.*
- **BR-G16** — a meta file that cannot be parsed is fatal, not an empty registry. *The registries it validates against.*
- **BR-G14** — an advisory does not colour the result. *What the result claims.*
- **BR-G15** — a fixture validates the universe it declares. *What the test suite claims.*

The first two are new here. The second two were staged as a separate change and ship in the same release, because they are the same rule seen from four sides and a release that fixed only some of them would be telling half a story.

BR-S18 is the one that changes the version number. Everything else in this catalogue is a check on a node the loader admitted; a node the loader dropped is governed by nothing at all. So it is not a check among the others — it is the entry condition for all of them.

---

### BR-S18 — an unreadable node is broken, not absent

`parse_node` returned `None` on a `JSONDecodeError`, and `load_nodes` skipped anything returning `None`. A node file with a JSON typo did not become an error. It became a file that had never been there.

Two failure modes, both demonstrated against `three-pigs`:

**Unreferenced — silent.** A new scene with one trailing comma: `Overall: PASS`, and the run never names the file. The author wrote a scene, ran the validator, and was told the universe was clean. The scene did not exist to the tool.

**Referenced — worse than silent, because it is wrong.** A typo in a scene others point at produced four blocking errors on four *innocent* files, each reading `referenced node 'scene.wolf-challenges-brick-house' does not exist in the universe`. The file exists. It is on disk. The broken file is never named, and the author goes hunting through `object.shelter` for a reference that was always correct.

The discriminator is the **filename**, not the content. The naming convention is what declares a file to be a node, so `scene.foo.md` is one and must parse, while `README.md` is not one whatever it contains — including a fenced JSON example. Deciding by content would invert both cases: it would make a README with a JSON snippet into a broken node, and leave `scene.foo.md` with a truncated header invisible. Nine READMEs and planning docs sit beside node files across `universes/`; they stay invisible, and the fixture pins that with a control file.

#### Added
- **BR-S18.** A node-named file with no ` ```json ` block, an unparseable header, a non-object header, or a header declaring no `id`/`type` is a blocking Pass 1 failure naming the file and the parse error. The issue is keyed by filename because a broken node has no id — which is the problem with it
- `nsm/test/test.unparseable-node-header/` — two broken nodes and one control README carrying a deliberately broken JSON fence, which must not be reported
- `NodeFile.parse_error`; `TYPE_PREFIXES` and `_infer_type_from_filename` move to `_node_io.py` beside the parser that now needs them (re-exported from `_common`, so every importer is unaffected)

#### Changed
- Four tests in `tests/test_node_io.py` asserted that each of these cases returned `None` — the old contract was the defect, written down. Rewritten to the new rule, plus the control cases

---

### BR-G16 — an unreadable registry is fatal

`_load_yaml_sections_iter` caught `yaml.YAMLError` and `continue`d, so a malformed meta file was indistinguishable from an absent one: the loader returned fewer sections and every caller carried on against a registry it had never read.

**It was already happening, in five of the engine's ten meta files.** Turning the rule on immediately failed the engine's own build and named them:

| Meta file | Section silently dropped | Cause |
|---|---|---|
| `meta.schema.yaml` | `stub_semantics` | `- A stub node is converted to status: draft …` — an unquoted scalar containing `: ` |
| `meta.invest-gate.yaml` | `pass_4_module`, `pass_4_trigger`, `pass_4_covers`, `pass_4_token_note` | a flow sequence with trailing prose |
| `meta.reasoning-modules.yaml` | `planned_modules` | contract lines like `array of objects (id: object node ID, …)` |
| `meta.variable-injection.yaml` | `validation_integration` | a multi-line plain scalar whose continuation contains `: ` |
| `meta.scalability-constraints.yaml` | `invalidated_risks` | **a stray `---` inside the `known_risks:` list** — which also orphaned `risk.universe-assertion-staleness`, a fully documented risk that had never been part of the registry |

The honest scope: **none of those keys are read by code**, so no check was silently disabled — the checks that consume the gate specs read `pass_3_rules`, which parsed. The damage is that `meta.schema.yaml § stub_semantics`, the source `BR-R4`/`BR-R5`/`BR-R6` cite, was unreadable to its own tooling. That is a BR-G5 violation ("meta files are the source of truth") rather than a validation hole — but it is the identical mechanism that made five of the seven sections of `meta.domain-vocabulary.yaml` unreadable until v0.3.0 went looking, and next time it may land on a key the code does read.

A *missing* meta file still yields nothing and callers still fall back. That is a different case and a deliberate one: an engine installed without a spec file should degrade its guarantee, not crash. **Malformed is not missing.**

#### Added
- **BR-G16** and `MetaFileError`, naming the file, the section, and the parse failure. `nsm-validate` exits **2** — the same code BR-G12 uses for an unresolvable universe root, because both mean "the engine cannot tell you anything trustworthy about this repo", which the caller must be able to tell apart from "this repo has a problem" (exit 1)
- `tests/test_meta_loader.py` — malformed raises, missing degrades, empty sections stay legal, and every shipped meta file parses

#### Fixed
- The five malformed meta files above, and with them `risk.universe-assertion-staleness` rejoining `known_risks`

---

### `--version`

`nsm-validate --version` and `nsm-context --version` report the engine version and the schema version it enforces (`nsm-validate 0.4.0 (schema 1.11)`). The product's guarantee is that an author's machine and the merge gate run identical logic; a pin nobody can read is not a pin. Reported by both commands because the hooks reach the engine through `nsm-context` (BR-G12), and when a hook and the gate disagree the first question is which engine each is running.

`pyproject.toml` stays the single source of truth: a vendored `pyproject` beside the engine outranks installed package metadata, for the same reason the hooks prefer the vendored tools — in the engine's own repo the working copy is the truth, and a developer who just bumped the version must see the bump.

---

### The result means what it says (BR-G14, BR-G15)

The validator has emitted three severities for a long time — `block`, `warn`, `inform` — and rendered them distinctly as `[BLOCK]`, `[WARN]`, `[INFO]`. But only two result levels ever existed. `_result_from_issues` folded `inform` into `warn`, and `validate_universe` put informs in the `warnings` bucket, so an advisory coloured the result exactly as loudly as a defect.

The consequence was visible in the demo. `three-pigs` — the canonical happy-path universe, zero warnings, zero blocks — reported **WARN**, on the strength of two SPIDR advisories, one of which says *"no action required"* in its own text. `test.golden-three-pigs` had `pass_3_result: warn` baked in as its expected contract, while the fixture's own description said the universe "must pass cleanly". The two disagreed and the description was right.

Worse, it was structural rather than incidental. `universe_role: self-model` and `universe_role: test-fixture` each emit their role INFORM by construction — no authoring choice can remove one. So `story-complete` could never report green, and the maintenance reminder CLAUDE.md *requires* to remain was itself what kept the result yellow.

This is BR-G12 seen from the other side. There, a run that checked nothing must not report success — silence must not overstate the guarantee. Here, a run that found nothing actionable must not report a warning — noise must not understate it. **A warn an author cannot clear is one they stop reading, and they stop reading the warns beside it too.**

#### Added
- **BR-G14 — an advisory never colours the result.** A run whose only findings are informs is a pass. `inform` colours neither the pass result, nor the overall result, nor the exit code; only `warn` yields WARN and only `block` yields FAIL. Informs still print as `[INFO]` — suppressing them would also produce a green result and would be the wrong fix, because the information is worth keeping. It just must not claim something needs doing
- **`informs:` key in fixture `expected.yaml`** — informs now have their own bucket in `validate_universe` and are asserted as strictly as failures and warnings. This is precisely *because* they no longer colour the result: nothing else would notice an inform that silently stopped being emitted, and several are load-bearing (`test.golden-story-complete` pins the self-model reminder)
- `nsm/test/test.inform-only-is-pass/` — the regression fixture. A universe declaring `universe_role: test-fixture`, so its single inform is guaranteed by construction, with everything else deliberately clean. Asserts both halves of the rule: the result is `pass`, and the inform is still emitted
- `tests/test_result_severity.py` — 13 unit tests over the severity/result matrix, including that an inform masks neither a warn nor a block

#### Changed
- `test.golden-three-pigs`, `test.decision-log-missing`, `test.spec-root-cause-chain` — `pass_3_result` `warn` → `pass`. All three are inform-only; all three were reporting a warning no author could clear
- 16 fixtures moved their `severity: inform` entries from `warnings:` to `informs:`. No finding changed — only which bucket reports it

#### Fixed
- `three-pigs` and `plausible` — the two universes whose findings are exclusively advisory — now report PASS instead of WARN

---

### BR-G15 — a fixture validates the universe it declares, or it fails

Found while correcting the fixture above, and the more serious of the two.

`test.golden-three-pigs` declared `universe_path: "../../../app"`. `app/` had not existed for a long time. The absent path fell through to a fallback that scanned every universe for the fixture's `tag_filter` — which quietly found the right nodes, so nothing ever reported the dead path.

But `universe.three-pigs` carries no `tags`, so the tag-scan silently dropped the **universe node**. Without it there is no `genre` (the `serialized-drama` profile was never applied — the fixture ran at `genre: ''`) and Pass 4 has no assertions to evaluate. The three `all_reference` assertions that universe declares were dead. Stripping `rule.structural-integrity` from a wolf scene — a direct violation of the universe's central assertion — still produced `pass_4_result: pass`.

The canonical golden fixture, the one CLAUDE.md requires be verified explicitly against any `universes/three-pigs/` change, had been reporting green over a node set nobody chose.

This is BR-G12 inside the test harness. Absent-because-not-shipped and absent-because-the-path-is-wrong look identical on the filesystem and are opposite problems. They are now told apart by asking whether the engine's own `universes/` is present: if it is, the reference universes are here and a declared path that misses them is stale — **fail**. If it is not, the engine is pip-installed without its content — **skip**, as before.

#### Added
- **BR-G15**, and `tests/test_fixture_contract.py` (10 tests) enforcing both halves: every declared `universe_path` resolves, and the loaded node set contains a universe node. The second is asserted as an outcome rather than a mechanism — a `tag_filter` is merely the easiest way to lose the universe node, not the only one

#### Changed
- `test.golden-three-pigs` — `universe_path` corrected to `../../../universes/three-pigs`; `tag_filter` removed (it was what excluded the universe node); `pass_4_result: pass` now declared, so the assertions are pinned rather than absent. The fixture now loads 17 nodes rather than 16, applies the `serialized-drama` profile, and evaluates all three assertions
- `_run_fixture` — the tag-scan fallback is removed. Its own comment claimed it was "only legitimate when a tag filter identifies the intended nodes"; the comment on the branch directly below it said scanning the working directory "would report a pass or fail that means nothing". Both could not be true, and the second one was
- `nsm/test/README.md` — `test.golden-three-pigs` was documented as an `episodic-comedy` fixture. The universe node says `serialized-drama`. It was neither in practice, because the genre was never read at all. Corrected, along with the "two golden fixtures exist" count (there are four)

---

### Marionette is specced before it is built

**Docs + self-model only · no engine change, no schema change, no new finding on any existing universe.** Marionette (the spec-to-implementation conformance triad) was designed in ROADMAP/ARCHITECTURE/VISION prose but was unspecced by the project's own governance: it appeared nowhere in `universes/story-complete/` and carried no BR IDs. Per the required sequence (documentation → self-model → fixture → code), this change catalogues the rules and authors the self-model nodes before any validator code exists.

#### Added
- **Category 11 — Marionette Conformance (BR-M1…BR-M7)** in `docs/BUSINESS-RULES.md`, all `GAP` by design: the fixture-before-code discipline means no BR-M rule may go ACTIVE until `nsm/test/test.marionette-*` fixtures exist. The catalogue defines the layer each rule runs in and its severity — deterministic layers block, the semantic layer warns
- **Self-model nodes**: `object.test-suite-validator` (the first Marionette arm), `location.conformance-check`, `scene.test-suite-generated`, `scene.conformance-gap-detected` (adversarial), `scene.conformance-report-produced`, and `story.marionette-conformance` — the capability is now declared in the universe that governs the product
- **Pass 4 assertion** `assert.marionette-declares-conformance-outcome` on `universe.story-complete` — the conformance capability can no longer silently drift out of the self-model
- **Marionette layer taxonomy** in `docs/ARCHITECTURE.md`: Layers 0–4 defined per arm, mirroring the validator's pass architecture. Layer 0 (deterministic manifest extraction) is new — it closes the manifest trust gap, where two of three arms would otherwise validate an AI-generated self-report. Severity policy stated: deterministic findings (L0–L3) block; semantic findings (L4) warn — an LLM judgment never gates a merge

#### Changed
- **Resolved a genuine contradiction about the determinism boundary**: `docs/VISION.md` (freemium gate table) described Layer 3 as AI-assisted; `docs/ARCHITECTURE.md` — and VISION's own cost-architecture section — declared Layers 1–3 deterministic. Resolved in favour of Layer 3 determinism: assertion matching is set arithmetic over stable outcome IDs, not an LLM judgment. Only Layer 4 (semantic adequacy) consumes server-side tokens
- `docs/ROADMAP.md` § Marionette: the structured outcome format spec is re-stated as the critical-path dependency of the whole enforcement claim (without stable outcome IDs, Layer 3 collapses into Layer 4 and the conformance check becomes an LLM opinion); Layer 0 extraction items added to the Architecture and UI arms; eval-staleness hash and the closed-loop violation contract added to the Test Suite arm

---

## [v0.3.0 — a declared vocabulary is now an enforced one (BR-S17)] — 2026-07-14

**Engine 0.3.0 · Schema 1.11 · BREAKING** — a universe carrying a value outside a declared vocabulary validated clean before this release and blocks at Pass 1 after it. Spec repos are pinned, so nothing upgrades without choosing to. Read the migration below before you do.

The schema declared controlled vocabularies for nine header fields. Pass 1 enum-checked five of them. The other four were validated by nothing — an author could invent a value and it would survive indefinitely, because the validator reported the universe clean.

The silence was not neutral. It was read as approval, and the checks that *consume* those fields made it worse: they skip values they do not recognise rather than reporting them. `_pass3_propp` resolves a story's Proppian ordinal by looking `story_type` up in the spine table and moves on when the lookup misses — so a story with an invented type was silently exempt from `propp.sequence-violation` for its entire life, and its author saw a green run and concluded the arc ordering had been validated. It had never been examined. `cov.signal-reaction-symmetry` only recognises the literal string `signal`, so an outcome typed `information-disclosed` did not merely go unchecked — it disabled the symmetry check for that outcome while the universe reported clean.

This is the same principle as BR-G12, one layer down. **A check that silently passes on something it never examined is worse than no check, because you trust it.**

The engine's own corpus was carrying the defect. Twelve outcomes across six Curse of Strahd scenes were typed `state` — not a legal value. Ten stories carried unregistered `story_type` values, including three of the fixtures that exist to test the SPIDR gate. None of it had ever produced a warning.

### Added
- **BR-S17 — every declared vocabulary is enforced.** Pass 1 now checks `scene.prominence`, `scene.world_change[].outcome_type` and `story.story_type` against their declared vocabularies (block), alongside the five it already checked. Nested list fields are walked element-wise, so the error names `world_change[1].outcome_type` — the outcome that is wrong — rather than the scene it lives in
- **`enum_enforcement` in `meta.schema.yaml`** — the closure mechanism, and the reason this is a rule about the schema rather than about three fields. It is a declarative table: every field with a vocabulary, the node types it applies to, the registry its values come from, and its severity. Pass 1 is driven off the table, so the next field to gain a vocabulary is enforced by adding one row. The four hand-written enum helpers (`_p1_check_rule_enums`, `_p1_check_coverage_role`, `_p1_check_scene_type`, `_p1_check_universe_role`) are retired into it; BR-S3/S4/S5/S6/S13/S16 are now enforced *through* it, with their messages and severities unchanged
- **BR-G13 — the enum registry may not drift from the vocabularies that define the terms.** `enum_values` is now the single registry Pass 1 reads. Three vocabularies are still *defined* elsewhere, because the defining file carries semantics the checker does not need but authors do — `story_type`/`scene_type` in `meta.story-taxonomy.yaml` (gating, Proppian spine), `outcome_type` in `meta.domain-vocabulary.yaml` (prose definitions). `tests/test_enum_registry_drift.py` asserts each mirror is exact in both directions, so registering a story type in the taxonomy without mirroring it fails the build instead of silently blocking every universe that adopts it. Its last test asserts the closure property itself: no vocabulary in `enum_values` may lack an enforcement row
- **`story_type: side-quest`** registered in `meta.story-taxonomy.yaml` (spine suppressed, both gates optional) — optional content that is not on the value spine. It was already in use on six Curse of Strahd stories but had never been registered, which is *why* those six were silently exempt from Propp sequence validation. The exemption is now deliberate and documented rather than accidental
- `nsm/test/test.declared-enum-vocabulary/` — the regression fixture, carrying the real values that motivated the rule: `prominence: high` (from the parallel `low|medium|high` vocabulary found on 79 of 105 scenes in a spec repo that validated clean) and `outcome_type: information-disclosed` (an invented synonym for `signal`, found on 6 outcomes; correcting it immediately surfaced 20 genuine warnings that had been invisible). A legal third outcome in the same scene asserts the element-wise walk reports only the offending entries

### Changed
- Schema **1.10 → 1.11**. `enum_values` gains `prominence`, `outcome_type`, `story_type` and `scene_type` and becomes the single machine-checked registry
- `meta.story-taxonomy.yaml` 1.3 → 1.4 (registers `side-quest`)
- **Corpus migration.** Curse of Strahd: 12 outcomes retyped `state` → `state-change`. Career Compass: 4 stories remapped off unregistered types (`transactional`, `exploratory` ×2, `return-visit`) onto `core-journey`. SPIDR fixtures: `feature` and `core-flow` → `core-journey`
- Four new **warnings** on Career Compass, and they are the point. `propp.acquisition-outcome-required` (B3c, warn) now fires on the four remapped stories: a core-journey story that produces no `outcome_type: signal` outcome delivers nothing the character can act on. The finding was always true — it was unreachable, because the invented `story_type` meant the check never ran. Left standing rather than suppressed; fixing the stories is authoring work on that universe, not engine work

### Fixed
- **`meta.domain-vocabulary.yaml` could not be parsed** — five of its seven sections were invalid YAML (`usage:` written as a bare comma-separated list of quoted strings, which is not a YAML sequence), and `_load_yaml_sections_iter` silently skips any section that fails to parse. The engine's canonical term registry — the file CLAUDE.md names authoritative for all prose usage — had been substantially unreadable to its own tooling, with no error anywhere. Found only because BR-G13 tried to read `outcome_type` out of it. The 18 malformed `usage` fields are now proper YAML lists and all seven sections parse

---

## [v0.2.0 — the universe root is resolved, not assumed (BR-G12)] — 2026-07-14

**Engine 0.2.0 · Schema 1.10 · MINOR** — no schema change, and no new finding on any existing universe. A repo that adds no config file behaves exactly as it did at v0.1.0.

Story Complete governs products that already exist, and a product that already exists already has a directory layout — one its own tooling refers to by path. `universes/` was hardcoded in three places, so adopting the engine meant restructuring the repo first. That is an adoption tax charged before the tool has shown any value, and Goal #16 names adoption cost as the existential threat.

Chronium proved the point on contact. Its universe lives in `universe/` (singular), and against that layout the hooks did not fail — they *passed*. The pre-commit hook filtered staged paths through `grep -E '^universes/'`, matched nothing, found no universes to check, and exited green. The editor hook searched the edited file's path for a component named `universes`, found none, and returned without validating. An author could work for an hour, commit clean, and have been checked by nothing. **A validator that silently checks nothing is worse than no validator, because it is trusted.**

### Added
- **`universes_root` in `.story-complete.toml`** — a spec repo declares where its universes live; the engine adapts to the repo rather than the reverse. Relative to the config file, may be nested (`spec/universes`), found by walking up from the working directory. The default remains `universes/`, so the common case stays zero-config. Parsed with `tomllib` — stdlib at Python ≥3.11, which `pyproject.toml` already requires, so the local tier keeps its "nothing beyond PyYAML" property
- **`nsm-context root`** — prints the resolved universe root, or exits 1 with the reason. This is the hooks' single source of truth: they no longer keep private copies of the convention, they *ask*, which is what makes it impossible for the CLI and the hooks to disagree about what they are governing
- `docs/BUSINESS-RULES.md` — **BR-G12** (governance, machine-enforced)
- `tests/test_universes_root_config.py` — 16 tests. The rule under test is the *failure mode*, not the config: a declared root that is missing, is a file, is absolute, escapes the repo, or sits in a malformed config must **raise**, never fall back. The nastiest case has its own test — `universes/` exists, the repo declared `universe/` and typo'd it, and falling back would validate a directory the author never named and call it success
- `universes/story-complete/objects/object.nsm-validator.md` v1.6 — self-model currency: the `universe-root-resolved` outcome and the resolution order

### Changed
- `nsm/_common.py` — `resolve_universes_dir()` takes the config into account, and gains a `start` parameter so resolution is testable rather than implicitly bound to the process working directory. **Precedence changed:** `universes/` under the working directory now outranks `universes/` beside the engine. When the engine is pip-installed the latter is site-packages and never matched anyway; the order only decides the case where the two differ, and there the repo in front of you is the answer you meant. (Previously, running the engine's `validate.py` by absolute path from another repo would silently validate *Story Complete's* universes.)
- `nsm/validate.py`, `tools/nsm_context.py` — a misconfigured root is held, not raised at import, so it surfaces as a one-line error from the command the author actually ran rather than an import-time traceback. `nsm-validate` exits **2** on a root that cannot be resolved, distinct from **1** for a universe that fails validation
- `nsm/_cli.py` — refuses to proceed on an unresolvable root. `--path` bypasses resolution entirely, so an explicit path still works in a repo whose config is broken
- `templates/spec-repo/pre-commit`, `.claude/hooks/validate_node.py` (and the engine's own copy) — both now resolve through the engine. The editor hook reaches it via the vendored `tools/nsm_context.py` when present and the installed console script otherwise, mirroring how it already chooses a validator, so it works in the engine's own repo without the package installed
- `templates/spec-repo/README.md` — documents the config, and states plainly that a declared-but-absent root is a hard failure

### Note
Only the **anchor** is configurable. Beneath the root the layout is fixed: one directory per universe, each containing `characters/`, `locations/`, `objects/`, `scenes/`, `stories/`, `rules/`. The folder structure is the ontology (`CLAUDE.md`), and an ontology that each repo may rename is not one. This was a deliberate boundary, not an oversight.

---

## [v0.1.0 — first packaged engine release] — 2026-07-14

The first release a spec repository can pin to. Everything below this line already existed in the repo; what is new is that it is now installable as an immutable artifact, at a name that cannot change under a consumer's feet.

**Engine 0.1.0 · Schema 1.10.**

### What pinning to v0.1.0 gets you
- `nsm-validate`, `nsm-context`, `nsm-serialize` — installed from the wheel attached to this release
- Pass 1 (schema conformance), Pass 2 (reference resolution), Pass 3 (semantic graph: satisfiability, reachability, coverage, INVEST, SPIDR, cross-story coherence), Pass 4 (universe fixture assertions)
- Pass 1–3 require the stdlib and PyYAML only — no Docker, no service, no network
- `action.yml` as the in-runner merge gate; universe content is never transmitted anywhere
- 94 regression fixtures and 284 unit tests, green at this tag

### Upgrade path
None — this is the baseline. There is no prior release to upgrade from, so no check is "new" relative to a version a consumer could already be running, and nothing here can turn a green build red. Subsequent releases state their MAJOR/MINOR/PATCH impact against this one, per [VERSIONING.md](VERSIONING.md).

### Note
The repo is private, so the merge-gate action needs a token with read access to this repository's releases — the consuming repo's default `GITHUB_TOKEN` cannot read another private repo's release assets. See the `token` input on `action.yml`.

---

## [Gate drift detection (Goal #13, Priority 4)] — 2026-07-11

The INVEST and SPIDR gates existed twice — as specs (`meta.invest-gate.yaml`, `meta.spidr-gate.yaml`) and as code (`_pass3_invest.py`, `_pass3_spidr.py`) — with nothing checking that the two agreed. They have already disagreed once: the May 2026 taxonomy incident left three files inconsistent for weeks with no automated detection. A rule documented but not enforced is worse than one that does not exist, because authors trust it; a rule enforced but not documented is worse still, because it fails a build for a reason nobody can look up.

The gates now share one identity, and divergence fails CI.

### Added
- `Issue.rule_id` (`nsm/_node_io.py`) — the rule an issue instantiates, as declared in the meta files (e.g. `invest.v-no-happy-path`). This is the join between an emitted issue and the spec that defines it, and it is what makes drift catchable. Optional, defaulting to empty, so checks that carry no id yet are unaffected
- `_get_gate_rules()` and `gate_severity()` (`nsm/_common.py`) — load the `pass_3_rules` blocks from the gate specs. The pass modules now *read* their severities from the meta file rather than restating them as Python literals. `GATE_OVERRIDE_KEYS` records the three INVEST rules a genre profile may override, and which `check_override_keys` entry does it
- `tests/test_gate_drift.py` — 10 tests (BR-G11). Four classes of divergence now fail the build: a rule **declared but never emitted** (documented, unenforced); **emitted but not declared** (enforced, undocumented); **declared but exercised by no fixture** (untested, so free to silently stop working); and a spec whose **prose block contradicts its own `pass_3_rules` list**. Each was verified by deliberately introducing the drift and confirming the suite fails
- `rule_id` in `--format json` issue output — emitted when the check declares one, so a consumer can look the rule up. This is also the field closed-loop regeneration (Goal #14) will key on

### Changed
- `nsm/_pass3_invest.py`, `nsm/_pass3_spidr.py` — all 13 Pass 3 gate checks stamp their `rule_id` and take severity from the gate spec
- `nsm/_pass3.py` — the base severities passed to `_apply_genre_override` for the three overridable INVEST rules come from the gate spec rather than hardcoded literals. Genre profiles still override; the *default* they override is no longer a second statement of the rule
- `docs/BUSINESS-RULES.md` — BR-G11 (governance, machine-enforced)
- `universes/story-complete/objects/object.nsm-validator.md` v1.5 — self-model currency: declares the `gate-drift-detected` outcome and the three-way agreement the check enforces

### Note
The gate specs state each rule twice — once in the human-facing per-criterion/per-dimension prose, once in the machine-facing `pass_3_rules` list the validator reads. Only the second was ever loaded, so the two could contradict each other inside a single file with nothing to notice. They agree today; `test_prose_blocks_and_pass_3_rules_agree` now keeps them that way. Rules deliberately marked `severity: none` (Pass 4 only, or no structural proxy) are asserted to be *absent* from `pass_3_rules`.

---

## [In-runner merge gate (Goal #10 internal variant, Priority 3)] — 2026-07-11

The enforcement layer. Local hooks are prevention, and prevention is bypassable — `--no-verify` skips a pre-commit hook, and an edit made in a tool with no hooks never meets one. The merge gate runs on infrastructure the author does not control, which makes it the layer nobody can route around. An unresolved `contradicts` edge is now structurally unmergeable rather than merely discouraged.

Validation runs **in the runner**: the engine is installed as a package and executed against the checked-out spec repo. No hosted service, no API key, and no universe content transmitted anywhere.

### Added
- `action.yml` — composite GitHub Action. Checks out, installs the engine at a pinned version, runs `nsm-validate`, and reports a status check. `engine-version` is a required input with no default: a default is an invitation to leave it unpinned, and an unpinned engine lets a node validate clean on an author's machine and fail at the gate with no way to tell which run is correct. Inherits the validator's exit semantics — blocking findings fail the check, warnings do not, because a warn is a question and CI is the wrong place to force an answer to one
- `.github/workflows/release.yml` — builds the engine wheel and attaches it to the GitHub Release for the tag. Gates on the full corpus first, and refuses to publish when the tag and the `pyproject.toml` version disagree
- `templates/spec-repo/.github/workflows/validate.yml` — the workflow a spec repo copies, plus branch-protection instructions in the template README. The workflow alone only *reports*; marking the check required is what stops the merge, and a repo that copies the workflow without ticking that box has a red X anyone can click past
- `tests/test_packaging.py` — 5 further tests on the gate contract: the action must require a pinned version, must validate in-runner, must install a wheel rather than a git ref, must run on pull requests, and the template's pin must not drift from the packaged version

### Changed
- `docs/VERSIONING.md` — releases are wheels, not tags. CI installs the published artifact rather than `pip install git+...@tag`. The speed argument is secondary (pip does not cache VCS builds, so a git install rebuilds the engine every run, and a wheel is what makes `setup-python`'s pip cache useful at all). The durability argument is the real one: **a git tag is mutable**, and a moved tag would silently install different validator logic under a name that promises it has not changed — destroying the guarantee that an author's machine and the merge gate execute identical code. A release asset is immutable
- `docs/BUSINESS-RULES.md` — BR-G4 now records where contradiction-blocking is actually enforced: BR-I5 is the blocking finding, the action's status check fails on it, and branch protection is what converts that into an unmergeable PR
- `universes/story-complete/objects/object.nsm-validator.md` v1.4 — self-model currency: declares the `merge-gate-enforced` outcome and the enforcement reasoning

---

## [Engine packaging — installable validator (Goal #15, Priority 2)] — 2026-07-11

Turns the validator from a thing that only runs inside this repository into a package a spec repository can depend on at a pinned version. Unblocks Priority 3 (the in-runner GitHub Action merge gate), which needs a pinned tag to install.

### Added
- `pyproject.toml` — the engine as an installable package. Three console entrypoints: `nsm-validate`, `nsm-context`, `nsm-serialize`. Base dependency is PyYAML alone — the local tier must install and run with no Docker, no service, and no network, so the MCP server's dependencies are an optional `[mcp]` extra a validating spec repo never installs. Meta files and regression fixtures ship as package data: the validator reads its rules from the meta files at run time, so an install without them is not a working validator
- `nsm/_common.py` — `resolve_universes_dir()`: `universes/` beside the engine when running from a clone, falling back to the working directory when the engine is installed in site-packages and the universes belong to the repo the author is standing in. Both resolve identically in-repo
- `docs/VERSIONING.md` — semver policy on the engine tag, keyed to *validator behaviour as observed by a spec repo* (a check that newly fails a previously-valid universe is a MAJOR, regardless of intent); schema-compatibility table; upgrade path; release checklist
- `templates/spec-repo/` — what a spec repo copies: the generalized PostToolUse hook, a pre-commit hook (catching the edits Claude Code never sees — hand edits, merges, bulk replacements), and a README covering install, layout, and hook registration
- `tests/test_packaging.py` — 8 tests guarding the three things that silently break an installed engine: universe resolution, console entrypoints actually importing, and the spec-repo hook template drifting from the hook it was copied from
- `.github/workflows/validate.yml` — packaging smoke test: clean venv, install, run the console scripts from a spec repo containing a universe and no engine

### Changed
- `.claude/hooks/validate_node.py` — locates the repo root by `universes/` rather than by `nsm/validate.py` (which exists only in the engine's own repo, so the hook silently did nothing in a spec repo), and runs a vendored engine when present, else the installed `nsm-validate`. When no engine is found it now says so: a silent no-op means an author edits nodes for an hour believing they are being validated
- `tools/serialize.py`, `tools/nsm_context.py`, `tools/mcp_server.py` — universes directory via `resolve_universes_dir()`

### Fixed
- `nsm/validate.py` — a fixture declaring a `universe_path` that does not resolve fell back to scanning whatever `universes/` was in the working directory, with no tag filter to identify the intended nodes. Under an installed engine this validated a *different universe* against the fixture's expectations and reported a pass or fail that meant nothing. The fallback is now taken only when a `tag_filter` identifies the nodes; otherwise the fixture reports `SKIP` rather than guessing. `_run_fixture` returns a three-state status (`pass` / `fail` / `skip`) and `--test` reports skips. In-repo behaviour is unchanged (94/94); an installed engine reports 91/91 with the three golden fixtures skipped, since they assert against this repo's reference universes, which are content rather than engine and are not shipped

---

## [Authoring instructions kit — internal deployment track (Goal #15, Priority 1)] — 2026-07-11

The prevention layer of the internal-team deployment track: everything a spec-repo author reads before writing a node. Closes Priority 1 of the Active Priority Stack; unblocked by the `coverage_role` schema prerequisite (v1.10) shipped 2026-07-10.

### Added
- `templates/spec-repo-CLAUDE.md` — the authoring-side sibling of `templates/CLAUDE.md` (which governs *implementation* projects). Read-order protocol, per-node-type frontmatter skeletons, connection-semantics table, the three graph disciplines (satisfiable preconditions, flatness over branching, rules govern objects), naming conventions, and severity interpretation (block / warn / inform)
- `templates/cowork-project-instructions.md` — the same model packaged for Claude Cowork: PM-facing, prose-only, no frontmatter exposure. Specifies elicitation questions, what the agent should push back on (branching, contradictions, technology names, aspirational rules), and the rule that the agent owns the structure so the PM never reads JSON or validator output
- `tools/nsm_context.py guide` — new subcommand generating `docs/AUTHORING-GUIDE.generated.md` from `meta.schema.yaml`, `meta.connection-types.yaml`, and `meta.story-taxonomy.yaml`: every node type's Pass 1 blocking/warning/optional fields, every enum's allowed values, connection semantics with their integrity obligations, story and scene taxonomy, coverage roles, and the integrity rules grouped by severity. Render is deterministic (no timestamps) by design — that is what makes the drift check a usable gate
- `tools/nsm_context.py guide --check` — drift check: regenerates and compares against the committed guide, exiting non-zero when stale
- `docs/AUTHORING-GUIDE.generated.md` — the generated guide (schema v1.10), committed so spec-repo authors can read it without running the engine
- `tests/test_authoring_guide.py` — 7-test drift fixture (BR-G10): guide is committed, matches a fresh render, renders deterministically, declares the current schema version, and covers every node type, connection type, and enum value
- `.github/workflows/validate.yml` — authoring guide drift check step (BR-G10)
- `docs/runbooks/AUTHORING-RUNBOOK.md` — one page: scope the read, establish satisfiable world state, author (the five scene questions), validate, pre-PR gate; plus a table of common validator failures and what each actually means
- `docs/runbooks/CONTRADICTION-RESOLUTION.md` — one page: the four legitimate resolutions (one is wrong / they are gated by an undeclared condition / they are the same scene twice / the product must choose and hasn't), the one illegitimate one (deleting the edge), the procedure, and the BR-I18 implicit-contradiction signal one step upstream
- `docs/BUSINESS-RULES.md` — BR-G10 (governance, machine-enforced): the generated authoring guide must be current with the schema

### Changed
- `tools/nsm_context.py` — the schema quick reference in the context export is now derived from `meta.schema.yaml` at run time (`_schema_ref()`, reading `pass1_required` + `optional_header_fields`) instead of a hardcoded `_SCHEMA_REF` dict that had to be maintained in parallel with the schema. Meta files are the single source of truth; a restatement in code is a drift risk
- `universes/story-complete/objects/object.authoring-context.md` — self-model currency: declares `authoring-guide-generated` and `guide-drift-detected` outcomes, and the distinction between the per-universe context export (gitignored, regenerated per session) and the schema-derived guide (committed, drift-checked)
- `docs/AUTHORING.md` — points to the generated guide as the authoritative field reference; retains format, variable injection, and session patterns as the hand-written companion
- `docs/CONTRIBUTING.md` — schema version change checklist now requires regenerating the authoring guide

---

## [coverage_role — INVEST schema compliance (Goal #5)] — 2026-07-10

### Added
- `nsm/meta.schema.yaml` v1.10 — `scene.coverage_role` optional field (string or list; `happy-path | adversarial | edge-case | discovery | decision`) and `enum_values.coverage_role`; documents that the compound `scene_type` convention is deprecated
- `nsm/_pass1.py` — `_p1_check_coverage_role` (BR-S16, block): coverage_role values validated against the schema enum
- `nsm/_common.py` — `_get_coverage_roles()` (effective roles: coverage_role field ∪ legacy semantic scene_type values) and `_get_valid_coverage_roles()` enum loader
- `nsm/meta.genre-profiles.yaml` v1.4 — `happy_path_required` check-override key governing INVEST V severity (parity with `adversarial_scene_required`); wired through `_pass3.py` as `override_happy_path`
- Fixtures: `test.coverage-role-invest` (structural-only scene_type + coverage_role satisfies INVEST V/T — pass), `test.coverage-role-structural-only` (structural labels alone fail INVEST V/T — warn×2), `test.coverage-role-invalid-value` (bad enum value — Pass 1 block)
- `docs/BUSINESS-RULES.md` — BR-S16 row (ACTIVE)

### Changed
- `nsm/_pass3_invest.py` — INVEST V/T detect coverage via `_get_coverage_roles` (coverage_role first, legacy scene_type fallback); issue `field` is now `scenes[*].coverage_role`; V severity genre-overridable; messages instruct `coverage_role:` authoring
- `nsm/_pass3_coverage.py` — BR-I6 object adversarial coverage reads `_get_coverage_roles`; message updated
- `nsm/meta.invest-gate.yaml` v1.1 — V and T check conditions, fields, messages, and pass_3_rules rewritten for coverage_role with documented legacy fallback
- `docs/BUSINESS-RULES.md` — BR-IV2, BR-IV6, BR-I6 conditions updated to coverage_role-first
- `universes/story-complete/rules/rule.invest-gate.md` v1.1 — assertion, mitigation, and V/T prose updated (self-model currency)
- `universes/career-compass` — 12 scenes migrated: semantic values removed from `scene_type`, equivalent `coverage_role` added; 5 terminal semantic-only scenes assigned `scene_type: resolution`. Verified behavior-neutral: identical non-inform issue set before/after migration
- `tools/_slices.py` (ui/gherkin/stakeholder scene keys) and `tools/nsm_context.py` schema quick-reference — emit/document `coverage_role`
- `docs/AUTHORING.md` — `coverage_role` field documented; object-coverage prompt no longer conflates structural types with adversarial coverage; `docs/README.md` INVEST descriptions corrected (V description was also factually wrong: "resolution path")
- 72 fixture `expected.yaml` files: `schema_version` 1.9 → 1.10; 7 fixtures' INVEST V/T warning `field` updated to `scenes[*].coverage_role`

---

## [Internal deployment track — roadmap resequencing] — 2026-07-10

### Added
- `docs/ROADMAP.md` — Goal #15 (Team Enablement — Internal Deployment Track): authoring-instructions layer (spec-repo CLAUDE.md template, Cowork project-instructions template, schema-generated authoring guide with drift fixture), engine packaging (`pyproject.toml` + pinned-tag installs), PostToolUse/pre-commit hook generalization for spec repos, in-runner GitHub Action merge gate, pilot universe program, Cowork connector decision, license-grant prerequisite

### Changed
- `docs/ROADMAP.md` — Active Priority Stack resequenced for the internal-team deployment track (authoring surfaces: Claude Code + Claude Cowork): `coverage_role` (Goal #5) promoted to Priority 1; Marionette Test Suite Validator + closed-loop regeneration promoted to Priority 7 (resolving Goal #14 items 1–2 sequencing); Supabase/Fly.io provisioning made conditional on the Cowork connector decision; Portal (Goal #11) deferred; Product Pass ROI gate (Goal #12) dissolved under company procurement; public presence deferred
- `docs/ROADMAP.md` — Product Direction: documented the three-tier validation topology (local hooks / in-runner PR gate / remote connector); pre-commit hook retirement annotated as SaaS-track-only and reinstated for the internal track

---

## [Chronium draft archived] — 2026-07-06

### Added
- `README.md` — footnote under the Universes table registering `chronium` (product-spec, private) as validated via `--path`/`--path` on `validate.py`/`visualize.py` without living under this repo's `universes/`

### Removed
- `.untracked/chronium/` — stale pre-rebrand draft of the Chronium universe (park/lottery-era vocabulary: `park-administrator`, `lottery-draw`, `reservation-agent`), superseded by the canonical universe actively maintained in the Chronium product repo at `universe/chronium/`. Moved (not deleted) to `C:\Users\marca\Projects\Archive\story-complete\chronium\` — 228 files intact, out of the workspace so `validate.py --path` / `visualize.py --path` can't be pointed at it by mistake.
- `.untracked/chronium.json`, `chronium-frontier.json`, `chronium-radial.html`, `chronium-universe.html`, `chronium-viz.html`, `chronium-visualization.html`, `populate_chronium.py` — scratch exports/visualizations generated from the same stale draft; unreferenced by any tracked doc or content-pipeline piece. Moved alongside it to `C:\Users\marca\Projects\Archive\story-complete\chronium-scratch\`.

---

## [Butterfly Effect path-level derivation — Stage 2] — 2026-06-03

### Added
- `scripts/derive_path_affects.py` (Stage 1) — derivation pipeline that walks the
  Curse of Strahd graph's `world_change → precondition` edges to compute the set of
  downstream scenes affected by each butterfly-effect path; outputs `data/path-affects.json`
- `data/path-scene-map.json` — scenario→path→scene mapping; supports two path-entry
  forms: a plain scene-ID list (Case A, contrasts_with split already in graph) or
  `{"scenes": [...], "outcomes": [...]}` (Case B-split, path-specific outcome filtering)
- `docs/plans/butterfly-effect-path-graph-extension.md` — staged delivery plan + Stage 2 findings appendix
- Path-specific `world_change` outcome IDs (all `outcome_type: state-change`, each cited to scene prose):
  - `scene.festival-of-blazing-sun`: `baron-authority-intact`, `baron-deposed-wachter-rules`
  - `scene.winery-quest-start`: `winery-quest-declined`
  - `scene.doru-fate-resolved`: `doru-slain`, `doru-spared`, `doru-released`

### Changed
- `scripts/derive_path_affects.py` — Stage 2: per-path outcome filtering so Case B-split
  scenes diverge (only the consumers of a path's specific outcome are reached on the first hop)
- `scene.party-imprisoned-in-vallaki` — precondition repointed from `festival-outcome` to
  `baron-authority-intact`; the stockade is the Baron's instrument and is reachable only on the
  Baron-wins path (grounds: scene prose "Leads to party-imprisoned-in-vallaki (if the Baron wins)")

### Findings
- After graph extension, only **8 of 22 paths** derive a non-empty `affects` set. Path-level
  divergence occurs at ~8 decision points; the rest of the graph is intentionally flat per
  **rule #7** (world-state conditions over permutative branching). The plan's ≥20-scenario
  UI-ship gate is therefore **not met from graph prose alone** — the UI does not ship at Stage 2.
  `doru-fate.{slay,spare,release}` correctly derive empty: the scene is a graph leaf, so the
  authored outcome IDs await downstream scenes that gate on them.

---

## [Repository Health — 2026-05-28 findings] — 2026-05-28

### Added
- `nsm/_pass3_node_state.py` — extracted 5 node-state checks from `_pass3_graph.py` (I14–I16, C3–C4); pure extraction, no behaviour change
- `tests/test_pass3_arc.py`, `test_pass3_coverage.py`, `test_pass3_invest.py`, `test_pass3_narrative.py`, `test_pass3_propp.py`, `test_pass3_spidr.py`, `test_pass3_telemetry.py`, `test_pass3_universe_role.py` — 71 unit tests for 8 previously-untested Pass 3 modules
- `tests/test_check_rule_coverage.py` — 15 unit tests for `nsm/check_rule_coverage.py`
- `requirements.lock`, `requirements-dev.lock` — pinned transitive dependencies generated by pip-compile

### Changed
- `nsm/_pass3_graph.py` — reduced from 791 to 665 lines after node-state extraction; import updated
- `nsm/_pass3.py` — imports split across `_pass3_graph` and `_pass3_node_state`
- `.github/workflows/validate.yml` — CI now installs from `requirements-dev.lock`; `pip-audit` runs against `requirements.lock`
- `docs/BUSINESS-RULES.md:121` — removed hardcoded `_pass3_narrative.py` filename; replaced with module-layer reference
- `docs/README.md` — updated `CHANGELOG.md` link (moved from repo root to `docs/`)
- `docs/ARCHITECTURE.md` — added `visualize_radial.py` and `mermaid_graph.py` to tool table

### Fixed
- H1: `tools/visualize_radial.py` and `tools/visualize_radial_template.html` confirmed committed (resolved in `323096f`)
- M3: confirmed no `universes/**/*.json` files tracked on `main`
- L1: `pip-audit` confirmed already wired into CI

---

## [Implementation Project Templates] — 2026-05-28

### Added
- `templates/CLAUDE.md` — Claude Code context file for implementation projects; instructs Claude on graph literacy, node type semantics, connection meanings, task patterns, invariants, and the upstream reporting protocol
- `docs/SETUP.md` — "Starting an Implementation Project" section documenting the `story-spec/` convention

---

## [Goal #0 — Promote all GAP business rules to ACTIVE] — 2026-05-28

### Added
- 13 new Pass 3 validator checks: `_p3_check_character_state_completeness`, `_p3_check_emotional_vocabulary`, `_p3_check_object_adversarial_coverage`, `_p3_check_world_change_on_typed_source`, `_p3_check_story_has_threshold_scene`, `_p3_check_story_has_resolution_scene`, `_p3_check_interlude_at_boundaries`, `_p3_check_condition_satisfiability`, `_p3_check_emotional_arc_has_character_state`, `_p3_check_contrasts_with_shared_elements`, `_p3_check_parallel_follows_from_coexist`, `_p3_check_object_adversarial_coverage`; Pass 1 check `_p1_check_character_gate_id_ref`
- 13 regression fixtures (one per new check); 88 total fixtures, all passing
- `docs/BUSINESS-RULES.md` — full business rule catalog with BR IDs, sources, severities, conditions, fixture references, and status tracking
- BR-ID coverage enforcement: `check_rule_coverage.py` verifies every machine-enforced BR ID is covered by at least one fixture reference
- 6 self-model governance rule nodes in `universes/story-complete/rules/` promoted from `stub` → `active`, with content fixes and scene wiring (`rule.schema-conformance`, `rule.meta-file-authority`, `rule.precondition-satisfiability`, `rule.spidr-gate`, `rule.invest-gate`, `rule.narrative-integrity-framework`)
- `CLAUDE.md § Development Workflow` — explicit 5-step docs-first sequence for all validator capability changes

### Changed
- 15 scene nodes across 4 universes backfilled with compound `scene_type` arrays to satisfy BR-I10/I11 (threshold + resolution required per story)
- 6 Curse of Strahd condition nodes: `satisfied_by` wired to producing scenes to satisfy BR-I13
- `nsm/meta.emotion-vocabulary.yaml` extended with Junto wheel terms; 63 non-standard terms removed from universe scenes
- `_pass3_invest.py` — BR-IV4 now also fires when `world_effects` is completely absent (not just present-but-empty); genre-gated
- `rule.invest-gate` prose updated: removed stale SEV-1 language about INVEST V/T checks being broken (they are now active via compound scene_type arrays)

### Removed
- BR-S12 (`object.exposes` forward subset check) — DEPRECATED; inverse direction enforced by BR-N7 (Genette focalization); forward direction duplicates the guarantee with false-positive risk
- 9 invalid `contrasts_with` connections across story-complete and three-pigs universes (violated BR-C3; fewer than 2 shared elements)

---

## [Phase 4 — API key auth middleware] — 2026-05-26

### Added
- `tools/auth.py` — `validate_key(raw_key)` async function: SHA-256 hashes the key, queries Supabase `api_keys` via PostgREST, checks `expires_at`, caches valid results in-process for 60 s; returns `(valid, reason, record)` where `reason` is `ok | invalid_key | key_expired`
- `tools/mcp_server.py` — `_ApiKeyMiddleware` (Starlette `BaseHTTPMiddleware`): validates `Authorization: Bearer <key>` on every HTTP request; rejects with `{"error": reason, "message": ...}` / 401 if missing or invalid; sets `request.state.key_record` for downstream tier/quota use
- `tools/mcp_server.py` entry point — when `SUPABASE_URL` is set in HTTP mode, builds the Starlette app via `mcp.streamable_http_app()`, attaches the middleware, and runs via uvicorn directly; local/stdio mode is unchanged
- `requirements.txt` — added `httpx>=0.27` (Supabase PostgREST calls), `uvicorn>=0.29` (explicit dep for hosted entry point)

---

## [Phase 4 — fly.toml] — 2026-05-26

### Added
- `fly.toml` — Fly.io deployment configuration: HTTP service on port 8000 (`internal_port = 8000`), `force_https`, auto-stop/auto-start (`auto_stop_machines = 'stop'`, `auto_start_machines = true`, `min_machines_running = 0` for zero idle cost), `shared-cpu-1x` / 256 MB VM, `primary_region = 'yyz'`; `[build]` section targets the existing `Dockerfile`

---

## [Phase 4 — Inline universe content support] — 2026-05-26

### Added
- `tools/mcp_server.py` — `_universe_dir` context manager: accepts either a local universe name or `universe_content: dict[str, str]` (relative path → file content); writes content to a temp directory, yields it for the duration of the tool call, then cleans up; nothing stored server-side
- `validate_universe`, `serialize_universe`, `export_context` MCP tools — all three now accept `universe_content` in addition to `universe` name; this is the stateless model required by the GitHub Action and hosted API; the full universe is sent per call (~300KB for the largest current universe — trivially small for HTTP)

---

## [Strategic pivot — validation service model] — 2026-05-26

### Changed
- `docs/ROADMAP.md` — rewritten to reflect product direction decision: Story Complete is a validation service, not an authoring tool; users author in their existing tools (Claude, Cursor, VS Code); the MCP server is the only external interface

### Removed
- Phase 2 (Obsidian Plugin) — retired; users already have authoring tools
- Phase 4 (Web CMS) — retired; same reason
- Phase 5 (Community Plugin) — retired; same reason
- Authoring Change Set Model (Goal 4b) — retired; scaffold.py and proposal loop are the consuming harness's responsibility
- Pre-commit hook — retired; shipping the validator to user machines conflicts with the server-side moat model
- Platform vs. Product Split decision block — resolved: this repository is the platform; the hosted MCP server is the product

---

## [Phase 3 — Story-scoped authoring protocol] — 2026-05-26

### Added
- `CLAUDE.md` — story-scoped authoring session protocol (Step 1–6 read sequence): for universes with 40+ nodes, Claude reads only story frontmatter in discovery (Step 1), full story node (Step 2), scene frontmatter for story-scope scenes (Step 3), 1-hop upstream `world_change[]` for external precondition sources (Step 4), entity frontmatter for referenced characters/locations/objects (Step 5), and prose on demand only (Step 6); resolves the context-scoped authoring support roadmap item without requiring new tooling

---

## [Phase 3 — Variable resolver complete, milestone coherence, QUS conflict detection] — 2026-05-23

### Added
- `nsm/_pass3_graph.py` — `_p3_check_milestone_forward_coherence()` (check 3.13): for each active scene with milestone M, every typed precondition `{source, outcome}` must source from a scene whose milestone ≤ M or is evergreen; violations emit Pass 3 warn with tag `milestone.forward-coherence`; fires only on milestone-tagged scenes with typed preconditions pointing to later-milestone sources
- `nsm/_pass3_graph.py` — `_p3_check_milestone_boundary_report()` (check 3.14): when a universe has 2+ distinct milestones and a universe node, emits one Pass 3 INFORM per milestone on the universe node; each INFORM reports scene count, world changes available at that boundary, typed preconditions required, and coherence status (`milestone.boundary-report`); silent on universes with 0–1 milestones
- `nsm/_pass3_graph.py` — `_p3_check_qus_conflict_free_candidate()` (check 3.15): when two active scenes declare `world_change[].sets` with the same world-state key but conflicting values and no `contradicts` edge between them, emits Pass 3 warn; fires only on universes that use the `sets` field; silent on all others (`qus.conflict-free-candidate`)
- `nsm/meta.schema.yaml` — schema v1.6: added `world_change[].sets` optional dict field to scene nodes; maps kebab-case world-state key to value; used by the QUS conflict-free candidate check; added integrity rules `milestone_forward_coherence` and `qus_conflict_free_candidate`; changelog entry A6–A8
- `nsm/test/test.milestone-forward-coherence/` — regression fixture: scene.consumer-scene (milestone v1.0) has typed precondition sourcing from scene.source-scene (milestone v1.1); forward-coherence warn fires; boundary-report INFORMs fire on universe node
- `nsm/test/test.qus-conflict-candidate/` — regression fixture: two scenes set world-state key `profile-status` to conflicting values (`complete` vs `incomplete`) with no `contradicts` edge; QUS conflict warn fires on scene.set-complete (lexically first)

### Changed
- `nsm/_pass3.py` — imports and calls three new checks: `_p3_check_milestone_forward_coherence`, `_p3_check_milestone_boundary_report`, `_p3_check_qus_conflict_free_candidate`
- `nsm/_common.py` imports `_milestone_le` and `_milestone_parts` now also used by `_pass3_graph.py`
- `nsm/test/README.md` — added `test.milestone-forward-coherence` and `test.qus-conflict-candidate` to fixture index
- 53 existing regression fixtures updated from `schema_version: "1.5"` to `"1.6"`

### Notes
- Variable resolver (`_check_variable_injection` in `_common.py`) was previously implemented; roadmap item confirmed complete
- Pass 3.5 (semi-deterministic LLM prose satisfiability) deferred from this phase — deterministic checks only going forward

---

## [Phase 3 — Genre-aware pass execution: --genre-report, --perspective, scoped_overlay] — 2026-05-23

### Added
- `nsm/validate.py` — `--genre-report` CLI flag: emits a table of every `check_override_keys` entry with its registry default, genre profile override, and effective severity before the pass results; JSON mode adds a `genre_report` array per universe entry; requires `--universe` or `--path`
- `nsm/validate.py` — `--perspective <tag>` CLI flag: when the target universe declares `scoped_overlay: true`, filters the node set to those tagged with `<tag>` plus the universe node before any pass runs; emits a stderr warning and skips filtering if `scoped_overlay` is not declared
- `nsm/validate.py` — `_check_perspective_compat()`: pre-validation check that warns when `--perspective` is used on a universe without `scoped_overlay: true`
- `nsm/validate.py` — `_genre_report_rows()`, `_print_genre_report()`, `_genre_report_json()`: build and emit the genre report in text and JSON formats
- `nsm/validate.py` — `perspective` parameter on `validate_universe()`: applies tag-based node filtering when `scoped_overlay: true` and perspective is set; filters after universe node resolution so the universe node is always retained
- `nsm/meta.schema.yaml` — `universe.scoped_overlay` optional boolean field: declares that the universe supports `--perspective` filtering; no Pass 1 enforcement (optional field); documented with example
- `nsm/_common.py` — `_load_check_override_keys()`: loads the `check_override_keys` registry from `meta.genre-profiles.yaml` for use in genre report generation
- `nsm/test/test.scoped-overlay-perspective/` — regression fixture: game-campaign universe with `scoped_overlay: true`; `character.dm-boss` tagged `dm-only` has no scene; without filtering produces Pass 3 warn; with `perspective: player` the dm-boss node is excluded and Pass 3 passes
- `universes/story-complete/objects/object.nsm-validator.md` — self-model update: added "Genre-Aware Pass Execution" section documenting the genre profile override system, `--genre-report`, and `--perspective`/`scoped_overlay` behavior

### Changed
- `nsm/validate.py` — `_format_json()` now accepts `genre_report: bool` parameter; when true, adds `genre_report` array to each universe's JSON output
- `nsm/validate.py` — `_run_fixture()` now reads `perspective` from `expected.yaml` and passes it to `validate_universe()`; enables fixture-level testing of perspective filtering
- `nsm/validate.py` — `validate_universe()` result dict extended with `genre_overrides` and `scoped_overlay` keys
- `universes/story-complete/objects/object.nsm-validator.md` — version bumped to 1.1

---

## [Phase 3 — Pass 2 depth flag, decision_log check, spec root-cause traversal] — 2026-05-22

### Added
- `nsm/validate.py` — `--depth {1,2,3}` CLI flag: at depth 2, Pass 2 failure messages include which nodes reference the failing node; at depth 3, a second-hop referencing chain is appended
- `nsm/_pass2.py` — `_build_reverse_ref_map()` and `_augment_issues_with_depth()`: build a reverse reference index and use it to append referencing-chain context to Pass 2 block issues when `--depth >= 2`
- `nsm/_pass3_graph.py` — `_p3_check_decision_log_missing()` (check 3.11): stories with scope-narrowing `follows_from` connections but no `decision_log` entry surface as Pass 3 inform (`scope-narrowing.undocumented`)
- `nsm/_pass3_graph.py` — `_p3_check_spec_root_cause()` (check 3.12): when an `eval_result` node declares `result: fail`, traces the scene's `follows_from` chain backwards and surfaces the spec causal path as Pass 3 inform (`spec.root-cause`)
- `nsm/meta.reasoning-modules.yaml` — `module.spec-root-cause` registered in `planned_modules`: on-demand LLM root cause analysis for prose-described defects; complements the deterministic Pass 3 traversal for unstructured defect descriptions
- `nsm/test/test.decision-log-missing/` — regression fixture: story with `follows_from` and no `decision_log`; decision_log inform fires
- `nsm/test/test.spec-root-cause-chain/` — regression fixture: `eval_result` with `result: fail` on a scene with a `follows_from` ancestor; spec root-cause inform fires with the chain

### Changed
- Six existing regression fixtures updated to declare the new `decision_log` inform: `test.cross-story-closed-entry`, `test.golden-issue-triage`, `test.golden-requirements-conflict`, `test.golden-story-complete`, `test.invest-i-dependent`, `test.propp-sequence-violation`
- `nsm/test/README.md` — added `test.decision-log-missing` and `test.spec-root-cause-chain` to the fixture index

---

## [Universe completeness pass — all universes] — 2026-05-22

### Added
- `universes/career-compass/scenes/scene.account-discovery.md` — threshold scene: character encounters Career Compass and decides to create an account
- `universes/career-compass/scenes/scene.registration.md` — promoted from stub; standard scene: minimum-friction email + password registration
- `universes/career-compass/scenes/scene.email-verification.md` — promoted from stub; standard scene: identity confirmation via email link
- `universes/career-compass/scenes/scene.initial-landing.md` — promoted from stub; happy-path scene: character routed directly to profile-setup post-verification
- `universes/career-compass/scenes/scene.application-action.md` — happy-path scene: character follows a saved result to an external job application
- `universes/career-compass/scenes/scene.return-visit-search.md` — happy-path scene: returning character runs a follow-up job search against an existing profile
- `universes/career-compass/scenes/scene.career-path-discovery.md` — happy-path scene: character discovers adjacent career paths from match explanation signals
- `universes/career-compass/scenes/scene.registration-abandoned.md` — adversarial scene: registration abandoned due to form friction; contrasts_with scene.registration
- `universes/career-compass/scenes/scene.application-link-broken.md` — adversarial scene: saved result link is stale or broken; contrasts_with scene.application-action
- `universes/career-compass/scenes/scene.generic-explanation.md` — adversarial scene: match explanation returns generic rather than specific evidence; contrasts_with scene.match-explanation-review
- `universes/career-compass/scenes/scene.return-visit-stale-results.md` — adversarial scene: return visit produces identical cached results; contrasts_with scene.return-visit-search
- `universes/three-pigs/README.md` — Phase 1 gate item: canonical source, node counts, regression contract
- `universes/story-complete/README.md` — Phase 1 gate item: self-model contract, story graph, three-surface coverage

### Changed
- `universes/career-compass/stories/story.account-creation.md` — promoted from stub to draft; added `story_type: onboarding`
- `universes/career-compass/stories/story.sparse-profile-journey.md` — promoted from stub to draft; wired existing scenes (minimal-profile-submission, sparse-profile-first-match, profile-improvement-prompt); added story_type, entry_conditions, world_effects, emotional_arc
- `universes/career-compass/stories/story.skills-gap-exploration.md` — promoted from stub to draft; wired existing scenes; added story_type, entry_conditions, world_effects, emotional_arc
- `universes/career-compass/stories/story.applying-to-a-match.md` — promoted from stub to draft; wired scenes; added story_type, entry_conditions, world_effects, emotional_arc
- `universes/career-compass/stories/story.return-visit-job-search.md` — promoted from stub to draft; added story_type, entry_conditions, world_effects, emotional_arc
- `universes/career-compass/stories/story.career-path-exploration.md` — promoted from stub to draft; added story_type, entry_conditions, world_effects, emotional_arc
- `universes/career-compass/scenes/scene.match-explanation-review.md` — scene_type "standard" → "happy-path"; added contrasts_with scene.generic-explanation
- `universes/career-compass/scenes/scene.profile-improvement-prompt.md` — scene_type "standard" → "happy-path"; added world_change with outcome_type "explanation" (resolves signal-reaction-symmetry for story.sparse-profile-journey)
- `universes/career-compass/rules/rule.data-privacy.md` — added actant_roles for all new stories that exercise the rule
- `universes/career-compass/rules/rule.response-latency.md` — added actant_roles for all new stories that exercise the rule
- `universes/career-compass/README.md` — updated to reflect Phase 3 status, new node counts, promoted story graph, updated file structure
- `universes/plausible/scenes/scene.reading-the-dashboard.md` — scene_type "resolution" → "happy-path" (resolves INVEST V for story.first-week-with-plausible)
- `universes/plausible/scenes/scene.unexplained-spike.md` — scene_type "standard" → "adversarial" (resolves INVEST T for story.first-week-with-plausible)
- `docs/ROADMAP.md` — removed resolved deferred stub items; added requirements-conflict contradiction items requiring design decision

---

## [Phase 3 — DEEP arc health checks] — 2026-05-21

### Added
- `nsm/_pass3_arc.py` — three new Pass 3 arc health checks: `deep.d-stub-at-top` (warn when first 2 arc stories are stubs), `deep.e-unestimateable-arc` (warn when every story in an arc lacks `world_effects`), `deep.p-no-ordering` (warn when no `follows_from` ordering exists between constituent stories)
- `nsm/test/test.deep-d-stub-at-top/` — regression fixture: arc with 2 stub stories at positions 0–1; also fires `deep.p-no-ordering`
- `nsm/test/test.deep-e-unestimateable-arc/` — regression fixture: arc whose stories all lack `world_effects`; also fires `deep.p-no-ordering`
- `nsm/test/test.deep-p-no-ordering/` — regression fixture: arc with active, scoped stories but no inter-arc `follows_from` — isolated single warning

### Changed
- `nsm/_pass3.py` — wired in `_pass3_arc` module; added `arcs` partition to `run_pass3`; updated module docstring

---

## [Phase 3 — nsm-context export] — 2026-05-22

### Added
- `tools/nsm_context.py` — `nsm-context export` command; produces a structured authoring context package sized for LLM system prompt injection; four sections: (1) Character State Continuity — last known entry/exit emotional state per character across all authored scenes in story-chain order, (2) Satisfiable World State — all `world_change` outcomes and object `outcomes` available as typed precondition sources, (3) Graph Gaps — stub nodes referenced by active nodes, scenes without `world_change`, prose preconditions (formalization candidates), isolated stories, scenes not in any story, (4) Schema Quick Reference — required and key optional fields per node type; flags: `--universe`, `--path`, `--output`, `--format md|json`

### Removed
- `--frontier` flag removed from `tools/serialize.py` (implemented in PR #79; now recorded here for completeness)

---

## [Architecture decision — authoring context model] — 2026-05-21

### Changed
- `--frontier` flag on `serialize.py` retired from roadmap — the flag encodes a linear append-to-leaf authoring assumption that does not match graph editing in practice; nodes are inserted anywhere (backfill, bridging condition, missing character, branching story, retrofitted rule); protection against unresolvable references is already provided by Pass 2; frontier selection will be a CMS-native concern, not a serializer concern

### Added
- `nsm-context export` replaces `--frontier` as the authoring support primitive — a purpose-built context package for coding agents, containing: character state continuity map, satisfiable world state map, graph gap analysis (five gap types: missing nodes, unsatisfied precondition chains, implied-but-undeclared rules, bridging condition candidates, branching story positions), and inline schema constraints; sized for system prompt injection

---

## [Phase 3 — Instrumentation registry, telemetry checks, pip-audit, pytest] — 2026-05-21

### Added
- `nsm/meta.instrumentation-registry.yaml` — event registry for the Career Compass universe; 10 registered events covering account, profile, search, match, and result lifecycle
- `nsm/_pass3_telemetry.py` — 4 new Pass 3 checks: T1 `telemetry.unregistered-event` (warn), T2 `telemetry.success-criteria-unregistered` (warn), T3 `telemetry.unobservable-outcome` (warn — blocking outcome with no telemetry binding), T4 `telemetry.coverage-report` (inform — universe-level summary)
- `nsm/test/test.telemetry-unregistered-event/` — regression fixture validating T1
- `nsm/test/test.telemetry-unobservable-outcome/` — regression fixture validating T3/T4
- `tests/test_node_io.py` — 13 pytest unit tests for `nsm/_node_io.py` (`parse_node`, `load_nodes`, `Issue`)
- `tests/test_common.py` — 39 pytest unit tests for `nsm/_common.py` (field helpers, milestone logic, genre overrides)
- `tests/conftest.py` — sys.path configuration for pytest

### Changed
- `nsm/_pass3.py` — wired in `_p3_check_telemetry`; updated module docstring
- `nsm/_common.py` — added `_load_instrumentation_registry()` helper with caching
- `universes/career-compass/scenes/scene.profile-completion.md` — added structured `expected_outcomes` array with `profile.completed` telemetry binding
- `universes/career-compass/scenes/scene.first-match-encounter.md` — added structured `expected_outcomes` array with `match.first-viewed` telemetry binding
- `universes/career-compass/stories/story.job-search-journey.md` — added `success_criteria` with `profile.completed` and `match.first-viewed` telemetry bindings
- `.github/workflows/validate.yml` — added `pip-audit -r tools/requirements.txt` supply-chain audit step
- `tools/requirements.txt` — added `pytest>=8.0`

---

## [Phase 3 — serialize.py, CI/CD, and --format flag] — 2026-05-21

### Added
- `tools/serialize.py` — AI-ready universe serializer; converts a validated universe to `{universe}.json`; flags: `--resolve-templates` (resolve `{{scope.field}}` variables), `--compact` (compact JSON), `--format jsonl` (JSONL output), `--slice <type>` (architecture / ui / gherkin / stakeholder context-optimized subsets), `--frontier` (stub nodes with non-stub dependencies only), `--path` (explicit universe path), `--output` (custom output file), `--list` (list available universes)
- GitHub Actions workflow (`.github/workflows/validate.yml`) — runs all validation passes on PR and push; fails on any Pass 2/3 blocking violation; uploads structured validation report JSON as build artifact
- `--format json` flag on `validate.py` — machine-readable JSON output containing universe summary and per-issue detail; `--format text` (default) retains colored console output

---

## [Repository Health — Goal 8, Part 2] — 2026-05-20

### Added
- `scene.doru-fate-resolved` — resolution scene for `story.village-of-barovia-darkness`: Doru's fate decided, Donavich's arc closed, party departs for Tser Pool
- `scene.argynvost-beacon-lit` — resolution scene for `story.argynvostholt`: skull restored to mausoleum (Q16), beacon ignites at Q53, all revenants lay to rest
- `scene.vallaki-political-resolution` — resolution scene for `story.vallaki-politics`: party commits to a political stance; faction anchor established for the festival arc
- `scene.van-richten-knowledge-shared` — resolution scene for `story.van-richten-unmasked`: full intelligence briefing on Strahd delivered; van Richten relocates to his tower
- `scene.abbot-bargain-concluded` — resolution scene for `story.krezk-and-the-abbey`: party accepts or refuses the Abbot's bridal-gown bargain; Krezk visit complete
- `scene.children-rescued` — resolution scene for `story.werewolf-den`: captive children freed from area Z7; Kiril threat resolved; Zuleika's cooperation honored

### Changed
- 6 story files updated to include their new resolution scene in `scenes[]`: `story.village-of-barovia-darkness`, `story.argynvostholt`, `story.vallaki-politics`, `story.van-richten-unmasked`, `story.krezk-and-the-abbey`, `story.werewolf-den`
- ROADMAP.md Goal 8 "This quarter" reduced to only the remaining 5 stub objects — all 6 incomplete-story INVEST V items resolved

---

## [Repository Health — Goal 8] — 2026-05-20

### Added
- `README.md` at project root — landing page with quick-start commands and links to `docs/`
- `universes/requirements-conflict/README.md` — Phase 3 complete documentation: purpose, scene graph, intentional `contradicts` pair inventory, `scene_type` two-label convention table, and validator-developer callout for `contradicts_unresolved: warning` under the `contract` genre
- `universes/issue-triage/README.md` — Phase 3 complete documentation: purpose, scene graph, branching outcome table, `scene_type` convention table, mutual exclusion note, and validator-developer callout for `branching_outcomes_required: blocking` under the `maintenance-service` genre
- `universes/career-compass/README.md` — Phase 2 in-progress documentation: character overview, story graph, anchor scene status table, key invariants, and open health-backlog items
- `universes/plausible/README.md` — Phase 3 complete documentation: scene graph, privacy trade-off design note, emotional arc table, known accepted INVEST warnings, and invariants
- `invest_i_check` genre override key in `meta.genre-profiles.yaml` — governs INVEST I severity per genre; set to `suppressed` for `serialized-drama` (prerequisite chains are intentional design)
- `happy-path` dual scene_type label backfilled on 13 Curse of Strahd scenes (amber-temple-escape, arabelle-found, departure-to-vallaki, strahd-defeated, bones-returned-to-church, artifacts-assembled, death-house-escape, festival-of-blazing-sun, ezmerelda-joins, morgantha-confrontation, baba-lysaga-confrontation, interpreting-the-reading, winery-cleared) — clears INVEST V warnings for 13 of 19 affected stories

### Changed
- `universes/issue-triage/README.md` replaced stale Phase 1 / all-stubs snapshot with accurate Phase 3 complete state; all 16 nodes are active
- `meta.genre-profiles.yaml` bumped to v1.3; `serialized-drama` profile now declares `invest_i_check: suppressed`
- `_pass3_invest.py` INVEST I check now respects genre override (mirrors the existing INVEST T pattern)
- `_pass3.py` wires `invest_i_check` override through to `_p3_check_invest`

---

## [Phase 3 — Validation Pipeline] — 2026-05-17

### Added
- **53-fixture regression corpus** covering Passes 1, 2, 3, and Pass 4 — all deterministic; run with `python nsm/validate.py --test`
- **B3b** `propp.location-transition-violation` (Pass 3, warn) — fires when a story's scene sequence visits a location with a lower Proppian spine ordinal than the preceding spine-annotated location; narrative genres (game-campaign, serialized-drama, episodic-comedy) only
- **B3c** `propp.acquisition-outcome-required` (Pass 3, warn) — fires when a core-journey story contains no scene with `outcome_type: signal` in its `world_change`; product-spec genre only
- **B3** `propp.sequence-violation` (Pass 3, block) — fires when a `follows_from` predecessor story has a higher Proppian spine ordinal
- **B1** `greimas.undeclared-actant-role` (Pass 3, warn) — rule referenced by a story not declared in the rule's `actant_roles`
- **B2** `greimas.opponent-without-mitigation` (Pass 3, warn) — rule plays Opponent with no `mitigation` field
- **B4** `cov.signal-reaction-symmetry` (Pass 3, warn) — story emits a `signal` outcome with no paired `explanation` outcome
- **B5** `genette.focalization-violation` (Pass 3, warn) — scene precondition references an object outcome absent from `exposes`
- **Pass 4** universe fixture assertion runner: `all_reference`, `field_unique`, `field_ordered`, `outcome_exists`, `outcome_absent`, `mutual_exclusion`, `complete_cluster`
- **Cross-story coherence** checks for `continuous` universes: closed entry conditions, unreachable entry conditions; suppressed for `episodic` genres
- **INVEST gate** (Pass 3): I, V, E, S, T criteria as structural checks
- **SPIDR gate** (Pass 3): P, I, D, R dimension proxies; 1-dim=inform, 2-dim=warn, 3+-dim=block
- **Genre profile system** with six registered profiles and `check_overrides` per profile
- **`--as-of <milestone>`** flag: simulate world state at a milestone boundary
- **Schema v1.4** field additions: `actant_roles` (rule), `spine_function` (location, story type), `outcome_type` (world_change entry), `exposes` (object)
- Proppian spine vocabulary in `meta.story-taxonomy.yaml`: five functions with ordinals and product analogies
- Emotion vocabulary `meta.emotion-vocabulary.yaml`: Junto Institute 3-level wheel

### Changed
- Validator (`nsm/validate.py`) refactored: split into `_node_io.py`, `_common.py`, `_pass1.py`, `_pass2.py`, `_pass3.py`, `_pass4.py`; `validate.py` is now the orchestrator and CLI entry point only
- `tools/visualize.py` now imports `parse_node` from `nsm/_node_io.py` — eliminates the duplicate JSON front-matter parser
- `meta.genre-profiles.yaml` v1.1: `check_override_keys` registry added documenting all valid override keys; `propp_location_check` and `propp_acquisition_check` keys added
- B3b/B3c genre overrides default to suppressed when absent from a profile (opt-in, not opt-out)
- `run_pass3()` accepts explicit `genre` parameter; B3b/B3c suppression guard uses `bool(genre)` instead of `coherence_model` proxy
- Fixture `expected.yaml` `schema_version` field is now enforced: mismatches against current `meta.schema.yaml` version are a test failure
- Backfilled `actant_roles` onto career-compass rule nodes (`rule.response-latency`, `rule.data-privacy`, `rule.no-personal-data`, `rule.structural-integrity`)
- Backfilled `exposes` onto `object.onboarding`
- Backfilled `outcome_type` onto existing `world_change` entries in career-compass scenes
- Backfilled `spine_function` onto career-compass location nodes
- Story type audit: corrected 5 Curse of Strahd `story_type` values to registered vocabulary; upgraded three-pigs wolf-challenge scenes to dual `scene_type` lists; added `story_type: core-journey` to `story.three-pigs-survival`; updated golden fixture to accept two SPIDR D informs

### Fixed
- QUS prohibited-vocabulary check removed (hardcoded term list created false confidence; incomplete lists silently passed non-conforming prose)

### Removed
- Nothing removed in this phase

---

## [Phase 2 — Obsidian Plugin] — Planned

*Not yet started. See `docs/ROADMAP.md` and `docs/VISION.md`.*

---

## [Phase 1 — Story Taxonomy + Readiness Framework] — 2025

### Added
- INVEST and SPIDR quality gate specifications (`meta.invest-gate.yaml`, `meta.spidr-gate.yaml`)
- Schema v1.2: `world_change[]`, `object.outcomes`, `milestone`, `scene_type`, `story_type`, `universe.` node type, `universe.genre`, `story.decision_log`, `story.success_criteria`, `scene.expected_outcomes[].telemetry`
- Schema v1.3: `scene.character_state`, `scene.character_state_after`, `story.emotional_arc`
- Chronological roadmap coherence spec
- Story type registry in `meta.story-taxonomy.yaml`
- Universe fixture assertion framework spec (Pass 4)

---

## [Phase 0.5 — Schema v1.1 + Three Pigs POC] — 2025

### Added
- Multi-character support (`primary_character`, `secondary_characters`)
- `condition.` and `eval_result.` node types
- `status: stub`, `tags`, `prominence` fields
- Three Little Pigs reference universe
- Deterministic regression test corpus specification

---

## [Phase 0 — Foundation] — 2025

### Added
- Story Complete system design and Career Compass reference universe
- Schema v1.0: node type schema, connection type taxonomy, JSON front-matter format, variable interpolation syntax, folder structure as ontology
- `nsm/meta.schema.yaml`, `nsm/meta.connection-types.yaml`
