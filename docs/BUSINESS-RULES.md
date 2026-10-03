# Story Complete — Business Rules Catalog

**Purpose:** Every enforceable rule in the Story Complete system — extracted from authoritative sources, organized by category, cross-walked to the regression test suite. This is the single place to understand what the validator enforces, where the rule is defined, and how it is tested.

**Status legend:** `ACTIVE` — enforced correctly · `GAP` — defined in source, check not yet implemented or lacks a dedicated fixture · `DISABLED` — implemented and kept, but switched off by a recorded decision: not enforced, and not required to have a covering fixture. Switching it back on is a decision, not a fix

**Authoritative sources** (protected files — see fence rules at bottom):
- `nsm/meta.schema.yaml` — schema, node types, field rules, integrity rules
- `nsm/meta.invest-gate.yaml` — INVEST quality gate specification
- `nsm/meta.spidr-gate.yaml` — SPIDR decomposition gate specification
- `nsm/meta.connection-types.yaml` — connection type semantics and integrity obligations
- `nsm/meta.story-taxonomy.yaml` — story/scene type registry
- `nsm/meta.genre-profiles.yaml` — genre-level check overrides
- `docs/PRINCIPLES.md` — foundational governance decisions

---

## Category 1 — Schema Conformance (Pass 1)

Rules enforced by field inspection of each node file. Pass 1 blocks on any violation.

| BR ID | Validator Rule | Source | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|---|
| BR-S1 | required fields present | `meta.schema.yaml` § node_types | block | Any required header field absent from a node, **or present but empty** — `null`, `""` or whitespace only. A required field means a concrete value; a key alone does not satisfy it (ruled 2026-09-24, BUG-A06). An empty list or object is not caught here, since some required list fields (e.g. a stub story's `scenes`) may legitimately be empty. Pass 2 also reports an empty `primary_character`, `location`, `object`, story `character` or eval_result `scene_id` as an unresolvable reference rather than skipping it | `test.schema-missing-required-field`, `test.schema-empty-required-field` | ACTIVE |
| BR-S2 | id prefix matches type | `meta.schema.yaml` § node_types | block | `id` does not start with the correct prefix for the node's declared `type` | `test.schema-wrong-id-prefix` | ACTIVE |
| BR-S3 | status valid enum | `meta.schema.yaml` § node_types | block | `status` not in `[stub, draft, active, deprecated]` | `test.schema-unknown-status` | ACTIVE |
| BR-S4 | rule.category valid enum | `meta.schema.yaml` § rule | block | `category` not in `[performance, security, accessibility, reliability, scalability, privacy, physics]` | `test.rule-invalid-enum` | ACTIVE |
| BR-S5 | rule.review_frequency valid enum | `meta.schema.yaml` § rule | block | `review_frequency` not in allowed values | `test.rule-invalid-enum` | ACTIVE |
| BR-S6 | universe.universe_role valid | `meta.schema.yaml` § universe | block | `universe_role` not in `[standard, test-fixture, self-model]` | (golden fixtures exercise all roles) | ACTIVE |
| BR-S7 | universe.genre valid | `meta.schema.yaml` § universe | block | `genre` not registered in `meta.genre-profiles.yaml` | `test.universe-invalid-genre` | ACTIVE |
| BR-S8 | character_gate references attribute | `meta.schema.yaml` § scene.character_gate | warn | `character_gate` value contains a character node ID instead of an attribute expression | `test.character-gate-id-reference` | ACTIVE |
| BR-S9 | pass_threshold in range | `meta.schema.yaml` § scene.pass_threshold | block | `pass_threshold` outside `[0.0, 1.0]` | `test.scene-invalid-pass-threshold` | ACTIVE |
| BR-S10 | character_state_after required with character_state | `meta.schema.yaml` § scene.character_state | warn | `character_state` declared but `character_state_after` absent | GAP: no dedicated fixture | GAP |
| BR-S11 | emotional vocabulary term valid | `meta.schema.yaml` § scene.character_state.emotional | warn | `character_state.emotional` or `character_state_after.emotional` not in `meta.emotion-vocabulary.yaml` | GAP: no dedicated fixture | GAP |
| BR-S12 | object.exposes subset of outcomes | `meta.schema.yaml` § object.exposes | block | `exposes` lists an outcome key not present in `outcomes{}` | DEPRECATED: inverse direction enforced by BR-N7 (Genette focalization); forward direction duplicates the guarantee with false-positive risk | DEPRECATED |
| BR-S13 | scene_type value registered | `meta.story-taxonomy.yaml` § scene_types | block | `scene_type` is present but contains a value not registered in `meta.story-taxonomy.yaml` | `test.schema-scene-type-invalid` | ACTIVE |
| BR-S14 | character provenance fields present | `meta.schema.yaml` § character.pass1_warn_required | warn | Any of `aliases`, `family_relationships`, `true_identity`, `backstory_source`, `motivation_source` absent from a character node | `test.character-missing-required-fields` | ACTIVE |
| BR-S15 | story structural fields present | `meta.schema.yaml` § story.pass1_required | block | `character` or `scenes` absent from a story node (`story_type` is authoring guidance, not enforced at Pass 1) | `test.story-missing-required-fields` | ACTIVE |
| BR-S16 | coverage_role value valid | `meta.schema.yaml` § scene.coverage_role | block | `coverage_role` is present but contains a value not in the schema enum (`happy-path`, `adversarial`, `edge-case`, `discovery`, `decision`) | `test.coverage-role-invalid-value` | ACTIVE |
| BR-S17 | every declared vocabulary is enforced | `meta.schema.yaml` § enum_values + § enum_enforcement | block | Any header field listed in `enum_enforcement` carries a value not in its declared vocabulary. Covers `status`, `universe_role`, `rule.category`, `rule.review_frequency`, `coverage_role`, `scene_type` (BR-S3/S4/S5/S6/S13/S16 are now enforced *through* this check) and closes the previously unchecked fields: `scene.prominence`, `scene.world_change[].outcome_type`, `story.story_type`, and the universe's `assertions[].type` (schema v1.21, BUG-A13) — Pass 4's dispatch has no `else`, so an unregistered type such as `outcome_exsits` was skipped and Pass 4 reported pass over an assertion nobody evaluated | `test.declared-enum-vocabulary`, `test.pass4-unknown-assertion-type` | ACTIVE |

| BR-S18 | node file header must parse | `meta.schema.yaml` § node_types + `CLAUDE.md` § File Naming Convention | block | A file whose name carries a node prefix (`scene.`, `character.`, `object.`, …) has no ` ```json ` header block, a header that is not valid JSON, a header that is not a JSON object, or a header with no `id`/`type`. A file whose name carries no node prefix (`README.md`, planning docs) is not a node and is not checked | `test.unparseable-node-header` | ACTIVE |
| BR-S19 | a signature still matches the node it sits on | `meta.schema.yaml` § ratification_semantics | block | **DISABLED 2026-09-24 — not enforced; see the note below the table.** A node carries a `ratified` block whose `sha` does not match a content hash of the node computed with the `ratified` block excluded — the node was edited after it was signed, so the signature describes content that is no longer there. A `ratified` block with no verifiable `sha` also blocks: a signature that cannot be verified asserts nothing checkable. An *absent* `ratified` block is not a violation: the node is unsigned, which is a fact, not a defect | `test.stale-ratification-signature` | DISABLED |
| BR-S21 | an eval_result is immutable after it is written | `meta.schema.yaml` § eval_result | block | An `eval_result` node carries a `sealed` block whose `sha` does not match the node's current content hash — the run record was edited after it was written. An eval_result is evidence, not a design artefact: a new run writes a new node. An *absent* `sealed` block is not a violation, exactly as an absent `ratified` block is not | `test.eval-result-mutated` | ACTIVE |
| BR-S20 | outcome IDs are well-formed and unique | `meta.schema.yaml` § scene.expected_outcomes | block | A scene's `expected_outcomes[]` entry carries an `id` that is not of the form `{scene-id}/o{n}` (n a positive integer), or two entries in the same scene share an `id`. Fires only when the optional `expected_outcomes` field is present — an absent field is not a finding | `test.outcome-id-wellformed`, `test.outcome-id-duplicate` | ACTIVE |
| BR-S22 | node IDs are unique within a universe | `CLAUDE.md` § File Naming Convention; `docs/plans/bug-hunt-remediation-2026-08-28.md` (BUG-A05) | block | Two node files in one universe declare the same `id`. The loader keeps both, and Pass 1 blocks on the later one in path order, naming both files. The `id` is the graph's primary key, and the loader keyed on it with no collision guard, so the earlier file vanished — its world changes, preconditions and connections — with no diagnostic. The most common way to produce it is copying a node file and editing the prose before the `id`. Same argument as BR-S20 for outcome IDs and the manifest's `test_id` guard: a colliding key makes the join silently wrong | `test.duplicate-node-id` | ACTIVE |
| BR-S23 | reference-valued header fields have the shape the engine reads them with | `meta.schema.yaml` § scene; `meta.variable-injection.yaml` § context_refs; `docs/plans/bug-hunt-remediation-2026-09-25.md` (BUG-B01, BUG-B02) | block | On a scene, `primary_character`, `location` or `object` is present and is not a string, or `secondary_characters` is a list holding a non-string. On any node, `context_refs` is present and is not an object whose values are all strings. `null` counts as absent (`null` in a list-valued field is BUG-A07's; an empty or null binding is BR-S1's). Each later pass looks the value up in a dict keyed by node ID, so a list or object there is unhashable and crashed the validator with a traceback instead of a finding | `test.reference-shape-invalid` | ACTIVE |

| BR-S24 | a typed precondition names its outcome | `meta.schema.yaml` § scene.preconditions; `docs/plans/bug-hunt-remediation-2026-07-21.md` (BUG-33) | block | A scene `preconditions[]` entry carries an `outcome` key that is `null`, blank or not a string. The key alone made `_is_typed_precondition` read the entry as typed, and every later check then compared the source's outcomes against `None` and found nothing to object to — so a precondition that named no outcome at all was treated as satisfied-by-something and passed every layer. A prose precondition (`{condition: ...}`) or a source with no `outcome` key is a different, legitimate shape and is not touched | `test.precondition-empty-outcome` | ACTIVE |

**BR-S24 is BR-S1's rule at the precondition.** "A key alone does not satisfy a required field" was ruled for the node header (BUG-A06) and for `resolution_note` (BUG-A04); a typed precondition's `outcome` is the same kind of field one level down, and was the first known instance — it sat open for three sweeps. A condition-sourced precondition is not exempt: the corpus's convention is that its `outcome` repeats the condition's own name (`condition.vallaki-journey-begun` → `vallaki-journey-begun`), and the one entry that wrote `null` instead was a typo, not a different shape.

**BR-S23 is the trust boundary for header shapes.** Passes 2-4 read `location`, `object`, `primary_character`, `secondary_characters` and `context_refs` and use the value as a dictionary key, or index it as a dictionary. That is safe only if the value is what the schema says it is, and nothing checked that. A scene with `"location": ["location.l"]` raised `TypeError: unhashable type` from Pass 2, and a `context_refs` written as a list raised one from variable resolution the moment prose used a matching `{{alias.x}}` token, so the merge gate died with a traceback and the author had no field name to go on. The rule blocks at Pass 1, which skips every later pass, so those passes can rely on the shape. It checks the type only: whether the ID resolves is still Pass 2's job (BR-R1 family), and the null/empty cases stay with BUG-A06 and BUG-A07. Enforced by a `PASS1_CHECKS` registry row.

**BR-S21 closes a claim the self-model was already making.** `object.test-continuity`
and `scene.conformance-report-produced` both state that an `eval_result` is never edited
after creation — and until now nothing enforced it, which made the claim documentation
rather than a rule. That is the drift the required sequence exists to catch, found in the
self-model rather than in code.

It reuses BR-S19's primitive exactly: the same `content_hash`, the same canonicalization,
one more excluded field. `sealed: { on, sha }` records the node's own hash at write time,
and `sealed` joins `ratified` and `status` in the exclusion list **for the same reason
`ratified` is excluded — a hash cannot include itself**. Adding it moves no existing hash:
the exclusion is a dict filter, and filtering a key no node carries is a no-op, so every
signature written before this rule existed still verifies.

The rule is narrow in the same way BR-S19 is. An *unsealed* eval_result is not a
violation — it is unsealed, which is a fact. What blocks is the one false claim available:
a node asserting "this is the run record as written" when it is not.

**BR-S19 was catalogued as GAP ahead of its implementation** — written down first (PR #137) for the same reason Category 11 was: the rule does not exist until it is written down, and writing it down is what made the decision visible rather than deferred. It promoted to ACTIVE when the schema field (`ratified: { by, on, sha }`, schema v1.12), the fixture, and the Pass 1 check landed together with the signer itself: `nsm-ratify <node-id>` writes the signature, `nsm-ratify --unsign` revokes it, and both the signer and the check read the one canonicalization module (`nsm/_canonical.py`), so the record and the check cannot drift apart by construction. When a universe contains at least one signed node, Pass 1 also emits a coverage inform (N of M nodes signed) — the engine reports the number; the consuming repo's CI sets the bar, the same split BR-T4 makes.

The gap it addresses is the same sentence as BR-S18, BR-G12, and BR-G16, and the most literal instance of it. Those three govern the engine's own blind spots: a node it could not read must not degrade into a node that was never written; a universe root it could not find must not degrade into a clean run; a registry it could not parse must not degrade into an empty one. Each is a case of the engine failing to look, and silence being read as approval. **This was the case where the engine looked and had nothing to look for.** `status: active` asserts that a node is authored — not stub, not draft. It does not assert that any human ever read it. It is set by whoever wrote the file, which increasingly means an agent, in bulk, and the validator reports the result green. Chronium — the first real product to meet the validator — hit this at 252 nodes and built the mechanism rather than wait; its worklist carried a hand-maintained `⚠ agent-modified since 2026-07-13` marker on 130-odd nodes, which was a schema gap being paid for in a generated file. The `ratified` field (schema v1.12) is what closed it.

**But the rule is narrower than the gap, deliberately.** An unsigned node is not a violation — it is unsigned, and saying so is a report, not a finding. The presence of the `ratified` block *is* the approval state; there is nothing to derive. The one thing that is actually false, and therefore the only thing that blocks, is a signature that no longer matches the node it sits on: the file asserts that a human approved this content, and this is not the content they approved. A repo that wants *"nothing merges unless signed"* has a policy, not a rule, and expresses it in its own CI — the same split BR-T4 already makes, where the engine reports the telemetry coverage number and the team decides what is acceptable.

This is why the rule does not read *"`active` implies signed."* Chronium's audit does enforce that, and opens by flipping every unsigned node to `draft` — but that coupling is scaffolding for a one-time 252-node campaign that needs a burn-down list, not schema semantics. Importing it would cost twice over: the engine's `draft` already means *suppress some checks* (BR-R6, BR-ST5), so the flip would quietly relax stub enforcement across a universe, and `active`-implies-signed would fail all eight universes here at once, none of which carries a signature. Kept orthogonal to `status`, the field is additive, nothing goes red, and a universe signs one node at a time whenever it chooses. Stubs need no special case either: sign a stub's scope, the hash covers what is there, and when it is later authored the hash breaks and asks for a second look — correct behaviour, for free.

**The rule's limit is worth stating where the rule is.** The hash is a convention, not cryptography — trivially computable, so an agent told to sign nodes will sign them. BR-S19 catches content edited after approval, which is the real and recurring failure. It is not proof a human was involved; git authorship remains the audit trail for that.

**BR-S19 is DISABLED (decided 2026-09-24).** Ratification is not earning its place. Source control already records who authorised a change and what the change was, and with required reviews it records the approval too, tied to real accounts, where the `by` in a `ratified` block is free text. What a signature added on top was a per-node, every-run check that approved content had not moved since sign-off. In practice that turned every edit to a signed node into a re-sign chore, for a guarantee a reviewed pull request already gives. The check is switched off rather than removed: `nsm-ratify` still writes and removes the block, `nsm/_canonical.py` is unchanged (BR-S21 and BR-CT6 still use it), and Pass 1 still accepts a `ratified` field. It no longer verifies one. A universe carrying any `ratified` block gets one inform saying so, because a signature nothing checks must not read as an approval something checked ([ADR 0002](decisions/0002-absence-is-not-approval.md) — accepted input that is not enforced has to say so). **Switching it back on is a decision, not a fix**, and its one known precondition is already met: BUG-A14 (text moved across the header fence left the hash unchanged) was fixed 2026-10-03, before any signature that mattered, under ADR 0006 section "Second correction". The planned `verified_by: judgement` approval was going to be enforced through `ratified`; it now needs another route. BR-S21 (`sealed` on eval_result) is a different rule with a different purpose — evidence immutability, not approval — and stays ACTIVE.

**BR-S18 is the entry condition for every other rule in this catalogue.** Before it, `parse_node` returned `None` on a `JSONDecodeError` and `load_nodes` skipped anything that returned `None` — so a node file with a JSON typo did not become an error, it became a file that had never been there. Every check in this document is a check on a node the loader admitted; a node the loader dropped is governed by nothing.

Two failure modes, both real and both demonstrated on the `three-pigs` universe. A **new scene with one trailing comma, not yet referenced by anything**: `Overall: PASS`, and the validator never names the file. The author wrote a scene, ran the validator, and was told the universe was clean — the scene did not exist to the tool. A **typo in a scene that is referenced** is worse, because it is not silent, it is wrong: the run reports four blocking errors on four *innocent* files, each reading `referenced node 'scene.wolf-challenges-brick-house' does not exist in the universe`. The file exists. It is on disk. The one broken file is never named, and the author goes looking for a reference that was always correct.

The discriminator is the **filename**, not the content: the naming convention is what declares a file to be a node, so `scene.foo.md` is a node and must parse, while `README.md` is not a node whatever it contains — including a ` ```json ` example block. Using content to decide would make a README with a JSON snippet into a broken node, and would leave `scene.foo.md` with a truncated header invisible, which is the defect.

This is BR-G12 at the front door. There, a universe root that is declared but absent must not degrade to validating nothing. Here, a node that is written but unreadable must not degrade to a node that was never written. Both are the same sentence: **absence is not approval.**

**BR-S17 is the closure rule for this category.** A declared vocabulary with no enum check is worse than no vocabulary at all, because the validator's silence is read as approval: the author invents a value, the universe reports clean, and every consumer downstream is fed a term it cannot interpret. Before BR-S17, `prominence`, `outcome_type`, and `story_type` each declared a vocabulary that nothing enforced — and the failure was silent by construction, because the checks that consume those fields skip any value they do not recognise rather than reporting it. `_pass3_propp` skipped Proppian sequence validation for any unregistered `story_type`; `cov.signal-reaction-symmetry` never fired for an `outcome_type` it could not read as `signal`.

The rule is therefore stated as a *guarantee about the schema*, not about three specific fields: **any field that declares a controlled vocabulary is enforced against it.** New vocabularies are enforced by adding one row to `enum_enforcement` — they are not enforced by remembering to write a new check. BR-G13 keeps the registry that BR-S17 reads from drifting away from the taxonomy and domain vocabulary that define the terms.

**BR-S20 protects the identifier the whole Continuity claim rests on.** The structured outcome format (schema v1.13) gives every `## Expected Outcomes` entry a stable ID of the form `{scene-id}/o{n}`, carried in the scene's `expected_outcomes[]` header array. That ID is the join key for every downstream Continuity capability: the requirements export keys on it, the conformance ledger records coverage against it, the delta view diffs it, and the strict matcher — if the probe says build it — matches assertions to outcomes by it. If the join key is malformed or duplicated the join silently produces the wrong answer, which is the same failure BR-S17 names one field over: a declared contract with no check is worse than no contract, because its silence reads as conformance. So BR-S20 blocks at Pass 1 on any `expected_outcomes[].id` that is not `{scene-id}/o{n}` with a positive-integer suffix, or that collides with another entry in the same scene. It is deliberately narrow in two ways. It does **not** require the numeric suffix to equal list position — the ID is stamped once by the mechanical backfill and is thereafter stable under reordering or deletion, so `o1, o2, o5` is well-formed. And it fires **only when `expected_outcomes` is present**: the field is optional, a scene that carries prose-only outcomes is un-migrated, not invalid, and the continuity report says *conformance unknown* for it rather than the schema blocking it. Enforced by a `PASS1_CHECKS` registry row, the same seam as every other per-node Pass 1 check.

---

## Category 2 — Reference Resolution (Pass 2)

Rules enforced by resolving every node ID reference to an existing file. Pass 2 blocks when a referenced file does not exist.

| BR ID | Validator Rule | Source | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|---|
| BR-R1 | all connection references resolve | `meta.schema.yaml` § integrity_rules | block | Any node ID in any `connections` block does not resolve to an existing `.md` file | `test.broken-character-ref`, `test.broken-location-ref`, `test.broken-connection-ref`, `test.broken-story-character-ref` | ACTIVE |
| BR-R2 | eval_result.scene_id resolves | `meta.schema.yaml` § integrity_rules | block | `eval_result.scene_id` references a non-existent scene node | (exercised by golden fixtures) | ACTIVE |
| BR-R3 | secondary_characters are valid nodes | `meta.schema.yaml` § integrity_rules | block | Any ID in `secondary_characters[]` does not resolve to a character node | (exercised by golden fixtures) | ACTIVE |
| BR-R4 | stub in foreshadows — warn only | `meta.schema.yaml` § stub_semantics | warn | A stub node is referenced in `foreshadows` | `test.stub-in-foreshadows` | ACTIVE |
| BR-R5 | stub in active story scenes — block | `meta.schema.yaml` § stub_semantics | block | A stub scene appears in `scenes[]` of an `active` story | `test.stub-in-active-scenes` | ACTIVE |
| BR-R6 | stub in draft story scenes — warn | `meta.schema.yaml` § stub_semantics | warn | A stub scene appears in `scenes[]` of a `draft` story | `test.stub-in-draft-scenes` | ACTIVE |
| BR-R7 | stub in follows_from of active node — block | `meta.schema.yaml` § stub_semantics | block | A stub node is referenced in `follows_from` of an `active` node | (covered by active-story stub block) | ACTIVE |
| BR-R8 | unresolved variable token — warn | `meta.variable-injection.yaml` | warn | Prose contains `{{scope.field}}` token the source node does not declare | `test.unresolved-variable` | ACTIVE |

---

## Category 3 — Graph Integrity (Pass 3)

Semantic rules applied to the full scene/story graph after all references resolve. Pass 3 is skipped for stub nodes.

| BR ID | Validator Rule | Source | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|---|
| BR-I1 | scene preconditions satisfiable | `meta.schema.yaml` § integrity_rules | block | A typed precondition resolves against scenes earlier in the consuming story's `scenes[]`, **or** against any scene of a story transitively upstream via `follows_from` / `leads_to`. It fails when no such scene exists. Position is checked only within the consuming story — an upstream story is treated as wholly executed, since the graph carries no global scene ordering. In a universe whose genre declares `coherence_model: episodic`, stories may not depend on each other's outcomes and only the same-story chain resolves | `test.orphaned-precondition`, `test.cross-story-precondition-resolvable`, `test.cross-story-precondition-undeclared`, `test.cross-story-precondition-episodic` | ACTIVE |
| BR-I2 | no circular follows_from | `meta.schema.yaml` § integrity_rules | block | Any scene or story transitively follows from itself | `test.circular-follows-from` | ACTIVE |
| BR-I3 | every object has scene | `meta.schema.yaml` § integrity_rules | block | An object node exists but no scene exercises it (exception: dependency-only objects) | `test.object-without-scene`, `test.object-dependency-exempt` | ACTIVE |
| BR-I4 | every character has story | `meta.schema.yaml` § integrity_rules | block | A character node exists but appears in no story | `test.character-without-story` | ACTIVE |
| BR-I5 | contradictions block merge | `meta.schema.yaml` § integrity_rules | block | Two nodes connected by `contradicts` — neither may merge until resolved. Resolved means **both endpoints** carry a non-empty `resolution_note` (a blank, whitespace-only or `null` value does not count; ruled 2026-09-24, BUG-A04) | `test.unresolved-contradiction`, `test.contradiction-empty-note`, `test.contradiction-one-sided-note`, `test.contradiction-resolved` | ACTIVE |
| BR-I6 | every object has adversarial scene | `meta.schema.yaml` § integrity_rules | warn | An object node has no scene with `coverage_role: adversarial` (legacy fallback: `scene_type: adversarial`; genre-gated: only fires when universe declares a genre) | `test.object-no-adversarial-scene` | ACTIVE |
| BR-I7 | every rule referenced by scene | `meta.schema.yaml` § integrity_rules | warn | A rule node is not referenced by any scene's `connections.rules_in_effect` | `test.rule-without-scene` | ACTIVE |
| BR-I8 | typed precondition outcome resolvable | `meta.schema.yaml` § integrity_rules | block | A typed `{ source, outcome }` precondition names an outcome not declared in the source's `world_change[]` or `outcomes{}` | `test.world-change-outcome-mismatch`, `test.world-change-outcome-resolvable`, `test.object-outcomes-precondition-pass`, `test.object-outcomes-precondition-fail` | ACTIVE |
| BR-I9 | world_change recommended on typed-precondition source | `meta.schema.yaml` § integrity_rules | warn | A scene is referenced as the `source` in a typed precondition but declares no `world_change` array | `test.world-change-missing-on-source` | ACTIVE |
| BR-I10 | story has threshold scene | `meta.schema.yaml` § integrity_rules | block | A story has no scene with `scene_type: threshold` (genre-gated) | `test.story-no-threshold-scene` | ACTIVE |
| BR-I11 | story has resolution scene | `meta.schema.yaml` § integrity_rules | block | A story has no scene with `scene_type: resolution` (genre-gated) | `test.story-no-resolution-scene` | ACTIVE |
| BR-I12 | interlude only at boundaries | `meta.schema.yaml` § integrity_rules | warn | A scene with `scene_type: interlude` appears in the middle of a story's `scenes[]` (not first or last) | `test.interlude-at-middle` | ACTIVE |
| BR-I13 | condition satisfiability traceable | `meta.schema.yaml` § integrity_rules; `docs/plans/bug-hunt-remediation-2026-08-28.md` (BUG-A11) | block | A condition node has no *participating* scene in `satisfied_by` — it declares none, or every scene it names is `stub`, `draft` or `deprecated`, so no live scene produces this world state and it can never be true. The finding names the non-participating scenes, so the author can see why a non-empty list still blocks. A non-participating node does not *satisfy* a check for anything still live (BR-DP1's two-directional rule); this check had applied only the first half | `test.condition-no-satisfied-by`, `test.condition-satisfied-only-by-unauthored` | ACTIVE |
| BR-I14 | character_state_after required when state declared | `meta.schema.yaml` § integrity_rules | warn | `character_state` is declared without `character_state_after` | `test.character-state-missing-after` | ACTIVE |
| BR-I15 | emotional arc scenes have character_state | `meta.schema.yaml` § integrity_rules | warn | A story declares `emotional_arc` but a referenced scene lacks `character_state` | `test.emotional-arc-no-character-state` | ACTIVE |
| BR-I16 | emotional vocabulary term valid | `meta.schema.yaml` § integrity_rules | warn | `character_state.emotional` or `character_state_after.emotional` does not resolve to a term in `meta.emotion-vocabulary.yaml` | `test.emotional-vocabulary-invalid-term` | ACTIVE |
| BR-I17 | milestone forward coherence | `meta.schema.yaml` § integrity_rules; `docs/plans/bug-hunt-remediation-2026-08-28.md` (BUG-A08, A09, A15) | warn | A scene in milestone M has a typed precondition sourcing from a scene in milestone > M. **Milestones are ordered by one rule, used by every consumer** (this check, the boundary report, `--as-of`): a milestone is a dotted release number with an optional pre-release suffix after the first `-` (`v1.2`, `v2.0-rc1`); a leading `v` is ignored; trailing `.0` parts are insignificant, so `v1` and `v1.0` are the same milestone; a pre-release sorts *before* its own release (`v2.0-rc1` < `v2.0`); a blank or absent milestone is evergreen — available at every milestone. A string that is not a dotted number (`Phase-2`) is ordered by its tokens, after every numeric milestone | `test.milestone-forward-coherence`, `test.milestone-spelling-equivalence` | ACTIVE |
| BR-I18 | QUS conflict-free candidate | `meta.schema.yaml` § integrity_rules | warn | Two scenes set the same `world_change[].sets` key to different values with no `contradicts` edge | `test.qus-conflict-candidate` | ACTIVE |
| BR-I19 | cross-story coherence — closed entry | Pass 3 cross-story checks | block | A downstream story requires a condition that a prior story's `world_change` permanently closes | `test.cross-story-closed-entry` | ACTIVE |
| BR-I20 | cross-story coherence — unreachable | Pass 3 cross-story checks | warn | A story has sourced entry conditions but no predecessor in the graph produces them | `test.cross-story-unreachable` | ACTIVE |
| BR-I21 | arc ordering undefined | Pass 3 arc checks | warn | An arc's stories declare no `follows_from` ordering between each other | `test.deep-p-no-ordering` | ACTIVE |
| BR-I22 | arc scope unestimateable | Pass 3 arc checks | warn | An arc's stories all lack `world_effects` | `test.deep-e-unestimateable-arc` | ACTIVE |

---

## Category 3b — Universe Assertions (Pass 4)

Rules enforced when the universe node's `assertions[]` are executed against the live node files. Pass 4 runs only after Pass 2 passes.

| BR ID | Validator Rule | Source | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|---|
| BR-A1 | an assertion's subjects resolve | `meta.schema.yaml` § universe.assertions; `docs/plans/bug-hunt-remediation-2026-08-28.md` (BUG-A12) | block | A universe assertion names a `subject`, a `subjects[]` entry or a `nodes[]` entry that is not a node in the universe. Reported against the universe node, naming the assertion and the missing ID; the assertion is not evaluated further for that ID | `test.pass4-unresolved-subject` | ACTIVE |

**BR-A1 is `test_fixture_contract.py`'s defect one layer up.** That test exists because three declared assertions were dead — violating one on purpose still produced `pass_4_result: pass` — and was fixed at the fixture level. At the assertion level the same thing was still true: every assertion branch opened with `if subj_node is None: continue`, so a subject that was renamed, deleted or mistyped turned a claim someone chose to make into a no-op, and nothing else looked at `assertions[].subject` (Pass 2 does not). One check ahead of the dispatch covers every assertion type, so it cannot drift per branch. The assertion *type* vocabulary is BR-S17's (Pass 1), for the same reason.

---

## Category 4 — INVEST Quality Gate (Pass 3)

Per-story checks against the INVEST criteria. Defined in `nsm/meta.invest-gate.yaml`. Genre overrides in `nsm/meta.genre-profiles.yaml`.

| BR ID | Validator Rule ID | Criterion | Source | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|---|---|
| BR-IV1 | `invest.i-dependent-story` | I — Independent | `meta.invest-gate.yaml` | warn | `connections.follows_from` non-empty | `test.invest-i-dependent` | ACTIVE |
| BR-IV2 | `invest.v-no-happy-path` | V — Valuable | `meta.invest-gate.yaml` | warn (genre-overridable via `happy_path_required`) | No scene in story has `coverage_role: happy-path` (legacy fallback: `scene_type` containing `happy-path` — deprecated compound convention, retained for pre-v1.10 nodes) | `test.invest-v-no-happy-path`, `test.coverage-role-invest` | ACTIVE |
| BR-IV3 | `invest.e-no-scenes` | E — Estimable | `meta.invest-gate.yaml` | block | `scenes[]` empty | `test.invest-e-no-scenes` | ACTIVE |
| BR-IV4 | `invest.e-no-world-effects` | E — Estimable | `meta.invest-gate.yaml` | warn | `world_effects` present-but-empty or absent (genre-gated for absent case) | `test.invest-e-no-world-effects-absent` | ACTIVE |
| BR-IV5 | `invest.s-oversized` | S — Small | `meta.invest-gate.yaml` | warn | `len(scenes[]) > 7` | `test.invest-s-oversized` | ACTIVE |
| BR-IV6 | `invest.t-no-adversarial` | T — Testable | `meta.invest-gate.yaml` | warn (genre-overridable via `adversarial_scene_required`) | No scene with `coverage_role: adversarial` and no `contrasts_with` pointing to one (legacy fallback: `scene_type` containing `adversarial` — deprecated compound convention, retained for pre-v1.10 nodes) | `test.invest-t-no-adversarial`, `test.coverage-role-invest` | ACTIVE |

---

## Category 5 — SPIDR Decomposition Gate (Pass 3)

Per-scene complexity signals aggregated to story-level splitting recommendations. Defined in `nsm/meta.spidr-gate.yaml`.

| BR ID | Validator Rule ID | Dimension | Source | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|---|---|
| BR-SP1 | `spidr.p-quantitative-rule` | P — Performance | `meta.spidr-gate.yaml` | inform | Any `rules_in_effect` entry references a rule with `escalation_threshold` declared | `test.spidr-p-quantitative` | ACTIVE |
| BR-SP2 | `spidr.i-interface-dependency` | I — Interfaces | `meta.spidr-gate.yaml` | inform | Scene's object declares non-empty `depends_on` | `test.spidr-story-hard-block` | ACTIVE |
| BR-SP3 | `spidr.d-many-preconditions` | D — Data | `meta.spidr-gate.yaml` | inform | `len(preconditions) > 3` | `test.spidr-d-many-preconditions` | ACTIVE |
| BR-SP4 | `spidr.r-multi-rule` | R — Rules | `meta.spidr-gate.yaml` | inform | `len(rules_in_effect) > 2` | `test.spidr-story-soft-block`, `test.spidr-story-hard-block` | ACTIVE |
| BR-SP5 | `spidr.story-1-dimension` | aggregate | `meta.spidr-gate.yaml` | inform | Exactly 1 of P/I/D/R triggered across story's scenes | `test.spidr-d-many-preconditions` | ACTIVE |
| BR-SP6 | `spidr.story-2-dimensions` | aggregate | `meta.spidr-gate.yaml` | warn | Exactly 2 of P/I/D/R triggered | `test.spidr-story-soft-block` | ACTIVE |
| BR-SP7 | `spidr.story-3plus-dimensions` | aggregate | `meta.spidr-gate.yaml` | block | 3 or more of P/I/D/R triggered | `test.spidr-story-hard-block` | ACTIVE |

---

## Category 6 — Narrative Integrity Framework (Pass 3)

Four narrative theory frameworks each govern exactly one structural relationship. Defined in `docs/PRINCIPLES.md` § Narrative Framework Responsibility Assignment; enforced by the `nsm/` narrative module layer.

| BR ID | Validator Rule ID | Framework | Source | Sev | Genre scope | Condition | Fixture | Status |
|---|---|---|---|---|---|---|---|---|
| BR-N1 | `propp.sequence-violation` | Propp | `docs/PRINCIPLES.md` | block | all | A `follows_from` chain places a story with higher Proppian spine ordinal before one with a lower ordinal | `test.propp-sequence-violation` | ACTIVE |
| BR-N2 | `propp.location-transition-violation` | Propp | `docs/PRINCIPLES.md` | warn | narrative only | Scene sequence visits a higher-ordinal spine location before a lower-ordinal one | `test.propp-location-transition-violation` | ACTIVE |
| BR-N3 | `propp.acquisition-outcome-required` | Propp | `docs/PRINCIPLES.md` | warn | product-spec only | Core-journey story has no scene with `outcome_type: signal` in `world_change` | `test.propp-acquisition-outcome-required` | ACTIVE |
| BR-N4 | `greimas.undeclared-actant-role` | Greimas | `docs/PRINCIPLES.md` | warn | all | Rule appears in a story's `rules_in_effect` without a declared `actant_roles` entry for that story | `test.greimas-undeclared-actant-role` | ACTIVE |
| BR-N5 | `greimas.opponent-without-mitigation` | Greimas | `docs/PRINCIPLES.md` | warn | all | Rule plays `Opponent` in `actant_roles` but declares no `mitigation` field | `test.greimas-opponent-no-mitigation` | ACTIVE |
| BR-N6 | `cov.signal-reaction-symmetry` | Dramatica | `docs/PRINCIPLES.md` | warn | product-spec only | Story contains a `signal` outcome in `world_change` but no scene declares an `explanation` outcome | `test.signal-reaction-asymmetry` | ACTIVE |
| BR-N7 | `genette.focalization-violation` | Genette | `docs/PRINCIPLES.md` | warn | all (opt-in) | Scene precondition references an outcome absent from the object's `exposes` list | `test.genette-focalization-violation` | ACTIVE |

---

## Category 7 — Telemetry / Instrumentation Registry (Pass 3)

Validates that structured telemetry references resolve to events declared in `nsm/meta.instrumentation-registry.yaml`, and that blocking outcomes are observable in production. Enforced by `nsm/_pass3_telemetry.py`. All checks are suppressed when no instrumentation registry exists for the universe; checks apply only to nodes that declare structured (non-prose) `expected_outcomes` or `success_criteria`. Severities are code-default — there are no telemetry override keys in `meta.genre-profiles.yaml`.

| BR ID | Validator Rule ID | Source | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|---|
| BR-T1 | `telemetry.unobservable-outcome` | `nsm/_pass3_telemetry.py` | — | **Retired by [ADR 0008](decisions/0008-every-outcome-is-load-bearing.md).** An outcome with no telemetry binding no longer produces a per-outcome finding. It is a coverage fact, not a graph defect — the same call BR-S19 makes for unsigned nodes — and 97 individually unclearable warnings on one universe is the erosion BR-G14 exists to prevent. The number is reported by BR-T4; the specifics stay actionable via `nsm-validate --telemetry-gaps`, which lists every unbound outcome by scene, in text or JSON | (superseded by BR-T4) | DEPRECATED |
| BR-T2 | `telemetry.unregistered-event` | `nsm/_pass3_telemetry.py` | warn | A scene's `expected_outcomes[i].telemetry.event` value is not present in `meta.instrumentation-registry.yaml` | `test.telemetry-unregistered-event` | ACTIVE |
| BR-T3 | `telemetry.success-criteria-unregistered` | `nsm/_pass3_telemetry.py` | warn | A story's `success_criteria[i].event` (where `measurement: telemetry`) is not present in the instrumentation registry | `test.telemetry-success-criteria-unregistered` | ACTIVE |
| BR-T4 | `telemetry.coverage-report` | `nsm/_pass3_telemetry.py` | inform | Universe-level summary: proportion of `expected_outcomes` carrying a telemetry binding; emitted whenever the universe declares at least one structured outcome. Scope widened by [ADR 0008](decisions/0008-every-outcome-is-load-bearing.md) — it previously counted only outcomes that opted in via `severity: blocking`, so seven of eight universes emitted nothing and the eighth reported 100% over 8 of its 59 outcomes | `test.telemetry-unobservable-outcome`, `test.telemetry-unregistered-event` (instrumentation inform line) | ACTIVE |

---

## Category 8 — Connection Governance

Rules governing the meaning and validity of typed edges between nodes. Defined in `nsm/meta.connection-types.yaml`.

| BR ID | Rule | Source | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|---|
| BR-C1 | follows_from chains must be satisfiable | `meta.connection-types.yaml` | block | Source's `world_change` does not cover consumer's `preconditions` | `test.orphaned-precondition` | ACTIVE |
| BR-C2 | no circular follows_from | `meta.connection-types.yaml` | block | Transitive follows_from loop detected | `test.circular-follows-from` | ACTIVE |
| BR-C3 | contrasts_with requires 2+ shared elements | `meta.connection-types.yaml` | warn | contrasts_with pair shares fewer than 2 of: character, location, object | `test.contrasts-with-insufficient-shared` | ACTIVE |
| BR-C4 | parallel and follows_from cannot coexist | `meta.connection-types.yaml` | warn | Same node pair has both `runs_parallel_to` and `follows_from` | `test.parallel-follows-from-coexist` | ACTIVE |
| BR-C5 | contradicts blocks merge | `meta.connection-types.yaml` | block | Unresolved `contradicts` edge — see `rule.contradiction-must-resolve` | `test.unresolved-contradiction` | ACTIVE |
| BR-C6 | foreshadows targets are warnings, not errors | `meta.connection-types.yaml` | warn | `foreshadows` target does not exist | (covered by stub tests) | ACTIVE |
| BR-C7 | rules_in_effect > 2 triggers SPIDR R | `meta.connection-types.yaml` | inform | Scene references more than 2 rules | `test.spidr-story-soft-block`, `test.spidr-story-hard-block` | ACTIVE |
| BR-C8 | unknown connection type key | `meta.connection-types.yaml` § connection_types | warn | A key in a node's `connections` block is not registered in `meta.connection-types.yaml` and is not a known structural field | `test.schema-unknown-connection` | ACTIVE |

---

## Category 9 — Node Lifecycle

Rules governing how a node's `status` changes what the validator asks of it. Two lifecycle
ends are modelled: **stub** (not yet authored) and **deprecated** (retired). Both carry
nothing assertable, and the rules below say so in the same shape at each end. Defined in
`nsm/meta.schema.yaml` § stub_semantics and § deprecated_semantics.

| BR ID | Rule | Pass | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|---|
| BR-ST1 | stub passes Pass 1 with warn | 1 | warn | Any node with `status: stub` | (all stub fixtures) | ACTIVE |
| BR-ST2 | stub in foreshadows — warn | 2 | warn | Stub referenced in `foreshadows` | `test.stub-in-foreshadows` | ACTIVE |
| BR-ST3 | stub in follows_from of active node — block | 2 | block | Stub referenced in `follows_from` of an active node | `test.stub-in-active-scenes` (indirect) | ACTIVE |
| BR-ST4 | stub in scenes[] of active story — block | 2 | block | Stub scene in `scenes[]` of an active story | `test.stub-in-active-scenes` | ACTIVE |
| BR-ST5 | stub in scenes[] of draft story — warn | 2 | warn | Stub scene in `scenes[]` of a draft story | `test.stub-in-draft-scenes` | ACTIVE |
| BR-ST6 | stubs excluded from Pass 3 | 3 | — | Stub nodes skip all semantic graph checks | (all stub fixtures) | ACTIVE |
| BR-DP1 | deprecated excluded from Pass 3 | 3 | — | Deprecated nodes skip all semantic graph checks, in both directions: a deprecated node is not *held to* a check (a retired object no longer needs a scene), and it does not *satisfy* one for anything still live (a retired scene no longer counts as coverage for an active object) | `test.deprecated-object-no-scene`, `test.deprecated-scene-not-coverage` | ACTIVE |
| BR-DP2 | active node references deprecated node — warn | 2 | warn | An `active` node holds a structural reference to a `deprecated` node (scene → object/location/character, story → `scenes[]`, object → `depends_on`, condition → `satisfied_by`). Warn, never block: retirement is incremental, and blocking would force every reference to be removed *before* the node can be marked retired — which is the state the node is lying about. A deprecated node referencing another deprecated node is consistent retirement and is silent | `test.active-references-deprecated` | ACTIVE |

**Why BR-DP1 is two directions, not one.** Only the first was reported: a deprecated object
still demanded a scene, so a retired capability could not be marked retired unless a scene
was kept alive to exercise it. The second was found by probe while fixing it and is the more
dangerous of the pair, because it is silent — an **active** object whose only scene had been
deprecated read as fully covered. A live capability whose only test has been retired is
exactly the thing coverage checking exists to catch, and it was passing green.

Both come from one line: Pass 3 partitioned on `status not in ("stub", "draft")`. The
precedent for the fix was already in the codebase — `tools/continuity_check.py` and
`tools/continuity_plan.py` both carry `_UNTESTABLE_STATUSES = frozenset({"stub",
"deprecated"})` on the reasoning that a stub declares intent and a retired node declares
history, and neither declares behaviour. Pass 3 had not caught up.

**BR-DP2 is what makes BR-DP1 safe.** Excluding deprecated nodes from Pass 3 silences every
check that would have noticed something still pointing at them. Without a companion rule,
retiring a node would quietly retire the findings about everything depending on it. The
rule is therefore: *retirement is not done until nothing references it*, and the warning is
the burn-down list.

---

## Category 9b — Graph-Mediated Writes

Rules governing the engine's *write* operations — the ones that change the graph's shape
rather than record a fact about a node. `nsm-ratify` and the eval-writer write facts;
`nsm-rename` is the first that restructures.

The engine cannot own every write. A hand edit, a find-and-replace, and above all a merge
resolution all reach the repository without passing any API — which is why the validator
remains the gate and why these rules describe a *preferred* path, not an exclusive one. What
a graph-mediated write buys is that the edits it does perform are atomic and complete, so a
class of error stops being introduced rather than merely being caught.

| BR ID | Rule | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|
| BR-W1 | A rename re-points every reference or performs none | block | `nsm-rename` rewrites the node's file, its `id`, and every reference to it across the universe as one operation. Every refusal (unknown id, target id already taken, changed type prefix, non-kebab-case name, an unreadable node mentioning the id) happens before any byte is written, and a write that fails partway is rolled back. Completeness is verified from disk afterwards, not assumed | `tests/test_rename.py` | ACTIVE |
| BR-W2 | A write may not forge an approval | block | A rename changes node content, invalidating any `ratified` signature on the renamed node and on every node referencing it (BR-S19). The operation reports the invalidated signatures by name and never renews them — renewing is a human decision, and a tool that re-signs on the author's behalf is recording an approval nobody gave | `tests/test_rename.py` | ACTIVE |
| BR-W4 | A write must re-point derived identifiers, not only references | block | An outcome id is `{scene-id}/o{n}` (BR-S20) — derived from the node id rather than a reference to it. Whole-string replacement alone left every outcome id on a renamed scene carrying the old prefix, which Pass 1 then blocked. A rename re-points the `{old-id}/` prefix wherever it appears, so the outcome ids that are the join key for every conformance capability follow the node they belong to | `tests/test_rename.py` | ACTIVE |
| BR-W3 | A write may not reformat what it did not change | block | A rename edits the header text surgically; it does not re-serialize the header. Re-serializing expands compact inline arrays, so one rename reformatted the header of every referencing file — 15 files in career-compass, almost entirely churn. A spec change being a reviewable diff is why the files are the durable form at all; a write that spends that to save itself work is a bad trade. Byte-for-byte outside the changed references, including line endings | `tests/test_rename.py` | ACTIVE |

**Why the rename walks headers rather than edges.** The obvious implementation asks the
graph who points at the node. It would be wrong: `applies_to` on a rule,
`assertions[].subject` / `subjects[]` / `target` on a universe, and header-level
`depends_on` all hold node IDs and produce **no edge**. An edge-driven rename would leave
those dangling — the exact failure being automated away, reintroduced by the automation. So
the rewrite is a structural walk of the header, exhaustive by construction and still correct
when a future schema adds an ID-bearing field the edge model does not carry. The graph is
used for what it is good at: verifying afterwards that no reference survived.

**Prose is reported, never rewritten.** A node ID in prose is documentation, and blind
replacement through free text corrupts sentences. The occurrences are listed so the author
can decide.

---

## Category 10 — Governance Rules

Process and architectural rules that cannot be machine-enforced by the validator. Authoritative source: `docs/PRINCIPLES.md` and `CLAUDE.md`.

| BR ID | Rule | Source | Machine-enforced | Notes |
|---|---|---|---|---|
| BR-G1 | Determinism boundary — no LLM calls in Pass 1-3 | `docs/PRINCIPLES.md`, `CLAUDE.md` | Partially (dependency isolation) | See `rule.determinism-boundary` |
| BR-G2 | Scenes are the fixtures — no separate fixture files | `docs/PRINCIPLES.md`, `CLAUDE.md` | No | Human/PR review |
| BR-G3 | Rules govern objects — `applies_to` on rule nodes, not inline on objects | `CLAUDE.md` | No | Human/PR review |
| BR-G4 | Contradictions must be resolved before merge | `CLAUDE.md` | Yes — BR-I5, enforced at merge by the CI gate | See also `rule.contradiction-must-resolve`. BR-I5 is a blocking Pass 3 finding, so the `action.yml` status check fails; branch protection marking that check required is what makes the PR unmergeable rather than merely red |
| BR-G5 | Meta files are the source of truth — never infer schema from examples | `CLAUDE.md` | No | Authoring discipline + file protection hook |
| BR-G6 | World changes must be satisfiable — every precondition must be producible by some prior scene | `CLAUDE.md` | Yes — BR-I1 | |
| BR-G7 | Graph flatness over permutative branching — use condition nodes, not path explosion | `CLAUDE.md` | No | See `rule.graph-flatness` |
| BR-G8 | Documentation drives schema. Schema drives validator. Validator drives reference universes. | `docs/ROADMAP.md` Goal 13 | Partially (health-check protocol) | No automated cross-layer drift detection yet — ROADMAP Goal 13 |
| BR-G9 | Any PR touching a schema layer must update all downstream layers | `docs/ROADMAP.md` Goal 13 | No | CONTRIBUTING.md checklist — built, see § Schema Version Changes |
| BR-G11 | Gate specs and gate code must not diverge | `docs/ROADMAP.md` Goal 13 | Yes — `tests/test_gate_drift.py` | `meta.invest-gate.yaml` and `meta.spidr-gate.yaml` declare each Pass 3 check's `id` and `severity` in their `pass_3_rules` block; `_pass3_invest.py` and `_pass3_spidr.py` stamp that same `rule_id` on every `Issue` they emit and take their severity from the meta file rather than hardcoding it. The drift test asserts three-way agreement: every declared rule is emitted by the code, every emitted rule is declared, and every declared rule is exercised by at least one fixture. A rule documented but not implemented is worse than one that does not exist — authors trust it. |
| BR-G10 | Generated authoring guide must be current with the schema | `docs/ROADMAP.md` Goal 15 | Yes — `tests/test_authoring_guide.py` | `docs/AUTHORING-GUIDE.generated.md` is derived from `nsm/meta.schema.yaml`, `meta.connection-types.yaml`, and `meta.story-taxonomy.yaml` by `tools/nsm_context.py guide`. A schema change that is not followed by a regeneration leaves authors reading a stale field reference. The drift test regenerates the guide and fails when the committed copy differs. Regenerate with `python tools/nsm_context.py guide`. |
| BR-G13 | The machine-checked enum registry must not drift from the vocabularies that define the terms | `docs/ROADMAP.md` Goal 15 | Yes — `tests/test_enum_registry_drift.py` | BR-S17 reads every vocabulary from one place: `meta.schema.yaml` § `enum_values`. But three of those vocabularies are *defined* elsewhere — `story_type` and `scene_type` in `meta.story-taxonomy.yaml` (where each type carries its INVEST/SPIDR gating and Proppian spine), and `outcome_type` in `meta.domain-vocabulary.yaml` (where each term carries its prose definition). Consolidating the checked values into one registry is what makes a single generic check possible; this test is what stops that registry rotting. It asserts the sets are identical in both directions, so registering a new story type in the taxonomy without adding it to `enum_values` fails the build rather than silently blocking every universe that uses it. |
| BR-G12 | A universe root that is declared but absent fails loudly — it never degrades to validating nothing | `docs/ROADMAP.md` Goal 15 | Yes — `tests/test_universes_root_config.py` | A spec repo may declare `universes_root` in `.story-complete.toml` at its root, so the engine can govern a repo whose layout it does not dictate (Chronium keeps `universe/`; the default stays `universes/`). The rule is the *failure mode*, not the config: when a root is declared and does not exist, or is declared outside the repo, the engine exits blocking. It must never silently find zero universes and report success — a green run that validated nothing is worse than a red one, because the author believes they were checked. The same resolution is shared by the CLI and both hook templates, so all three agree on what they are governing. **The hook asks the engine for its path prefix too (BUG-A17):** it derived the prefix with `realpath --relative-to` — GNU-only — and fell back to a guessed `universes` where that failed, so on macOS a repo with its own root matched no staged path and the hook exited green over work it never validated. `nsm-context root --relative-to DIR` now answers it, and a prefix the engine cannot give blocks the commit rather than being guessed. **And it sees deletions (BUG-A16):** the staged-path filter was `ACM`, so a commit that only removed a node staged nothing the hook could look at and exited 0 — while deleting a node other nodes reference is exactly what breaks the graph. It now filters `ACMRD`, and a universe the commit removed entirely is skipped, because there is nothing left to validate. `tests/test_pre_commit_hook.py` runs the template against a throwaway repo rather than reading its text. |
| BR-G16 | A meta file that cannot be parsed is fatal — it is never treated as absent | `docs/ROADMAP.md` Goal 15 | Yes — `tests/test_meta_loader.py` | `_load_yaml_sections_iter` caught `yaml.YAMLError` and `continue`d, so a malformed section of a meta file was not an error — it was an absence, and every loader downstream carried on against a registry it had never read. The consequence was already on the record: five of the seven sections of `meta.domain-vocabulary.yaml` were invalid YAML (`usage:` written as a bare comma-separated list), and the file `CLAUDE.md` names authoritative for all prose usage was substantially unreadable to its own tooling with no error anywhere. It surfaced only because BR-G13 went looking for `outcome_type` in it (v0.3.0). The malformed YAML was fixed then; the loader that swallowed it was not. It now raises `MetaFileError` naming the file and the parse failure. This is the same rule as BR-S18 one layer up: BR-S18 governs the content the engine validates, BR-G16 governs the registries it validates *against* — and a silently-empty registry is the more dangerous of the two, because it disables checks rather than skipping nodes. |
| BR-G15 | A fixture validates the universe it declares, or it fails — it never silently validates a different node set | `docs/ROADMAP.md` Goal 15 | Yes — `tests/test_fixture_contract.py` | `test.golden-three-pigs` declared `universe_path: "../../../app"`. `app/` had not existed for a long time. The absent path fell through to a fallback that scanned every universe for the fixture's `tag_filter`, which quietly found the right nodes — so nothing ever reported the dead path. But `universe.three-pigs` carries no `tags`, so the tag-scan silently dropped the universe node, and with it the genre (`serialized-drama` was never applied — the fixture ran at `genre: ''`) and every Pass 4 assertion. The three assertions that universe declares were dead: stripping `rule.structural-integrity` from a wolf scene still produced `pass_4_result: pass`. The canonical golden fixture — the one CLAUDE.md requires be verified explicitly for any three-pigs change — had been reporting green over a node set nobody had chosen. This is BR-G12 inside the test harness: absent-because-not-shipped and absent-because-the-path-is-wrong look identical on the filesystem and are opposite problems. They are told apart by asking whether the engine's own `universes/` is present: if it is, the reference universes are here, and a declared path that misses them is stale and fails. If it is not, the engine is pip-installed without its content and the fixture honestly skips. |
| BR-G17 | A BR ID is an identity — a duplicate is fatal, never a silent merge | [ADR 0007](decisions/0007-continuity-not-marionette.md) | Yes — `tests/test_br_id_uniqueness.py` | `nsm/check_rule_coverage.py` parsed the catalogue's BR IDs into a `set`, so two rows claiming the same ID did not collide — they *merged*, and the coverage report counted one rule where the catalogue documented two. The failure is silent by construction: the run stays green and the only visible symptom is a total that quietly drops. It surfaced during the ADR 0007 rename, when `BR-M1…BR-M7` were renamed to `BR-C1…BR-C7` without noticing that `BR-C` was already Category 8 (Connection Governance, eight ACTIVE rules with live fixtures). Seven IDs merged into seven existing ones, `validate.py --test` reported PASS, and the machine-enforced count fell 85 → 78 with nothing naming the cause. This is BR-S20 one level up: there, a duplicate outcome ID makes the test↔outcome join silently wrong; here, a duplicate BR ID makes the rule↔fixture join silently wrong, and a rule that has quietly inherited another rule's fixture is documented as covered while nothing exercises it. Scope is the `## Category N` tables, where rules are *defined* — the Gap Summary lists some of the same IDs again as cross-references, which is the document summarising itself, not a collision. The parse raises `DuplicateRuleIdError` naming the ID and every row that claims it; the CLI renders it as a blocking failure rather than a traceback. |
| BR-G18 | The distributed plugin must not drift from the sources it is built from | `docs/ROADMAP.md` Goal 17 | Yes — `tests/test_plugin_build.py` | The Cowork authoring surface ships as a plugin whose skill body is the same content as `templates/cowork-project-instructions.md`. Two copies of the PM authoring instructions is the defect BR-G10 already catches one layer over: a stale copy tells an author something false *with authority*, which is worse than telling them nothing. The second copy cannot simply be deleted — Cowork plugin support is beta and saved per machine, so the paste path stays available for anyone who cannot install a plugin yet, and a duplication that is required is exactly the condition a drift rule exists for. The plugin is therefore **built, never hand-maintained**: `tools/build_plugin.py` assembles it, `--check` regenerates and diffs, and the test fails CI when the committed plugin does not match its sources. **This rule is expected to retire.** When org-wide plugin distribution ships, the template's reason to exist goes with it, and a rule guarding a duplication that no longer exists should be deleted rather than maintained. |
| BR-G21 | A scoping request the engine cannot honour is refused, never silently ignored | `docs/plans/bug-hunt-remediation-2026-07-21.md` (BUG-22), [ADR 0002](decisions/0002-absence-is-not-approval.md) | Yes — `tests/test_result_severity.py` | `if perspective and scoped_overlay:` — so `--perspective X` against a universe that does not declare `scoped_overlay: true` validated the **whole** universe and said nothing. The stderr warning was easy to miss in CI, and the JSON result carried no record that the requested scoping had not happened, so a machine consumer could not tell a scoped run from an unscoped one. Accepted-but-not-enforced input: the flag was taken, acknowledged, and dropped. Both halves are now closed, because they serve different callers — the CLI exits 1 naming the universe and the missing declaration, and `validate_universe()` records `perspective_applied` in its result for an embedder that calls it directly and never sees a CLI. This is BR-G19's sibling: that rule says a verdict must state the scope it covered, and this one says the engine must not quietly cover a different scope than the one it was asked for. |
| BR-G20 | A gate that cannot read its own inputs fails closed — it never disarms itself on damage | `docs/plans/bug-hunt-remediation-2026-07-21.md` (BUG-21) | Yes — `tests/test_check_rule_coverage.py` | `check_coverage` did `if not all_ids: … return True  # Don't block if catalog unreadable`. So emptying `docs/BUSINESS-RULES.md`, corrupting it, or changing the table format enough that the row regex stops matching produced a WARN and a **pass** — and `validate.py --test` printed that warning among ~110 lines of fixture output and exited 0. The one gate that guarantees every enforced rule has a covering fixture could be disarmed by damaging the single file it reads. Two absences, told apart, exactly as BR-G15 tells them apart for a fixture's universe path: the catalogue **file absent** is the installed-engine case, where the source repo's docs were never shipped, and is skipped by the caller; the catalogue **present and yielding zero rules** in a repo that has `nsm/test/` fixtures is damage, and damage is not a legitimate state to pass over. This is BR-G16 one layer out — that rule says a registry the engine validates *against* must not silently read empty; this one says a gate's own input must not either. |
| BR-G19 | A run that validated nothing is not a pass — the verdict states the scope it covered | `docs/plans/bug-hunt-remediation-2026-07-21.md` (BUG-04, BUG-23), `docs/plans/bug-hunt-remediation-2026-08-28.md` (BUG-A03) | Yes — `tests/test_universes_root_config.py`, `tests/test_fixture_contract.py` | BR-G12 closed this for a *declared* root; the default root had the same hole one layer in. `UNIVERSES_DIR.exists()` is true of an **empty** `universes/`, so the all-universes loop ran zero times, `overall_exit` stayed 0, and the merge gate printed nothing at all and exited 0. Verified: `mkdir -p empty/universes && cd empty && nsm-validate` → exit 0, stdout `''`. `action.yml` runs exactly that command when no universe is named, so a spec repo whose universes never got committed — or whose layout the engine could not see — had a required status check passing over zero nodes. The rule is BR-G12's own words applied to the case BR-G12 did not reach: *"never a green run over zero universes… A validator that silently checks nothing is worse than no validator, because it is trusted."* Two states, told apart: **no universe yielded any node** exits 2 (the engine cannot answer — same code as an unresolvable root), and **some directory under the root yielded no nodes** is reported by name as a warning beside the universes that did validate, because a half-empty root is a repo problem and a wholly empty one is a configuration problem. Silence is not available to either. **The same rule governs the fixture runner's own verdict (BUG-23):** `--test` printed `f"{passed}/{passed + failed} fixtures passed"` — skips excluded from the denominator — and then `"All fixtures passed."` unconditionally whenever `failed == 0`. A run where every golden fixture skipped printed `94/94 … All fixtures passed` and exited 0, while CLAUDE.md's pre-PR gate reads "all fixtures must pass". Skips are now in the denominator and the final line names them, because a verdict that hides what it did not do is the same defect as one that hides that it did nothing. **The rule governs every entry point that produces a verdict, not one of them (BUG-A03):** it first landed on the all-universes branch only. `nsm-validate --universe X` and `nsm-validate --path X` over a directory holding no node files printed four green passes and `Overall: PASS`, exit 0 — and `action.yml` runs the `--universe` form whenever a universe is named, which is the documented usage. All three branches now go through one guard, so a named universe or an explicit path that yields no nodes exits 2 naming what it searched, and a parametrised ratchet runs every branch against an empty directory so a fourth entry point cannot ship without it. The MCP server's `validate_universe` tool and `continuity_plan.generate` already refused an empty node set. **The fixture corpus states its own size too (BUG-A18):** `--test` discovered fixtures by globbing for directories holding an `expected.yaml` and reported `{passed}/{total}` over whatever it found, so deleting a fixture directory, or renaming its `expected.yaml`, shrank the pre-PR gate in silence and the run still said `All fixtures passed.` `nsm/test/CORPUS.yaml` now pins `fixture_count` beside `schema_version`, and `--test` fails, naming both numbers, when the count on disk differs. Adding a fixture means bumping one number in the same PR, which makes the growth visible in review and the shrinkage impossible to miss. |
| BR-G14 | An advisory never colours the result — a run whose only findings are informs is a pass | `docs/ROADMAP.md` Goal 15 | Yes — `tests/test_result_severity.py`, `test.inform-only-is-pass` | The validator emits three severities — `block`, `warn`, `inform` — but only ever had two result levels. An inform was folded into the warnings bucket and coloured the result WARN, so `three-pigs` reported WARN with zero warnings and zero blocks, on the strength of an advisory whose own text reads *"no action required"*, and `test.golden-three-pigs` had `pass_3_result: warn` baked in as its contract. The defect was structural, not incidental: `universe_role: self-model` and `universe_role: test-fixture` each *guarantee* an inform by construction, so `story-complete` could never be green — the maintenance reminder CLAUDE.md requires to remain was itself what kept the result yellow. A warn an author cannot clear is one they learn to ignore, and that erosion spreads to every warn beside it. An inform now lands in its own bucket and still prints as `[INFO]`: it does not colour the result and never touches the exit code. Only `warn` yields WARN; only `block` yields FAIL. This is the counterpart to BR-G12 — that rule says a silent pass must not lie about what was checked; this one says a permanent warn must not lie about what needs doing. |

---

## Category 11 — Continuity Conformance (planned)

Rules governing the spec-to-implementation conformance check — the Continuity triad
(Test, Architecture, and Experience Continuity). Layer taxonomy defined in
`docs/ARCHITECTURE.md` § The continuity layer taxonomy; build plan in `docs/ROADMAP.md` § 9;
self-model spec in `universes/story-complete/` (`object.test-continuity`,
`story.continuity-conformance`). **Every rule below is GAP by design**: the
fixture-before-code discipline means none may go ACTIVE until its `test.continuity-*`
fixture exists. The severity column is itself a rule (BR-CT7): deterministic layers block,
the semantic layer warns.

**The fixtures are pytest fixtures, not `nsm/test/` universe fixtures.** This preamble
previously located them at `nsm/test/test.continuity-*`, which was wrong about what the
checker is: an `nsm/test/` fixture is a universe the validator runs a pass over, and
Continuity is not a pass. It is a tool taking *two* inputs — a spec-side plan and an
implementation-side manifest — and no single universe directory can express a manifest.
Slice 2 made the same call for the generator (`tests/test_continuity_plan.py`). The
fixture names are unchanged; only their home is corrected.

**Continuity applies to the `product-spec` genre only.** The arm checks a spec against a
running implementation, so a genre with no implementation to check has nothing for it to
say — a game campaign has no test suite, and demanding one is the category error ADR 0008
already corrected for telemetry, one level up. The gate is the genre profile
(`meta.genre-profiles.yaml` § `check_override_keys` → `continuity_applies`), not a
universe-level opt-in field: a field added speculatively is a field to support forever,
and there is no consumer asking for a `contract` universe to opt in. A universe outside
the genre is **refused by name** rather than silently returning an empty result — the same
shape as the refusal for a universe that does not validate, and the same principle
(BR-G12: absence is not approval).

| BR ID | Validator Rule | Source | Layer | Sev | Condition | Fixture | Status |
|---|---|---|---|---|---|---|---|
| BR-CT1 | manifest is extracted, not self-reported | `docs/ARCHITECTURE.md` § layer taxonomy; format spec `docs/CONTINUITY-MANIFEST.md` | 0 | block | A conformance run is requested against a manifest with no `provenance` block, a `provenance` that is not an object, or one missing any of `extractor`, `method`, `collected_at`. Rejected unread — no other layer runs | `test.continuity-unextracted-manifest` | ACTIVE |
| BR-CT2 | every active scene has a covering test | `docs/ROADMAP.md` § 9 | 2 | block | An active, non-stub scene in the spec graph has no test entry carrying its scene ID, or a manifest entry names a scene the plan does not contain | `test.continuity-uncovered-scene` | ACTIVE |
| BR-CT3 | every outcome maps to an assertion | structured outcome format spec (ROADMAP § 9) | 3 | block | An `expected_outcomes[]` entry's stable outcome ID appears in no test assertion. Every outcome is load-bearing ([ADR 0008](decisions/0008-every-outcome-is-load-bearing.md)) — there is no severity to exempt one | `test.continuity-unasserted-outcome` | ACTIVE |
| BR-CT4 | adversarial cases have negative tests | `docs/ROADMAP.md` § 9 | 3 | warn | A scene declaring `## When It Goes Wrong` cases has no covering test of `kind: adversarial` | `test.continuity-uncovered-adversarial` | ACTIVE |
| BR-CT5 | rules_in_effect NFR checks present | `docs/ROADMAP.md` § 9 | 3 | warn | A scene's `rules_in_effect` rule appears in no covering test's `nfr_checks[]` | `test.continuity-uncovered-nfr` | ACTIVE |
| BR-CT6 | stale eval_result is conformance unknown | `docs/ARCHITECTURE.md` § layer taxonomy | 3 | warn | The scene's latest `eval_result` records an outcome-block hash that no longer matches the scene — the conformance claim predates the current spec. Scope of the hash is `expected_outcomes` + `world_change` + `pass_threshold`, fixed permanently ([ADR 0006](decisions/0006-ratification-canonicalization.md); `meta.schema.yaml` § `outcome_block_canonicalization`) | `test.continuity-stale-eval` | ACTIVE |
| BR-CT8 | the declared pass_threshold is met | `docs/ARCHITECTURE.md` § layer taxonomy | 3 | block | A scene's covering tests were run and their pass rate is below the scene's declared `pass_threshold`. Fires only when the manifest carries a **non-empty** `results[]` — a collection-only manifest is reported as such, never as passing. `"results": []` counts as collection-only: the flag was a key-presence test, so an empty array reported `answered: [coverage, pass/fail]` while no scene could be judged, and the run presented as clean (BUG-16). Also fires when the manifest carries results but **none of a scene's covering tests has one** — the suite ran without them, so the threshold was never shown to be met; the check used to skip such a scene and report `pass` over it (BUG-A01). In that same non-collection-only run, any scene with an outcome no result judged is listed in `conformance_unknown`, and the report drops `pass/fail` from `answered` whenever `conformance_unknown` is non-empty | `test.continuity-threshold-unmet` | ACTIVE |
| BR-CT7 | LLM findings never block | `docs/ARCHITECTURE.md` § severity policy | 4 | block (meta) | A Layer 4 (semantic) finding is emitted at blocking severity — the report generator itself violates the determinism boundary | `test.continuity-semantic-severity` | GAP |

**BR-CT8 was added when Layer 3 was implemented, because the plan named the check and
no rule owned it.** The layer taxonomy has always said Layer 3 respects the scene's
declared `pass_threshold`, but the catalogue had no ID for it — so the one Layer 3 check
that answers *"does the suite pass?"* rather than *"does it cover?"* would have been
implemented against no rule, which is the drift the required sequence exists to prevent.
It fires **only when the manifest carries `results[]`**: a collection-only manifest can
answer coverage but not pass/fail, and reporting an unrun suite as passing is the same
class of error as a green run that checked nothing (BR-G12). A **partly** run suite is the
same error at smaller scale: a manifest whose results cover some scenes and not others is
not collection-only, so it used to claim `answered: [coverage, pass/fail]` and report
`pass` while some scenes had nothing judged (BUG-A01). A scene whose covering tests all
lack a result now blocks under this rule, and a scene with any unjudged outcome is named
as conformance unknown.

**Layers short-circuit.** A Layer 2 failure stops the run before Layer 3. Matching
assertions against a manifest whose scene references do not resolve produces noise rather
than findings — every outcome of an unresolvable scene would be reported unasserted,
burying the one reference error that caused it. This mirrors the validator's own rule
that Pass 3 is skipped when Pass 2 fails.

**The manifest `kind` vocabulary reuses `coverage_role`.** BR-CT4 has to know which
tests are negative tests, and `coverage_role` already answers exactly that question on the
spec side. A manifest-side vocabulary would be a second statement of the same distinction
— and would need a translation table between spec-side `adversarial` and
implementation-side `negative` forever, which is where the drift would live (ADR 0005).
One vocabulary, one registry (`enum_values.coverage_role`), **two enforcement points**:
Pass 1 checks node headers (BR-S16), Layer 1 checks the manifest, because a manifest is
not a node and Pass 1 never sees one. The checker reads the registry rather than restating
it, so a new coverage role is enforced in both places by adding it once.

**Prerequisite — SHIPPED (schema v1.13, Priority 7 slice 1).** BR-CT3 requires the
structured outcome format — every outcome carries a stable ID (`{scene-id}/o{n}`) in the
scene's `expected_outcomes[]` header array, and generated tests carry the ID they cover,
so traceability reduces to set arithmetic. That format now exists: the field is
documented in `meta.schema.yaml` § scene.expected_outcomes, the mechanical backfill tool
stamped IDs across the reference universes, and **BR-S20 enforces that the IDs are
well-formed and unique** — the join key the downstream capabilities read cannot silently
be malformed. The format is the additive, optional field its GAP status always described;
what remains GAP in this category is the *consumer* — the export, ledger, delta, and
matcher that read the IDs, sequenced across Priority 7 slices 2–5. Severity per outcome
and the telemetry binding are populated into the header in slice 2, alongside the
export that first consumes them.

---

## Gap Summary

Rules defined in authoritative sources where the validator check is not yet implemented or lacks a dedicated fixture:

| BR ID | Rule | Category | Blocking? | Path to Active |
|---|---|---|---|---|
| BR-S10 | character_state_after required with character_state | Schema | No (warn) | Pass 3 equivalent (BR-I14) is ACTIVE; Pass 1 check not yet implemented |
| BR-S11 | emotional vocabulary term valid | Schema | No (warn) | Pass 3 equivalent (BR-I16) is ACTIVE; Pass 1 check not yet implemented |
| BR-CT7 | LLM findings never block (Category 11) | Continuity | Yes (block, meta) | Planned capability, not implementation drift — specced in the self-model (`object.test-continuity`, `story.continuity-conformance`) before any code exists, per the required sequence. BR-CT1…BR-CT6 and BR-CT8 followed that path to ACTIVE in Priority 7 slices 1–3. BR-CT7 governs a layer that is now **deferred indefinitely** (2026-07-21): judging whether a covering test *meaningfully* exercises its outcome is an assessment of the downstream team's competence, and Story Complete says whether the spec is covered, not whether the covering work is any good. `module.test-adequacy` will not be registered. The rule stays GAP **on purpose** rather than being retired — it is the standing guard that if a semantic layer ever does ship, its findings can never block. `continuity_check.py` already reports `semantic_layer: not-run`, so the layer's absence is stated rather than inferred |

The two kinds of gap are different in nature: BR-S10/S11 are *implementation drift* (the
rule is enforced elsewhere; a duplicate check is missing), while BR-CT7 is
*planned capability* (the rule is catalogued and specced ahead of its implementation —
the documentation-first sequence working as intended). BR-S19 followed that same path
end to end: catalogued as GAP in PR #137, promoted to ACTIVE when the field, fixture,
check, and signer landed together.

**No blocking gaps remain from implementation drift.** All 13 previously-GAP rules (BR-S8, BR-I6, BR-I9, BR-I10, BR-I11, BR-I12, BR-I13, BR-I14, BR-I15, BR-I16, BR-IV4, BR-C3, BR-C4) were promoted to ACTIVE in the Goal #0 push. BR-S12 was DEPRECATED. BR-S14 and BR-S15 were added to enforce the character provenance fields and story structural fields respectively, closing the schema enforcement gap opened by commit 3adfff4 (which added authoring requirements without validator changes). BR-S15 enforces `character` and `scenes` as blocking; `story_type` is authoring guidance (its absence prevents INVEST checks but does not block Pass 1). Of the drift gaps, only BR-S10 and BR-S11 remain — their Pass 3 equivalents (BR-I14 and BR-I16) are fully implemented; the remaining gap is the Pass 1 schema-level duplicate check.

The one blocking gap that remains (BR-CT7) is planned capability, and its severity is a statement of what the rule *will* do once built, not a defect that is live today. *(Corrected 2026-07-21: this sentence still named BR-CT1, BR-CT2 and BR-CT3 after all three promoted to ACTIVE in Priority 7 slice 3 — the Gap Summary had not been updated alongside the Category 11 table it summarises.)* The distinction matters when reading this section: a blocking drift gap means the validator is failing to enforce something it claims to enforce; a blocking planned-capability gap means the rule has been written down before the code, which is the sequence working.

---

## Protected File Fence

The following files are authoritative sources for the rules above. A `PreToolUse` Claude Code hook blocks any `Write` or `Edit` call targeting these files without explicit per-call approval from the project owner.

```
nsm/meta.schema.yaml              — all schema rules, node types, integrity rules
nsm/meta.invest-gate.yaml         — INVEST gate specification
nsm/meta.spidr-gate.yaml          — SPIDR gate specification
nsm/meta.connection-types.yaml    — connection type semantics
nsm/meta.story-taxonomy.yaml      — story and scene type registry
nsm/meta.genre-profiles.yaml      — genre-level check overrides
nsm/meta.reasoning-modules.yaml   — reasoning module registry
nsm/meta.variable-injection.yaml  — variable injection rules
nsm/meta.domain-vocabulary.yaml   — canonical term definitions
nsm/meta.scalability-constraints.yaml — known risk registry
docs/PRINCIPLES.md                — foundational governance decisions
docs/BUSINESS-RULES.md            — this file
```

To request a change to a protected file, state the specific rule you are modifying, the before and after condition, and the test fixture that will validate the change.
