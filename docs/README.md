# Story-Driven Development

> A specification system where the graph emerges from the narrative.

---

## The Concept

User stories have always been narrative: *"As a character, in a context, I want to do something so that an outcome occurs."* Story-Driven Development (SDD) takes that metaphor seriously throughout the entire specification system — not just at the requirements layer, but at the level of how nodes are authored, how they connect, and how quality is assessed.

In SDD, every specification artifact is a markdown file. Characters, locations, objects, scenes, stories, and arcs are first-class nodes. The graph that connects them is not a schema imposed on top — it emerges from the narrative relationships already present in the stories themselves.

**The central premise:** if you cannot tell a coherent story about how your product works, the spec has a gap. Narrative incoherence is a higher-order defect detector than any structural rubric.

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

SDD addresses each of these through structure, not process:

- **Acceptance criteria** become *scenes* — narrative interactions with explicit outcomes. The scene *is* the fixture. No separate fixture files.
- **Personas** become *characters* — rich narrative files that resolve design decisions because you know the person well enough to answer on their behalf.
- **NFRs** become *world rules* — constraints that are true everywhere in the story-world, declared once, enforced across all scenes that take place within it.
- **The spec is read** because it is written to be read. Review fatigue disappears when the document is a story.
- **Context is the location** — a first-class node type that was missing entirely from prior approaches.

---

## Node Types

```
character.   Who inhabits this world
location.    Where interactions occur
object.      What characters interact with
scene.       A single interaction: character + location + object + outcome
story.       A sequence of scenes forming a user journey
arc.         A sequence of stories forming an epic (optional)
rule.        A world rule — always true, governs all scenes
module.      A bounded LLM reasoning call (inherited, versioned)
meta.        System-level governance nodes
```

Each is a markdown file. Each has a structured header block for machine parsing. The narrative body is free-form prose.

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

A scene is the atomic unit of SDD. One character, one location, one object, one outcome. The scene is written as narrative, but its structure is formally declared:

- **Setup** — the character's state entering the scene (replaces `input_fixture`)
- **Interaction** — what happens
- **Expected outcomes** — what a successful scene produces (replaces `assertions`)
- **When it goes wrong** — edge cases as story beats (replaces adversarial fixture cases)

The scene *is* the eval. No separate fixture file. No disconnected assertion list. The test case is the story — if you can read it and follow it, you can run it.

### The Narrative: `story.`

A story is a sequence of scenes forming a complete user journey — a through-line from a character's initial state to a resolved outcome. Stories are the unit of review. A story should be readable end-to-end in one sitting.

Stories declare their connections explicitly. These connections form the graph.

### The Epic: `arc.` (optional)

An arc is a sequence of stories. Use arcs when multiple user journeys share a character development through-line or when phase boundaries need to be explicit. Arcs are optional — small constellations do not need them.

### The Physics: `rule.`

A world rule is a constraint that is true everywhere in the story-world. Rules replace non-functional requirements. They are declared once, referenced by the scenes and locations they govern, and enforced as world physics rather than feature footnotes.

Rules carry a measurable assertion (p95 latency < 2000ms), a consequence if violated (scene fails), and a mitigation (what the system does when physics break).

---

## The Emergent Graph

The graph in SDD is not defined by a schema of reference fields. It emerges from the narrative connections between nodes. Connections are declared in a `connections:` block in each file and have types that carry meaning:

| Connection Type | Meaning | Example |
|---|---|---|
| `follows_from` | This scene/story is caused by another | Scene B follows from Scene A |
| `contrasts_with` | Same situation, different character or outcome | Sparse-profile scene contrasts with full-profile scene |
| `runs_parallel_to` | These stories happen simultaneously | Onboarding and data ingestion run in parallel |
| `shares_character` | Same character appears in another story | The returning student appears in both search and explanation stories |
| `shares_location` | Same location appears in another story | Job results page appears in multiple journeys |
| `shares_object` | Same object appears in another story | The job-matching object is central to three stories |
| `contradicts` | These two scenes cannot both be true | Triggers mandatory review — this is a spec conflict |
| `foreshadows` | This story sets up a planned future story | Onboarding foreshadows career-path exploration |

Connections of type `contradicts` are the most valuable. A contradiction between two scenes is not a bug in the spec system — it is the spec system working. A contradiction reveals a design decision that has not been made. Making it visible forces the decision.

---

## Directory Structure

The folder structure is the ontology. Each subfolder corresponds to one node type. An LLM or reviewer dropped into any folder immediately knows what kind of specification node they are reading.

```
/docs
  README.md                          ← this file
  SETUP.md
  ROADMAP.md

/process                             ← the governance framework (meta layer)
  meta.sdd-schema.yaml               ← node type definitions and field schemas
  meta.sdd-connection-types.yaml     ← narrative connection type taxonomy
  meta.reasoning-modules.yaml        ← bounded LLM call registry
  meta.scalability-constraints.yaml  ← honest risk tracking
  /legacy                            ← prior StoryGraph schema files (reference)
    meta.graph-schema.yaml
    meta.solid-rubric.yaml
    meta.eval-schema.yaml
    meta.nfr-schema.yaml

/app                                 ← the product specification (story layer)
  /characters                        ← who inhabits this world
    character.returning-student.md
    character.career-changer.md
    character.recent-graduate.md

  /locations                         ← where interactions occur
    location.job-results-page.md
    location.profile-setup.md
    location.match-explanation-panel.md

  /objects                           ← what characters interact with
    object.job-matching.md
    object.skills-gap-analysis.md
    object.career-path-exploration.md
    object.onboarding.md

  /scenes                            ← atomic interactions (the eval fixtures)
    scene.first-match-encounter.md
    scene.sparse-profile-first-match.md
    scene.match-explanation-review.md

  /stories                           ← user journeys (sequences of scenes)
    story.job-search-journey.md
    story.sparse-profile-journey.md

  /rules                             ← world rules (cross-cutting constraints)
    rule.response-latency.md
    rule.data-privacy.md
    rule.accessibility.md

  /legacy                            ← prior StoryGraph YAML nodes (reference)
    persona.returning-student.yaml
    prd.job-matching.yaml
    nfr.response-latency.yaml
    eval.career-clarity.yaml
    eval.edge-case-sparse-profile.yaml
```

The `legacy/` directories preserve the Phase 0 StoryGraph nodes for reference and as a migration target — showing the correspondence between the YAML-first approach and the SDD narrative approach.

---

## Scene Mechanics: Conditions, Gates, and World Change

Scenes are not isolated snapshots. They have guards that control entry, and they have effects that change what comes after. These three mechanics are the system's equivalent of conditional logic, access control, and state mutation — written in narrative form.

### Preconditions — Conditional Execution

A scene's `preconditions` field declares what must be true in the world for this scene to be reachable. Preconditions are the guard clause of the story. If they are not satisfied, the character cannot be in this scene — not because the system blocks them, but because the story doesn't make sense without them.

```yaml
preconditions:
  - "character has completed onboarding (object.onboarding outcome: profile-saved)"
  - "this is the character's first job search on this profile"
```

The integrity checker validates satisfiability: every precondition must be reachable via the `world_change` of some earlier scene in a story containing this scene. A scene with an unsatisfiable precondition is an orphaned scene — it can never occur, which means it is specifying behavior the product cannot produce.

### Character Gates — Restricted Access

A scene's `character_gate` field declares a condition on the character that restricts who can enter this scene. Gates are used for segment-restricted scenes, feature-flagged flows, premium-only behaviors, and persona-specific variants of shared locations.

```yaml
character_gate: "character.profile_completeness_score < 0.5"
```

Gates reference character attributes, not character IDs. A gate that references a specific character ID is not a gate — it is a misplaced character field. The distinction matters: a gate expresses a *property* that any character might or might not have, not an identity. Multiple characters could satisfy the same gate. A gate that only one character can satisfy is a signal that the scene should simply reference that character directly.

Gates propagate from stories to scenes: a story with a `character_gate` applies that gate to all its scenes unless a scene declares a more specific gate.

### World Change — Post-Event Influence

A scene's `world_change` section declares what is different in the world after this scene completes successfully. World changes are the scene's output state — they are what makes subsequent scenes possible, and what makes some earlier scenes unreachable after this one occurs.

```yaml
## World Change

After this scene completes successfully:
- The character now has a match history
- The first-time-user state for job matching is closed
- The character has calibrated to the relevance signal format
```

World changes are the connective tissue of the story graph. They are what `follows_from` connections are made of: scene B follows from scene A because scene A's world change produces what scene B's preconditions require. The integrity checker validates this chain.

World changes can open new paths (saving a result makes the saved-jobs location accessible) and close old ones (the first-time-encounter variant is no longer reachable after the character has seen results). Both directions are important. A spec that only declares what world changes open — and not what they close — is incomplete.

---

## Quality Gates

SDD replaces the SOLID rubric with quality gates that are native to narrative:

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
Scenes of type `contradicts` trigger mandatory review before merge. The contradiction must be resolved — either one scene is wrong, or a design decision must be made explicit and both scenes updated to reflect it.

---

## Common Session Tasks

### Author a new character
```
Read process/meta.sdd-schema.yaml (character section).
Help me write a character file for [user type].
Ask about: prior experience, current frustration, specific fear, the moment
they'd abandon this product, and who they are NOT.
```

### Author a new scene
```
Read process/meta.sdd-schema.yaml (scene section).
Read app/characters/character.[name].md.
Read app/locations/location.[name].md.
Read app/objects/object.[name].md.
Help me write the scene where [character] [does something] at [location].
Ask: what is the character's state entering this scene?
     what does success look like?
     what is the worst realistic failure mode?
```

### Run a graph integrity check
```
Read all files in app/ and verify:
1. All connections resolve to existing node files
2. Every object has at least one scene
3. Every character appears in at least one story
4. Every rule is referenced by at least one scene
5. No scene of type contradicts is unreviewed
6. No circular dependency chains exist in follows_from connections
Report failures with node ID, connection field, and broken reference.
```

### Review a story for a stakeholder
```
Read app/stories/story.[name].md and all scenes it references.
Produce a stakeholder summary:
1. Who this story is about (character name and one sentence)
2. What they are trying to accomplish
3. How we know it works (scene outcomes in plain language)
4. What happens when things go wrong (adversarial scenes)
5. Review status with one-sentence reason
```

### Find contradictions
```
Read all scene files in app/scenes/.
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
| Every `character.` node appears in at least one story | blocking |
| Every `rule.` is referenced by at least one scene | warning |
| Every object has at least one adversarial scene | warning |
| Unresolved `contradicts` connections are reviewed before merge | blocking |
| Every `module.` has an eval scene covering its output quality | blocking |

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
```

The boundary is enforced by `process/meta.reasoning-modules.yaml`. Every LLM call is registered there. The graph parser, integrity checker, and coverage tools are always deterministic.

---

## Evolution from StoryGraph

SDD evolved from a YAML-based specification graph (StoryGraph) by applying one key insight: **stories can be connected to each other**, and those connections are richer than any predefined schema of typed reference fields.

The structural equivalences:

| StoryGraph | SDD | What Changed |
|---|---|---|
| `persona.` YAML | `character.` Markdown | Narrative depth; resolves design decisions |
| `prd.` YAML | `object.` Markdown | Object-level single responsibility, not schema-enforced |
| `nfr.` YAML | `rule.` Markdown | Same semantics; clearer metaphor |
| `eval.` + fixture file | `scene.` Markdown | The scene *is* the fixture; no disconnected file |
| `depends_on` field | `follows_from` connection | Causal narrative, not just ordering |
| SOLID rubric | Narrative coherence gates | Tests real comprehension, not structural patterns |
| *(absent)* | `location.` Markdown | New — the missing context dimension |
| *(absent)* | `contradicts` connection | Explicit spec conflict detection |

The `module.` and `meta.` node types carry forward unchanged. The determinism boundary is preserved. The graph integrity rules tighten.
