# Recommended Files for NotebookLM

This file lists the `.md` source files to upload to NotebookLM (or any document-aware AI tool) for constellation-level reasoning. YAML files and test fixture node files are excluded — they are machine-executable specs, not narrative sources.

---

## Tier 1 — Essential Context (upload these first)

These three files give NotebookLM the project framing, design principles, and governance rules. Without them, any other file is unmoored.

| File | Why |
|---|---|
| `CLAUDE.md` | Working rules, non-negotiables, session task recipes, file naming conventions |
| `docs/README.md` | Full conceptual explanation of SDD: node types, graph mechanics, quality gates, validation pipeline |
| `docs/ROADMAP.md` | Design decisions (closed and open), phase plan, schema evolution rationale, future modules |

---

## Tier 2 — The Living Spec (the product model)

These are the actual specification nodes. Together they constitute the product model across three constellations.

### Stories (the user journeys)

| File | Constellation |
|---|---|
| `app/stories/story.job-search-journey.md` | Career Compass |
| `app/stories/story.account-creation.md` | Career Compass |
| `app/stories/story.three-pigs-survival.md` | Three Pigs |
| `app/stories/story.first-week-with-plausible.md` | Plausible Analytics |

### Characters (the personas)

| File | Constellation |
|---|---|
| `app/characters/character.returning-student.md` | Career Compass |
| `app/characters/character.indie-dev.md` | Plausible Analytics |
| `app/characters/character.big-bad-wolf.md` | Three Pigs |
| `app/characters/character.first-pig.md` | Three Pigs |
| `app/characters/character.second-pig.md` | Three Pigs |
| `app/characters/character.third-pig.md` | Three Pigs |

### Objects (the capabilities)

| File | Constellation |
|---|---|
| `app/objects/object.job-matching.md` | Career Compass |
| `app/objects/object.match-explanation.md` | Career Compass |
| `app/objects/object.onboarding.md` | Career Compass |
| `app/objects/object.analytics-tracker.md` | Plausible Analytics |
| `app/objects/object.shelter.md` | Three Pigs |

### Rules (the world physics)

| File | Constellation |
|---|---|
| `app/rules/rule.response-latency.md` | Career Compass |
| `app/rules/rule.data-privacy.md` | Career Compass |
| `app/rules/rule.no-personal-data.md` | Plausible Analytics |
| `app/rules/rule.structural-integrity.md` | Three Pigs |

---

## Tier 3 — Technical Depth (add when exploring the validation layer)

These files are useful when the question is about the validation pipeline, test design, or schema evolution — not the product model itself.

| File | Why |
|---|---|
| `test/constellations/README.md` | Index of all 25 deterministic test fixtures with expected results |
| `app/scenes/scene.first-match-encounter.md` | Representative Career Compass happy-path scene |
| `app/scenes/scene.sparse-profile-first-match.md` | Representative Career Compass edge-case scene |
| `app/scenes/scene.wolf-challenges-brick-house.md` | Representative Three Pigs adversarial + edge-case scene |
| `app/scenes/scene.embed-tracking-script.md` | Representative Plausible onboarding scene with world_change |
| `app/scenes/scene.first-data-arrives.md` | Representative Plausible scene with typed world_change outcomes |

---

## What to Exclude

- **Test fixture node files** (`test/constellations/**/*.md` except the README) — minimal stubs with no narrative content; they clutter the corpus without adding signal
- **YAML files** (`process/meta.*.yaml`) — machine-executable specs; the prose in docs/README.md and ROADMAP.md explains what they contain
- **eval_result files** — immutable run records; not useful for narrative reasoning
- **Location files** (`app/locations/`) — useful for scene authoring but not for constellation-level reasoning; add selectively if querying about a specific location

---

## Suggested Query Starters

Once uploaded, these prompts work well:

- *"What is the Career Compass product? Summarise it for a non-technical stakeholder in three paragraphs."*
- *"What are the open design questions in the Career Compass constellation?"*
- *"What would happen to character.returning-student if the job-matching object returned zero results?"*
- *"Which stories are at risk of the SPIDR D dimension trigger? Explain why."*
- *"What is the difference between a scene precondition and a character gate?"*
- *"Explain the world_change mechanic and why it was added in schema v1.2."*
