# Story Complete — Changelog

All notable changes to the Story Complete validator, schema, and corpus.
Entries follow the section order: Added → Changed → Fixed → Removed.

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
- **53-fixture regression corpus** covering Passes 1, 2, 3, and 3L2 — all deterministic; run with `python nsm/validate.py --test`
- **B3b** `propp.location-transition-violation` (Pass 3, warn) — fires when a story's scene sequence visits a location with a lower Proppian spine ordinal than the preceding spine-annotated location; narrative genres (game-campaign, serialized-drama, episodic-comedy) only
- **B3c** `propp.acquisition-outcome-required` (Pass 3, warn) — fires when a core-journey story contains no scene with `outcome_type: signal` in its `world_change`; product-spec genre only
- **B3** `propp.sequence-violation` (Pass 3, block) — fires when a `follows_from` predecessor story has a higher Proppian spine ordinal
- **B1** `greimas.undeclared-actant-role` (Pass 3, warn) — rule referenced by a story not declared in the rule's `actant_roles`
- **B2** `greimas.opponent-without-mitigation` (Pass 3, warn) — rule plays Opponent with no `mitigation` field
- **B4** `cov.signal-reaction-symmetry` (Pass 3, warn) — story emits a `signal` outcome with no paired `explanation` outcome
- **B5** `genette.focalization-violation` (Pass 3, warn) — scene precondition references an object outcome absent from `exposes`
- **Pass 3L2** universe fixture assertion runner: `all_reference`, `field_unique`, `field_ordered`, `outcome_exists`, `outcome_absent`, `mutual_exclusion`, `complete_cluster`
- **Cross-story coherence** checks for `continuous` universes: closed entry conditions, unreachable entry conditions; suppressed for `episodic` genres
- **INVEST gate** (Pass 3): I, V, E, S, T criteria as structural checks
- **SPIDR gate** (Pass 3): P, I, D, R dimension proxies; 1-dim=inform, 2-dim=warn, 3+-dim=block
- **Genre profile system** with six registered profiles and `check_overrides` per profile
- **`--as-of <milestone>`** flag: simulate world state at a milestone boundary
- **Schema v1.4** field additions: `actant_roles` (rule), `spine_function` (location, story type), `outcome_type` (world_change entry), `exposes` (object)
- Proppian spine vocabulary in `meta.story-taxonomy.yaml`: five functions with ordinals and product analogies
- Emotion vocabulary `meta.emotion-vocabulary.yaml`: Junto Institute 3-level wheel

### Changed
- Validator (`nsm/validate.py`) refactored: split into `_node_io.py`, `_common.py`, `_pass1.py`, `_pass2.py`, `_pass3.py`, `_pass3l2.py`; `validate.py` is now the orchestrator and CLI entry point only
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
- Universe fixture assertion framework spec (3L2)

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
