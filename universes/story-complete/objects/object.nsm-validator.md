```json
{
  "id": "object.nsm-validator",
  "type": "object",
  "version": "1.14",
  "status": "active",
  "owned_by": "story-complete-team",
  "outcomes": {
    "unreadable-node-rejected": "a file the naming convention declares to be a node — a node prefix on its filename — that carries no parseable JSON header is a blocking Pass 1 failure naming the file and the parse error; it is never dropped from the graph, because a node the loader silently discards is governed by no rule at all",
    "duplicate-node-id-blocked": "two node files in one universe declaring the same id are both kept, and Pass 1 blocks on the later one naming both files; the id is the graph's primary key, so keying on it with no collision guard let one file silently replace the other — its world changes, preconditions and connections gone with no diagnostic (BR-S22)",
    "malformed-reference-shape-blocked": "a scene whose primary_character, location or object is not a string, whose secondary_characters holds a non-string, or any node whose context_refs is not an object of string IDs is a blocking Pass 1 finding naming the field, not a traceback; later passes use these values as dictionary keys, so the shape has to be checked before they run (BR-S23)",
    "unreadable-registry-rejected": "a meta file that fails to parse halts the run naming the file and the failure; it is never read as an empty registry, because a registry that silently reads empty does not skip a check — it disables one while the universe reports clean",
    "version-reported": "the engine reports the version of itself that is running and the schema version it enforces; the guarantee that an author's machine and the merge gate run identical logic is unfalsifiable if neither can be asked which version it is",
    "validation-passed": "all enabled passes return green; no blocking failures and no warnings; universe is structurally valid — a run whose only findings are informs passes, because an advisory reports an opportunity rather than a defect",
    "validation-warned": "all enabled passes complete; at least one warning; no blocking failures; universe is valid with noted issues",
    "advisory-reported": "a finding that names an opportunity rather than a defect is emitted as an inform: it prints as [INFO], is reported separately from warnings, and colours neither the pass result nor the exit code",
    "validation-failed": "at least one pass returns a blocking failure; universe is structurally invalid",
    "contradiction-flagged": "Pass 3 has detected at least one unresolved contradicts connection and reported it at the severity set by the genre profile",
    "engine-installed": "the engine is installed from a pinned version into a repository that does not contain it, exposing nsm-validate, nsm-context, and nsm-serialize as commands that operate on the working repository's universes",
    "merge-gate-enforced": "a pull request carrying a blocking finding cannot be merged — validation runs in the CI runner and reports a required status check, so an unresolved contradiction is structurally unmergeable rather than merely discouraged",
    "gate-drift-detected": "a divergence between what a gate spec declares and what the gate code enforces fails the build — every Pass 3 gate issue carries the rule_id declared in the meta file, and severity is read from the meta file rather than restated in code",
    "universe-root-resolved": "the engine locates the universes it governs without dictating the repository's layout — a spec repo may declare universes_root in .story-complete.toml, and a root that is declared but absent is a blocking failure rather than a run that silently validates nothing",
    "signatures-not-verified": "ratification is disabled (BR-S19): a ratified block is accepted but never verified, so editing a signed node is not a finding; a universe carrying any ratified block receives one Pass 1 inform naming how many and saying they are not checked — a signature nothing verifies must not read as an approval something verified",
    "outcome-id-malformed-blocked": "a scene expected_outcomes[] entry whose id is not of the form {scene-id}/o{n}, or that duplicates another entry's id in the same scene, is a blocking Pass 1 failure — the stable outcome ID is the join key every Continuity capability reads, so a malformed or colliding key makes the join silently wrong (BR-S20); the field is optional, so an absent expected_outcomes block is not a finding",
    "telemetry-coverage-reported": "a product-genre universe reports the proportion of expected outcomes carrying a telemetry binding as a single universe-level inform, naming the flag that lists the unbound ones — an uninstrumented outcome is a coverage fact rather than a graph defect, so it never becomes one finding per outcome (ADR 0008); genres that do not model a running product suppress the check entirely",
    "duplicate-rule-id-blocked": "two rows of the business-rule catalogue claiming the same BR ID halt the coverage check naming the ID and every row that claims it — a BR ID is an identity, and parsing identities into a set merges duplicates instead of colliding them, so the catalogue documents two rules while the report counts one and the run stays green (BR-G17)",
    "empty-run-refused": "a run that found no universe to validate exits with the engine-misconfigured code naming the root it searched, and a directory under that root that yielded no nodes is reported by name beside the universes that did validate; a run scoped to one named universe or one explicit path that yields no nodes exits with the same code — every entry point that produces a verdict states how much it covered, so a green result can never mean nothing was loaded (BR-G19)"
  },
  "exposes": ["validation-passed", "validation-warned", "advisory-reported", "validation-failed", "unreadable-node-rejected", "unreadable-registry-rejected", "version-reported", "contradiction-flagged", "engine-installed", "merge-gate-enforced", "universe-root-resolved", "signatures-not-verified", "outcome-id-malformed-blocked"],
  "tags": ["story-complete", "product-governance"],
  "connections": {
    "scenes": [
      "scene.pass1-passed",
      "scene.pass2-passed",
      "scene.pass3-passed",
      "scene.telemetry-validated",
      "scene.universe-fixture-passes",
      "scene.contradiction-flagged"
    ],
    "rules": ["rule.determinism-boundary"]
  }
}
```

# Object: The NSM Validator

## What This Does

The NSM validator is `nsm/validate.py`. It reads all `.md` node files from a universe directory, parses their JSON headers and prose, constructs the universe graph in memory, and runs up to four deterministic validation passes.

**Pass 1 — Schema Conformance.** Every node's JSON header is checked against its type schema in `nsm/meta.schema.yaml`. Required fields must be present. Values must be from the allowed set. ID prefixes must match the node type. Failure is blocking. **Ratification signatures are not verified** — BR-S19 was disabled on 2026-09-24, because source control and a reviewed pull request already record who approved what. A `ratified` block is still accepted, so a node that carries one validates normally even after an edit. A universe carrying any receives one inform saying how many and that they are not checked, because accepted input that is not enforced has to say so (ADR 0002). Pass 1 also enforces the stable outcome ID contract (BR-S20): where a scene declares the optional `expected_outcomes[]` header array, each entry's `id` must be `{scene-id}/o{n}` and unique within the scene — the stable ID is the join key every Continuity conformance capability reads, so a malformed or colliding key blocks before it can silently corrupt a coverage or delta computation downstream.

**Pass 2 — Reference Resolution.** Every string ID in every `connections` block must resolve to an existing node file. Typed preconditions (`{ source, outcome }`) must resolve — the source node must exist and must declare the named outcome in its `world_change[]` or `outcomes{}` map. Failure is blocking. **Draft node suppression:** nodes with `status: draft` skip all outgoing reference checks in Pass 2 — broken references and incomplete connections are expected while content is in progress. Active stories may reference draft scenes silently (normal working state). Draft stories still have their `scenes[]` checked for stub-target policy.

**Retirement (BR-DP2):** an `active` node holding a structural reference to a `deprecated` node warns. This is the companion to the Pass 3 exclusion below and the thing that makes it safe: excluding retired nodes from semantic checking silences every check that would have noticed something still pointing at them, so without this, marking a node retired would quietly retire the findings about everything depending on it. The rule is that retirement is not complete until nothing active references the node, and these warnings are the burn-down list. Warn, never block — blocking would require every reference to be gone *before* the node could be marked retired, and that window is exactly when the node's status is lying about what the product still does. A deprecated node referencing another deprecated node is consistent retirement and is silent.

**Pass 3 — Semantic Graph.** Precondition satisfiability, coverage checks (objects with no scenes, characters in no story, rules unreferenced), INVEST and SPIDR quality gates, cross-story coherence, genre-specific narrative integrity checks (Greimas, Propp, Dramatica, Genette), arc health checks (DEEP framework: stub foundational stories, unestimateable scope, undefined execution sequence), telemetry/instrumentation checks (every `telemetry.event` referenced in a structured `expected_outcomes` or story `success_criteria` resolves to `nsm/meta.instrumentation-registry.yaml`; observability is reported as a universe-level coverage number rather than one finding per outcome, and only for genres that model a running product (ADR 0008); `--telemetry-gaps` lists the unbound outcomes behind the number), and the `contradicts` connection check. Severity per check is defined by the universe's genre profile. **Draft node suppression:** nodes with `status: draft` are excluded from the active partition in Pass 3 — they do not participate in coverage checks, precondition satisfiability, or any semantic check. Stories whose `scenes[]` contains a draft scene are deferred from Pass 3 (per-story deferral, not a universe-wide skip).

**The graph is what checks read.** Pass 3 builds a `UniverseGraph` once per run — nodes plus typed adjacency, derived from the parsed files and never persisted. Markdown remains the source of truth; the graph is what it deserializes into, and if the two disagree the files win. Checks receive the graph rather than a raw node dict, which is what makes the lifecycle suppression below structural rather than advisory: a check cannot operate on a partition it did not ask for, because there is no unpartitioned dict to reach. Traversal (`reachable_from`, `ancestors`, `find_cycle`) is generic over edge type, so a structural question is asked once rather than re-derived per check — and cannot be answered for one node type while being silently unasked for another.

**Lifecycle suppression (BR-ST6, BR-DP1):** `stub` and `deprecated` nodes are excluded on the same reasoning — a stub declares intent, a retired node declares history, and neither declares behaviour. The exclusion runs in **both directions**, which is the whole of it: an excluded node is not *held to* a check, and it does not *satisfy* one for anything still live. A retired object no longer needs a scene; a retired scene no longer counts as coverage for an active object. Leaving `deprecated` out of this partition produced both failures at once, and the second was silent — a live capability whose only scene had been retired read as fully covered. Retirement also stops inflating universe-level coverage numbers: a retired scene's expected outcomes leave the telemetry denominator, so instrumentation coverage measures the live product rather than everything the product has ever done.

**Pass 4 — Universe Fixture Assertions.** Universe-level invariants declared in the `universe.` node are evaluated against live node files. Assertions are deterministic field-level checks: `outcome_exists`, `all_reference`, `field_ordered`, `field_unique`, `mutual_exclusion`, `complete_cluster`, `outcome_absent`.

## What Counts as a Node

The filename decides. A file whose name carries a node prefix — `scene.`, `character.`, `location.`, `object.`, `story.`, `arc.`, `rule.`, `condition.`, `eval_result.`, `universe.` — is a node, and its JSON header must parse. A file whose name carries no prefix is not a node and is never checked: `README.md` and planning documents live beside node files and must stay invisible, whatever they contain.

The discriminator is the name rather than the content, and that choice is load-bearing in both directions. Deciding by content — "does it contain a ` ```json ` block?" — would make a README carrying a JSON example into a broken node, and would leave `scene.foo.md` with a truncated header invisible. The second is the defect: the naming convention is what declares intent, so a file named like a node is one, and a file named like a node that cannot be read is broken rather than absent.

A node file that cannot be parsed is a blocking Pass 1 failure naming the file and the parse error (BR-S18). It is never dropped. Dropping it was the old behaviour and it failed in two ways. An unreferenced broken node was **silent**: an author wrote a scene with one trailing comma, ran the validator, and was told the universe was clean — the scene did not exist to the tool. A referenced broken node was worse than silent, it was **wrong**: Pass 2 reported `referenced node 'scene.x' does not exist in the universe` against every innocent file that pointed at it, while the file sat on disk and the broken one went unnamed.

The same rule governs a node that reads perfectly but claims an identity another file already holds (BR-S22). The loader keys the graph on `id`, and for a long time it did so with no collision guard: of two files declaring `scene.x`, the later one in path order won and the earlier one left the graph entirely. Nothing reported it. The most common way to get there is ordinary — copy a node file, edit the prose, forget the `id`. Both files are now kept and Pass 1 blocks, naming both. Blocking is the only honest answer: two files claiming one identity is not a state any later pass can reason about, and choosing one on the author's behalf is how a node goes missing. The outcome IDs inside a scene and the `test_id`s in a Continuity manifest already had this guard; the graph's own key was the one that did not.

The same rule governs a header value that is the wrong shape. Passes 2-4 use `location`, `object`, `primary_character`, `secondary_characters` and `context_refs` as dictionary keys, so a list or an object there used to end the run with a `TypeError` and no field name (BR-S23). Pass 1 now blocks on the type, naming the field, and the later passes are skipped, so they can rely on the shape. Whether the ID exists stays Pass 2's job.

The same rule governs the registries. A meta file that fails to parse halts the run naming the file (BR-G16); it is never read as an empty registry. That direction is the more dangerous of the two, because a registry that reads empty does not skip a node — it disables a check, and the universe reports clean without it.

## Severity Levels and What They Colour

Every finding carries one of three severities, and each has a different relationship to the result (BR-G14).

**`block`** — a defect. The pass reports FAIL, the run exits non-zero, and the CI status check goes red. This is the merge gate.

**`warn`** — a question the author should answer. The pass reports WARN. The exit code is unaffected: a warn is a question, and CI is the wrong place to force an answer to one.

**`inform`** — an opportunity, not a defect. It prints as `[INFO]`, is reported in its own bucket separately from warnings, and colours nothing: not the pass result, not the overall result, not the exit code. A run whose only findings are informs is a **pass**.

The third level is what keeps the second one meaningful. An inform is emitted precisely where no action is required — the SPIDR 1-dimension signal says so in its own text — and several are guaranteed by construction rather than by authoring: a universe declaring `universe_role: self-model` or `test-fixture` always receives its role INFORM, and that reminder is required to stay. When an inform coloured the result, those universes could never report green, and neither could `three-pigs`, whose only findings are two advisories. A warn that an author has no way to clear is one they stop reading, and once they stop reading it they stop reading the warns beside it that did mean something. Suppressing the advisory would have cost the information; letting it colour the result cost the signal. Reporting it separately costs neither.

This is the same rule as BR-G12 seen from the other side. There, a run that checked nothing must not report success — silence must not overstate the guarantee. Here, a run that found nothing actionable must not report a warning — noise must not understate it. Both say the result has to mean what it says.

## Genre-Aware Pass Execution

Every validation run is genre-aware. The validator reads the universe node's `genre` field, loads the matching profile from `nsm/meta.genre-profiles.yaml`, and adjusts check severity before running Pass 3. The same check that is `blocking` in `product-spec` may be `warning` or `suppressed` in `episodic-comedy` or `game-campaign`. The genre profile is the source of truth for all severity overrides; the code enforces whatever the profile declares.

**`--genre-report` flag:** Emits a table showing every `check_override_keys` entry with its registry default, the profile's override value, and the effective severity for the target universe. Requires `--universe` or `--path`. Output appears before the pass results in text mode; added as a `genre_report` array per universe in JSON mode.

**`--perspective <tag>` flag:** Activates tag-based node filtering. When the target universe declares `scoped_overlay: true`, only nodes tagged with `<tag>` (plus the universe node) are included in the validation run. Nodes that do not carry the tag are excluded before any pass runs. Designed for large universes where stakeholders need a scoped view — for example, validating only the player-facing portion of a game-campaign universe without loading DM-only material. If the universe does not declare `scoped_overlay: true`, the flag has no effect and a warning is emitted to stderr.

## Distribution — the Installable Engine

The validator is packaged (`pyproject.toml`) and installs from a pinned git tag into a repository that does not contain it. Installing exposes three commands — `nsm-validate`, `nsm-context`, `nsm-serialize` — which operate on the universe root of whatever repository the author is standing in.

This is what makes the spec repository possible: a team authors universes in their own repo, with no copy of the engine inside it. The alternative — vendoring the engine into every spec repo — produces one drifting copy per team and makes a validator fix something that has to be hand-carried.

## Locating the Universe Root

The engine governs products that already exist, and a product that already exists already has a directory layout — one its own tooling refers to. Requiring every adopting repo to restructure itself to suit the validator is an adoption tax paid before the tool has demonstrated any value, and it is the kind of tax that decides whether a governance tool is adopted at all.

So the universe root is **resolved, not assumed**, in this order:

1. `--path <dir>` — an explicit universe directory, overriding everything below.
2. `universes_root` in `.story-complete.toml`, found by walking up from the working directory to the repository root. The value is a directory relative to that file.
3. `universes/` beside the engine — the in-repo case, where the engine sits next to the universes it validates.
4. `universes/` under the working directory — the installed case, where the engine lives in site-packages and the universes belong to the repo the author is standing in.

Only the **anchor** is configurable. The structure beneath it is not: a universe root contains one directory per universe, and each of those contains `characters/`, `locations/`, `objects/`, `scenes/`, `stories/`, and `rules/`. The folder structure is the ontology, and an ontology that each repo may rename is not one.

**The failure mode is the rule (BR-G12).** A declared root that does not exist — or that escapes the repository — is a blocking failure. The engine never falls back to a default when an explicit declaration fails to resolve, and never reports success on a run that found no universes. A validator that quietly checks nothing is worse than one that is absent, because the author believes they were checked. The same resolution is shared by the CLI, the editor hook, and the pre-commit hook, so all three agree on what they are governing. The pre-commit hook asks the engine for the root's path relative to the repository (`nsm-context root --relative-to`) rather than computing it, blocks the commit if the engine cannot answer, and validates the universes a commit *deletes from* as well as those it adds to or changes — a commit that only removes a node is the one that breaks a reference.

**And the same rule one layer in (BR-G19).** Resolving the root is not the same as finding anything under it. The sentence above — *never reports success on a run that found no universes* — was true of the declared root and false of the default one: an empty `universes/` passed the existence check, the loop ran zero times, and the run printed nothing and exited 0. `action.yml` issues exactly that command when no universe is named, so a spec repo could hold a required status check that was green over no nodes. The verdict now states its own scope. **No universe yielded a node** exits with the engine-misconfigured code, naming the root that was searched — the same answer as an unresolvable root, because it is the same question unanswered. **A directory under the root that yielded no nodes** is named as a warning beside the universes that did validate, because a half-empty root is a repository problem and a wholly empty one is a configuration problem, and the two need different fixes. Neither state is allowed to be silent.

**Every entry point, not one of them.** The rule first landed on the all-universes run only. `--universe X` and `--path X` over a directory holding no node files still printed four green passes and `Overall: PASS` — and the merge gate runs the `--universe` form whenever a universe is named, which is the documented usage. A fix that reaches one branch and not its siblings leaves the hole exactly where the gate is. All three entry points now go through one guard: a named universe or an explicit path that yields no nodes exits with the engine-misconfigured code, naming what it searched, and a parametrised check runs every entry point against an empty directory so a new one cannot ship without the guard.

Pass 1–3 depend on nothing but the Python standard library and PyYAML. That constraint is deliberate and load-bearing: the local tier has to install and run on an engineer's machine with no Docker, no service, and no network call. The MCP server's dependencies are an optional extra, so a spec repo that only validates never installs them.

Version pinning is mandatory, not advisory. Validator behaviour is tied to the schema version, so an unpinned engine lets a node validate clean locally and fail at the merge gate with no way to tell which run is correct. The pin is what guarantees the author's machine, the pre-commit hook, and the CI runner execute identical logic. The release policy is in `docs/VERSIONING.md`.

The regression fixtures ship inside the package, so a consuming repo can prove its pinned engine behaves as released. The golden fixtures are the exception: they assert against this repository's reference universes, which are content rather than engine and are not shipped. They report `SKIP` under an installed engine rather than validating whatever `universes/` happens to be in the working directory — a fixture that silently asserts against the wrong content produces a result that means nothing.

## Gate Drift — the Spec and the Code Cannot Disagree

The INVEST and SPIDR gates exist twice: as specifications (`meta.invest-gate.yaml`, `meta.spidr-gate.yaml`) and as implementations (`_pass3_invest.py`, `_pass3_spidr.py`). Two statements of the same rule is two places for the rule to be, and nothing in the framework previously checked that they agreed. They have already disagreed once — the taxonomy incident of May 2026 left three files inconsistent for weeks with no automated detection.

A documented rule that is not enforced is worse than a rule that does not exist, because authors trust it. A rule enforced but not documented is worse still: it fails a build for a reason nobody can look up.

The gates now share one identity. Each `pass_3_rules` entry in the meta file declares an `id` and a `severity`. Every `Issue` the gate code emits carries that same `rule_id`, and takes its severity from the meta file rather than restating it in Python. The meta file is the source of truth; the code reads it.

That makes divergence catchable, which is the point — the drift check (BR-G11) asserts three-way agreement:

1. Every rule declared in a gate spec is emitted by the gate code (nothing documented but unimplemented).
2. Every gate rule the code emits is declared in a gate spec (nothing enforced but undocumented).
3. Every declared rule is exercised by at least one regression fixture (nothing implemented but untested).

Genre profiles may still override the severity of the three rules that declare an override key. The override key itself must exist in `meta.genre-profiles.yaml` — a profile cannot override a check that does not exist, and a check cannot claim an override key that is not registered.

The third of those agreements only holds if a BR ID means one rule (BR-G17). The coverage check reads the catalogue's IDs into a set, and a set does not collide duplicates — it absorbs them. Two rows claiming the same ID become one rule that has inherited the other's fixture, so the report says covered and nothing exercises it. Nothing about that is visible: the run is green, and the only symptom is a total that drops. It is the same shape as BR-S20 one level down — there a duplicate outcome ID makes the test↔outcome join silently wrong, here a duplicate BR ID makes the rule↔fixture join silently wrong. A duplicate is now fatal at parse time, naming the ID and every row that claims it.

## The Merge Gate

The composite GitHub Action (`action.yml`) runs the validator as a required status check on every pull request against a spec repository. It checks out the repo, installs the engine at a pinned version, and runs `nsm-validate` **in the runner**. There is no hosted service, no API key, and no universe content transmitted anywhere — the engine is a package the runner downloads like any other dependency.

The gate is where enforcement actually lands. Local hooks are prevention, and prevention is bypassable: `--no-verify` skips a pre-commit hook, and an edit made in a tool with no hooks installed never meets one. The merge gate runs on infrastructure the author does not control, which is what makes it the layer nobody can route around. This is the difference between the graph being a convention the team agrees to follow and the graph being something they cannot violate. Prevention still has to be honest within its reach. The pre-commit hook validates the staged snapshot, the content the commit will actually record, for every universe the commit touches, including one a node was moved out of. The editor hook shows its blocking findings to the author, and when it could not validate at all it says so instead of passing quietly: a hook that cannot check and reports clean is worse than no hook, because it teaches the author to trust a silence.

The check inherits the validator's own exit semantics: blocking findings fail it; warnings do not. A warn is a question, and CI is the wrong place to force an answer to one. The consequence is that an unresolved `contradicts` edge — a blocking finding — makes a pull request unmergeable. That is the intended behaviour, and it is the enforcement mechanism behind `rule.contradiction-must-resolve`.

The workflow alone only reports. Branch protection, marking the check required, is what stops the merge. A spec repo that copies the workflow but never ticks that box has a red X anyone can click past.

The engine is installed from a wheel published as an immutable release asset, not from a git tag. A tag can be moved; if it ever is, every runner silently installs different validator logic under a name that promises it has not changed — which breaks the guarantee that an author's machine and the merge gate execute identical code. The release workflow refuses to publish when the tag and the packaged version disagree. It also never overwrites a published wheel: a re-run against a tag that has since moved fails instead of replacing the asset every pinned spec repo installs.

## What It Does Not Do

The validator does not evaluate prose quality. A scene whose prose is vague, generic, or narratively incoherent passes all four passes as long as the structure is correct. Prose quality is the domain of Pass 4 (LLM reasoning modules, registered in `nsm/meta.reasoning-modules.yaml`) and of the spec-author's own review.

The validator does not fix issues. It reports them with specific node IDs, field paths, and reasons. The spec-author returns to `location.authoring-environment` to address them.

The validator does not call external APIs. Every pass is deterministic. Pass 3.5 (constrained LLM for prose preconditions) is available but is a separate invocation, not part of the standard pipeline. The determinism boundary is enforced by `rule.determinism-boundary`.

## What It Depends On

The NSM validator depends on the universe graph (`object.universe-graph`) as input and the node schema (`object.node-schema`) as the definition of validity. Neither dependency is declared in `depends_on` — the validator is the evaluator of both, not a consumer in the product sense.

## Connections

`object.nsm-validator` is exercised in Pass 1, Pass 2, Pass 3, and Pass 4 scenes. It is governed by `rule.determinism-boundary` — every validation pass must be deterministic; no LLM calls are permitted inside the standard pipeline.
