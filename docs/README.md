# Story Complete

A specification system where the graph emerges from the narrative.

> **Change history:** [`CHANGELOG.md`](CHANGELOG.md)

---

## The Concept

User stories have always been narrative: *"As a character, in a context, I want to do something so that an outcome occurs."* Story Complete takes that metaphor seriously throughout the entire specification system — not just at the requirements layer, but at the level of how nodes are authored, how they connect, and how quality is assessed.

In Story Complete, every specification artifact is a markdown file. Characters, locations, objects, scenes, stories, and arcs are first-class nodes. The graph that connects them is not a schema imposed on top — it emerges from the narrative relationships already present in the stories themselves.

**The central premise:** if you cannot tell a coherent story about how your product works, the spec has a gap. Narrative incoherence is a higher-order defect detector than any structural rubric.

The scene graph is a **Narrative State Machine**: each scene is a state transition, its `preconditions` are the guard conditions, and its `world_change` is the transition output. A story is a named path through that machine from `entry_conditions` to the resolution scene. An orphaned scene is a state the machine can reach but that no story path traverses — a gap the integrity checker surfaces automatically.

---

## Specification Engineering

**Specification Engineering** is the application of software engineering discipline to the specification itself — not to the code, not to the tests, but to the spec.

Software engineering solved document chaos long ago: version control, schemas, linters, coverage requirements, deterministic pipelines. Specification practice never followed. PRDs are still prose documents stored in wikis, validated by human re-reading. They have no schema, no integrity checks, no coverage metric, no build step. They are documents. They are not engineered.

Story Complete treats the specification as an engineering artifact:

| Software Engineering | Specification Engineering |
|---|---|
| Source code in version control | Spec nodes in version control |
| Type system and schema | JSON front-matter schema (Pass 1) |
| Linker / reference checker | Graph reference resolution (Pass 2) |
| Static analysis | Semantic graph integrity (Pass 3) |
| Test coverage | Node coverage — objects, characters, rules |
| Failing tests block merge | Unresolved contradictions block merge |
| Deterministic build pipeline | Passes 1–3 always deterministic |
| Bounded AI-assisted analysis | Pass 4 reasoning modules (on-demand) |

The Narrative State Machine is the runtime. The validator is the compiler. A scene with an unsatisfiable precondition is a type error. An orphaned scene is dead code. A `contradicts` connection is a failing test that blocks merge. The pipeline does not generate artefacts — it validates the specification itself, before a line of code is written.

---

## Why Stories, Not Documents

Traditional PRDs fail in predictable ways:

| Failure Mode | Why It Happens |
|---|---|
| Acceptance criteria drift | Embedded in PRDs — no shared ownership |
| Personas ignored at decision time | Too thin to resolve real design questions |
| NFRs treated as footnotes | Not structurally connected to the features they govern |
| Nobody reads the spec | Documents optimized for writing, not for being read |
| Missing context kills hand-offs | PRDs say *what*, rarely *where* or *who exactly* |

Story Complete addresses each of these through structure, not process:

- **Acceptance criteria** become *scenes* — narrative interactions with explicit outcomes. The scene *is* the fixture. No separate fixture files.
- **Personas** become *characters* — rich narrative files that resolve design decisions because you know the person well enough to answer on their behalf.
- **NFRs** become *world rules* — constraints that are true everywhere in the story-world, declared once, enforced across all scenes that take place within it.
- **The spec is read** because it is written to be read. Review fatigue disappears when the document is a story.
- **Context is the location** — a first-class node type that was missing entirely from prior approaches.

---

## Node Types

```
character.    Who inhabits this world
location.     Where interactions occur
object.       What characters interact with
scene.        A single interaction: character + location + object + outcome
story.        A sequence of scenes forming a user journey
arc.          A sequence of stories forming an epic (optional)
rule.         A world rule — always true, governs all scenes
condition.    A named world state — a reusable boolean predicate
eval_result.  An immutable record of a scene evaluation run
universe.     A governance node — genre declaration and universe-level assertions
module.       A bounded LLM reasoning call (registered, versioned)
meta.         System-level governance nodes
```

Each is a markdown file with a JSON front-matter block for machine parsing. The narrative body is free-form prose.

### The Cast: `character.`

A character is a user, stakeholder, or system actor. Not a bullet-point persona card — a person. Written with enough depth to answer the question: *"What would this character do if the system showed them X?"*

Characters carry:
- Backstory and prior experience (the context that makes their goals make sense)
- Voice and mental models (how they interpret what they see)
- Specific fears and anxieties (what makes them abandon a flow)
- The anti-character (who they are *not*, to prevent scope creep)

The richness is the point. A designer facing an ambiguous decision should be able to read the character file and know the answer.

### The World: `location.`

A location is a context, system state, or environment where an interaction occurs. This node type was absent from earlier approaches and its absence showed: user stories without locations are floating.

Locations define:
- What is present and possible here (objects available, actions permitted)
- How you arrive (what must be true to enter this location)
- How you leave (what transitions out)
- The atmosphere (the UX context — what the character is feeling when they arrive)

A location is not a page or a screen. It is a state of the world. Two different screens in the same system state are the same location. The same screen in two different system states is two different locations.

### The World: `object.`

An object is a feature, capability, or artifact that characters interact with. It defines what the system *can do*, not how it does it. Objects replace feature PRDs.

Objects carry:
- What they do (one capability — the Single Responsibility constraint is still enforced, now through narrative: an object that does two things produces incoherent scenes)
- What they depend on (other objects that must exist first)
- What rules govern them (world rules that apply)

### The Narrative: `scene.`

A scene is the atomic unit of Story Complete. One character, one location, one object, one outcome. The scene is written as narrative, but its structure is formally declared:

- **Setup** — the character's state entering the scene (replaces `input_fixture`)
- **Interaction** — what happens
- **Expected outcomes** — what a successful scene produces (replaces `assertions`)
- **When it goes wrong** — edge cases as story beats (replaces adversarial fixture cases)

The scene *is* the eval. No separate fixture file. No disconnected assertion list. The test case is the story — if you can read it and follow it, you can run it.

### The Narrative: `story.`

A story is a sequence of scenes forming a complete user journey — a through-line from a character's initial state to a resolved outcome. Stories are the unit of review. A story should be readable end-to-end in one sitting.

Stories declare their connections explicitly. These connections form the graph.

### The Epic: `arc.` (optional)

An arc is a sequence of stories. Use arcs when multiple user journeys share a character development through-line or when phase boundaries need to be explicit. Arcs are optional — small universes do not need them.

### The Physics: `rule.`

A world rule is a constraint that is true everywhere in the story-world. Rules replace non-functional requirements. They are declared once, referenced by the scenes and locations they govern, and enforced as world physics rather than feature footnotes.

Rules carry a measurable assertion (p95 latency < 2000ms), a consequence if violated (scene fails), and a mitigation (what the system does when physics break).

### The State: `condition.`

A condition is a named, reusable world state — a boolean predicate about the story-world. Conditions promote inline precondition strings to first-class nodes when a state is shared across multiple scenes, requires a full narrative explanation, or needs its own satisfiability tracking.

A condition is a pure predicate: either true or false. It is not a scene. It declares what satisfies it (`satisfied_by`) and what violates it (`violated_by`), which allows the integrity checker to trace state flows through the graph.

Simple single-use conditions may remain as inline strings in a scene's `preconditions` array. Author a condition node when the same state appears as a precondition on more than one scene.

### The Evidence: `eval_result.`

An eval_result is an immutable execution record for a scene evaluation run. It records which scene was run, what the fixture inputs were, which expected outcomes passed and which failed, and the overall pass rate against the scene's declared `pass_threshold`.

Once recorded, an eval_result is never edited. A new run produces a new node. The node ID encodes the scene ID and run date for traceability: `eval_result.{scene-id}-{YYYY-MM-DD}-{run-index}`.

---

## Node File Format

Every node is a markdown file. The JSON front-matter block comes first, in a fenced code block. Everything after the closing fence is narrative prose.

````
```json
{
  "id": "scene.first-match-encounter",
  "type": "scene",
  "version": "1.0",
  "status": "draft",
  "primary_character": "character.returning-student",
  "location": "location.job-results-page",
  "object": "object.job-matching",
  "connections": {
    "follows_from": ["scene.profile-completion"],
    "rules_in_effect": ["rule.response-latency"]
  }
}
```

# Scene: The First Match Encounter

[Narrative prose begins here...]
````

The JSON block is machine-parseable. The prose is human-readable. Never infer a schema from an example — always read `nsm/meta.schema.yaml`.

### Variable Injection

Prose sections may reference structured field values from connected nodes using `{{scope.field.path}}` tokens. The resolver reads the referenced node's JSON header at render and validation time.

| Scope | Resolves from |
|---|---|
| `{{self.*}}` | Current node's own JSON header |
| `{{character.*}}` | The character node declared in the header |
| `{{location.*}}` | The location node declared in the header |
| `{{object.*}}` | The object node declared in the header |
| `{{preconditions.N.*}}` | Nth entry in the preconditions array |
| `{{connections.*}}` | The current node's connections block |

Unresolved variables block merge. Additional scopes can be declared via `context_refs` in the header. See `nsm/meta.variable-injection.yaml` for the full spec.

---

## The Emergent Graph

The graph in Story Complete is not defined by a schema of reference fields. It emerges from the narrative connections between nodes. Connections are declared in a `connections` block in each file and have types that carry meaning:

| Connection Type | Meaning | Example |
|---|---|---|
| `follows_from` | This scene/story is caused by another | Scene B follows from Scene A |
| `leads_to` | Informational inverse of `follows_from`, declared from the enabling side | Scene A leads to Scene B |
| `contrasts_with` | Same situation, different character or outcome | Sparse-profile scene contrasts with full-profile scene |
| `runs_parallel_to` | These stories happen simultaneously | Onboarding and data ingestion run in parallel |
| `shares_character` | Same character appears in another story | The returning student appears in both search and explanation stories |
| `shares_location` | Same location appears in another story | Job results page appears in multiple journeys |
| `shares_object` | Same object appears in another story | The job-matching object is central to three stories |
| `contradicts` | These two scenes cannot both be true | Triggers mandatory review — this is a spec conflict |
| `foreshadows` | This node sets up a planned future node | Onboarding foreshadows career-path exploration |
| `satisfied_by` | Which scenes make this `condition.` node true | `condition.all-artifacts-held` satisfied by `scene.artifacts-assembled` |
| `violated_by` | Which scenes invalidate this `condition.` node | Optional — a condition never invalidated declares none |
| `rules_in_effect` | Which world rules govern this scene | Scene declares `rule.response-latency` governs it |

Connections of type `contradicts` are the most valuable. A contradiction between two scenes is not a bug in the spec system — it is the spec system working. A contradiction reveals a design decision that has not been made. Making it visible forces the decision.

---

## Directory Structure

The folder structure is the ontology. Each subfolder corresponds to one node type. An LLM or reviewer dropped into any folder immediately knows what kind of specification node they are reading.

```
docs/                                ← documentation
  README.md                          ← this file
  AUTHORING.md                       ← node format, variable injection, session tasks
  AUTHORING-GUIDE.generated.md       ← the authoritative field reference (generated from the meta files)
  SETUP.md                           ← installation and environment setup
  CONTRIBUTING.md                    ← maintenance triggers and version change checklist
  ROADMAP.md                         ← active phase and open work
  CHANGELOG.md                       ← version history and completed work
  PRINCIPLES.md                      ← closed design decisions and governance rules
  VISION.md                          ← long-term strategy
  BUSINESS-RULES.md                  ← machine-enforced BR catalogue (Pass 1–4)
  ARCHITECTURE.md                    ← system architecture and component map
  VERSIONING.md                      ← engine release policy; why pinning is mandatory
  LICENSING.md                       ← dual-license boundary (engine vs schema)
  runbooks/
    AUTHORING-RUNBOOK.md             ← one page: from intent to merged
    CONTRADICTION-RESOLUTION.md      ← one page: how to clear a merge-blocking contradiction

templates/                           ← what a consuming repo copies
  CLAUDE.md                          ← for an implementation project (consumes a serialized universe)
  spec-repo-CLAUDE.md                ← for a spec repository (authors universes)
  cowork-project-instructions.md     ← the same model, PM-facing, for Claude Cowork
  spec-repo/                         ← hooks, CI merge-gate workflow, install README

action.yml                           ← composite GitHub Action — the in-runner merge gate
pyproject.toml                       ← the engine as an installable package

nsm/                                 ← the governance framework (meta layer)
  meta.schema.yaml                   ← node type definitions and required fields
  meta.connection-types.yaml         ← narrative connection type taxonomy
  meta.domain-vocabulary.yaml        ← canonical term definitions (authoritative)
  meta.story-taxonomy.yaml           ← story and scene type registry; coverage rules
  meta.invest-gate.yaml              ← INVEST quality gate spec
  meta.spidr-gate.yaml               ← SPIDR decomposition gate spec
  meta.emotion-vocabulary.yaml       ← emotion term hierarchy (Junto Institute wheel)
  meta.genre-profiles.yaml           ← genre profile configurations
  meta.variable-injection.yaml       ← variable injection scope and resolver spec
  meta.reasoning-modules.yaml        ← bounded LLM call registry
  meta.instrumentation-registry.yaml ← telemetry event and outcome registry
  meta.scalability-constraints.yaml  ← honest risk tracking
  validate.py                        ← the deterministic validation CLI
  test/                              ← regression fixture corpus

universes/                           ← one subdirectory per universe (story layer)
  career-compass/                    ← AI career-guidance product (primary)
    universe.career-compass.md       ← universe node: genre + fixture assertions
    characters/                      ← who inhabits this world
      character.returning-student.md
    locations/                       ← where interactions occur
      location.job-results-page.md
      location.profile-setup.md
    objects/                         ← what characters interact with
      object.job-matching.md
      object.onboarding.md
    scenes/                          ← atomic interactions (the eval fixtures)
      scene.first-match-encounter.md
      scene.profile-completion.md
      scene.sparse-profile-first-match.md
    stories/                         ← user journeys (sequences of scenes)
      story.job-search-journey.md
    rules/                           ← world rules (cross-cutting constraints)
      rule.response-latency.md
    conditions/                      ← named world states (reusable predicates)
    eval_results/                    ← immutable evaluation run records

  curse-of-strahd/                   ← game-campaign universe (rule #7 example)
    universe.curse-of-strahd.md
    characters/  locations/  objects/  scenes/  stories/  rules/  conditions/

  three-pigs/                        ← POC/demo universe (golden fixture)
    universe.three-pigs.md
    characters/  locations/  objects/  scenes/  stories/  rules/

  plausible/                         ← product-spec universe (OSS brief POC)
    universe.plausible.md
    characters/  locations/  objects/  scenes/  stories/  rules/

  curriculum-unit/                   ← serialized-drama universe (prerequisite chains POC)
    universe.curriculum-unit.md
    characters/  locations/  objects/  scenes/  stories/  rules/

  story-complete/                    ← self-model universe (the product spec'd with itself)
    universe.story-complete.md
    characters/  locations/  objects/  scenes/  stories/  rules/

  requirements-conflict/             ← contract genre POC (contradicts-as-warning)
    universe.requirements-conflict.md
    characters/  locations/  objects/  scenes/  stories/

  issue-triage/                      ← maintenance-service genre POC (branching outcomes)
    universe.issue-triage.md
    characters/  locations/  objects/  scenes/  stories/
```

Eight universes live in `universes/`:
- **Career Compass** — AI-powered career guidance product; primary product-spec example (tags: `career-compass`)
- **Curse of Strahd** — game-campaign universe; canonical example of rule #7 (the Tarokka condition pattern); largest universe (tags: `curse-of-strahd`)
- **Three Pigs** — POC/demo universe; golden fixture for the regression test corpus (tags: `three-little-pigs`)
- **Plausible Analytics** — minimal viable product-spec; OSS brief POC (tags: `oss-product-brief`)
- **Curriculum Unit** — serialized-drama universe validating prerequisite chains and serialized character development (tags: `curriculum-unit`)
- **Story Complete** — self-model universe; the product spec'd with itself; must stay current with the tool (tags: `story-complete`)
- **Requirements Conflict** — contract genre POC demonstrating `contradicts`-as-warning for conflicting requirements
- **Issue Triage** — maintenance-service genre POC demonstrating `branching_outcomes_required` for diagnostic workflows

---

## Scene Mechanics: Conditions, Gates, and World Change

Scenes are not isolated snapshots. They have guards that control entry, and they have effects that change what comes after. These mechanics are the system's equivalent of conditional logic, access control, and state mutation — written in narrative form.

### Preconditions — Conditional Execution

A scene's `preconditions` field (in the JSON header) declares what must be true in the world for this scene to be reachable. Preconditions are the guard clause of the story. If they are not satisfied, the character cannot be in this scene — not because the system blocks them, but because the story doesn't make sense without them.

```json
"preconditions": [
  "character has completed onboarding (object.onboarding outcome: profile-saved)",
  "this is the character's first job search on this profile"
]
```

Preconditions may reference `condition.` node IDs for named shared states, or inline strings for scene-specific guards. The integrity checker validates satisfiability: every precondition must be reachable via the `world_change` of some earlier scene in a story containing this scene. A scene with an unsatisfiable precondition is an orphaned scene.

### Character Gates — Restricted Access

A scene's `character_gate` field declares a condition on the character that restricts who can enter this scene. Gates are used for segment-restricted scenes, feature-flagged flows, premium-only behaviors, and persona-specific variants of shared locations.

```json
"character_gate": "character.profile_completeness_score < 0.5"
```

Gates reference character attributes, not character IDs. A gate that references a specific character ID is a misplaced character field. Gates express a *property* that any character might or might not have. Gates propagate from stories to scenes: a story with a `character_gate` applies that gate to all its scenes unless a scene declares a more specific gate.

### World Change — Post-Event Influence

A scene's `## World Change` prose section declares what is different in the world after this scene completes successfully. World changes are the connective tissue of the story graph — they are what `follows_from` connections are made of: scene B follows from scene A because scene A's world change produces what scene B's preconditions require.

World changes can open new paths (saving a result makes the saved-jobs location accessible) and close old ones (the first-time-encounter variant is no longer reachable after the character has seen results). Both directions are important. A spec that only declares what world changes open — and not what they close — is incomplete.

---

## Quality Gates

Story Complete validates quality through gates that are native to narrative:

### 1. Narrative Coherence
Can a first-time reader follow the story without outside context? A story that requires explanation to understand reveals a gap. Applied to each scene and story node. Assessed by human reviewer or LLM summary.

### 2. Character Consistency
Does the character behave consistently across all scenes in which they appear? An inconsistency reveals either a character that is underspecified or a scene that is written for the wrong persona. Detected by cross-referencing all scenes for a given character.

### 3. World-Rule Compliance
Do the scenes declare the rules that govern them? Does any scene imply behavior that would violate a declared rule? Applied automatically — if a scene sets expectations that conflict with a rule's assertion, flag it.

### 4. Coverage
- Every `object.` node has at least one `scene.` that exercises it.
- Every `character.` node appears in at least one `story.`.
- Every `rule.` is referenced by at least one `scene.`.
- Any object with zero adversarial scenes (where things go wrong) is flagged.

### 5. Contradiction Detection
Scenes with a `contradicts` connection trigger mandatory review before merge. The contradiction must be resolved — either one scene is wrong, or a design decision must be made explicit and both scenes updated to reflect it.

---

## Automated Validation Pipeline

Story nodes are validated across four deterministic passes (1–4) plus on-demand LLM reasoning modules. Passes 1–4 always run in the pipeline and are fully deterministic. LLM reasoning modules are triggered explicitly and never block the pipeline.

### Pass 1 — Schema Integrity
JSON front-matter is valid. Required fields are present. Node IDs match the declared `type` prefix. Status values are from the allowed set. Errors here block all downstream passes.

### Pass 2 — Reference Resolution
All connection references resolve to existing node files. A reference to a non-existent node is a block. A reference to a `stub` node in an active story is a warn; in a draft story, it is informational.

### Pass 3 — Semantic Graph
Cross-file structural rules that require reading multiple nodes:

- **World change satisfiability** — every `preconditions[].outcome` reference resolves to an id in the source scene's `world_change` array or the source object's `outcomes` map.
- **Follows-from acyclicity** — no circular chains in `follows_from` connections.
- **Coverage** — every object has at least one scene; every character appears in at least one story; every rule is referenced by at least one scene.
- **INVEST gate** — structural proxies for 5 of 6 INVEST criteria (N has no structural proxy):
  - `invest.i-dependent-story` — warn if story has non-empty `follows_from[]`
  - `invest.v-no-happy-path` — warn if story contains no scene with `coverage_role: happy-path` (legacy `scene_type` fallback honoured; genre-overridable via `happy_path_required`)
  - `invest.e-no-scenes` — block if `scenes[]` is empty
  - `invest.s-oversized` — warn if story has more than 7 scenes
  - `invest.t-no-adversarial` — warn if story has no scene with `coverage_role: adversarial` and no `contrasts_with` reference to one (legacy `scene_type` fallback honoured; genre-overridable via `adversarial_scene_required`)
- **SPIDR gate** — Mike Cohn's Spike, Paths, Interfaces, Data, Rules. Structural proxies for 4 of the 5 dimensions (S, the spike, requires prose analysis, Pass 4 only):
  - `spidr.p-multiple-paths` — inform if a scene leads to 2 or more scenes in the same story (a fork: the user can go more than one way)
  - `spidr.i-interface-dependency` — inform if scene's object has `connections.depends_on` non-empty
  - `spidr.d-many-preconditions` — inform if scene has more than 3 preconditions
  - `spidr.r-multi-rule` — inform if scene has more than 2 `rules_in_effect`
  - `spidr.r-quantitative-rule` — inform if scene's `rules_in_effect` includes a rule with `escalation_threshold` (counted as P, Performance, before gate spec 2.0)
  - Story-level SPIDR aggregation: 1 dimension = inform, 2 dimensions = warn (soft block), 3+ dimensions = block (hard block)

### Pass 4 — Universe Fixture Assertions
Deterministic, pipeline-run. Loads the `universe.*` node for the universe and
evaluates each entry in its `assertions[]` against the live node files. Assertion
types: `all_reference`, `field_unique`, `field_ordered`, `outcome_exists`,
`outcome_absent`, `mutual_exclusion`. A failing assertion is a block. Universes
with no `universe.*` node, or an empty `assertions[]`, pass this stage silently.
Pass 4 runs whenever Pass 2 did not fail — it is independent of Pass 3.

### LLM Reasoning Modules (on-demand, not a numbered pass)
Triggered explicitly via `nsm assess --invest story.X` or `nsm assess --spidr story.X`. Never a pipeline requirement and never a blocker. Modules are registered in `nsm/meta.reasoning-modules.yaml`. Each module is bounded: fixed input schema, temperature 0, declared max token budget, versioned prompt.

- `module.invest-gate` — assesses all 6 INVEST criteria including N (Negotiable); uses scene headers only for token efficiency
- `module.spidr-gate` — assesses all 5 SPIDR dimensions including S (Spike: what the team must learn first); uses full scene prose

See `nsm/meta.invest-gate.yaml` and `nsm/meta.spidr-gate.yaml` for the full gate specifications.

---

## Common Session Tasks

### Author a new character
```
Read nsm/meta.schema.yaml (character section).
Help me write a character file for [user type].
Ask about: prior experience, current frustration, specific fear, the moment
they'd abandon this product, and who they are NOT.
```

### Author a new scene
```
Read nsm/meta.schema.yaml (scene section).
Read universes/{name}/characters/character.[name].md.
Read universes/{name}/locations/location.[name].md.
Read universes/{name}/objects/object.[name].md.
Help me write the scene where [character] [does something] at [location].
Ask: what is the character's state entering this scene?
     what does success look like?
     what is the worst realistic failure mode?
```

### Run a graph integrity check
```
Read all files in universes/{name}/ and verify:
1. All connections resolve to existing node files
2. Every object has at least one scene
3. Every character appears in at least one story
4. Every rule is referenced by at least one scene
5. No scene with contradicts connection is unreviewed
6. No circular dependency chains exist in follows_from connections
Report failures with node ID, connection field, and broken reference.
```

### Review a story for a stakeholder
```
Read universes/{name}/stories/story.[name].md and all scenes it references.
Produce a stakeholder summary:
1. Who this story is about (character name and one sentence)
2. What they are trying to accomplish
3. How we know it works (scene outcomes in plain language)
4. What happens when things go wrong (adversarial scenes)
5. Review status with one-sentence reason
```

### Find contradictions
```
Read all scene files in universes/{name}/scenes/.
Identify any two scenes that describe the same character in the same location
interacting with the same object but expecting different outcomes.
Flag as potential contradictions for review.
```

---

## Graph Integrity Rules

| Rule | Severity |
|---|---|
| All connection references resolve to existing node files | blocking |
| No circular `follows_from` chains | blocking |
| Every `object.` node has at least one scene | blocking |
| Every `character.` node appears in at least one story | warning |
| Every `rule.` is referenced by at least one scene | warning |
| Every object has at least one adversarial scene | warning |
| Unresolved `contradicts` connections reviewed before merge | blocking |
| Every `eval_result.scene_id` references an existing scene node | blocking |

---

## The Determinism Boundary

```
DETERMINISTIC (never calls LLM)        REASONING (bounded LLM calls)
────────────────────────────────       ────────────────────────────────
Markdown parsing                       Narrative coherence assessment
Graph link resolution                  Character consistency review
Connection type validation             Contradiction explanation
Coverage gap detection                 Stakeholder summary generation
Rule compliance check                  Adversarial scene generation
Contradiction flagging
Variable injection resolution
```

The boundary is enforced by `nsm/meta.reasoning-modules.yaml`. Every LLM call is registered there. The graph parser, integrity checker, and coverage tools are always deterministic.

---
