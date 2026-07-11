# CLAUDE.md — Story Complete Spec Repository

This repository holds a Story Complete **universe**: a validated narrative model of a product. You author nodes here. Implementation happens elsewhere, downstream, against the graph this repository publishes.

The distinction matters. `templates/CLAUDE.md` in the Story Complete repo governs an *implementation* project — a codebase consuming a serialized universe. This file governs the *authoring* side: writing and maintaining the universe itself.

Read `AUTHORING-GUIDE.generated.md` before authoring any node. It is generated from the schema and is the authoritative field reference for the engine version this repository is pinned to. Never infer a field or an allowed value from an existing node file — an existing node may predate the current schema.

---

## What You Are Modelling

Story Complete models a product as a narrative state machine.

- A **scene** is one character × one location × one object — a single atomic interaction, and the unit of test.
- A scene's **preconditions** are its guard conditions. Its **world_change** is its transition output.
- A **story** is an ordered sequence of scenes forming a user journey.
- A **rule** is a falsifiable non-functional requirement, declared once and applied wherever it governs.
- The graph is not metadata layered onto the files. The graph *is* the model — it emerges from the `connections` block each node declares.

The validator is deterministic. It does not interpret your prose to decide whether your model is coherent; it checks structure. That is the point: a structural claim can be caught when it is false.

---

## Read Order Before You Author

Do not start by reading the whole universe. Read in this order, and stop when you have what the task needs.

**1 — Discovery.** Read the JSON frontmatter block of every file in `stories/` (stop at the closing fence; do not read prose). From `id`, `story_type`, `scenes[]`, `entry_conditions`, `world_effects`, and `connections`, identify the story your task touches.

**2 — The target story, in full.** Frontmatter and prose. This is your primary context for emotional arc and thematic intent.

**3 — Scene frontmatter, story scope only.** For each scene ID in `story.scenes[]`, read frontmatter only. You need `preconditions`, `world_change`, `character_state`, `character_state_after`, and `connections`.

**4 — Upstream dependencies, one hop.** For any `preconditions[].source` naming a scene outside your story, read only that scene's `world_change[]`. Do not recurse into its own preconditions. These outcomes are "available from upstream" — the vocabulary you may write new preconditions against.

**5 — Referenced entities.** Frontmatter of each `character`, `location`, and `object` your scenes reference.

**6 — Prose, on demand only.** Read a scene's `## Setup` / `## Expected Outcomes` / `## When It Goes Wrong` only when you must know its *content*: you are writing something that contrasts with it, follows from it, or must be distinct from it.

The reason for the sequence is cost and accuracy. Frontmatter is the graph layer and is small. Prose is the content layer and is not. Loading prose you do not need buys nothing and crowds out what you do need.

---

## Frontmatter Skeletons

Every node is a markdown file: a JSON block in a fenced ```json code block, then free-form prose. Field names and allowed values below are indicative — `AUTHORING-GUIDE.generated.md` is authoritative, and it is regenerated whenever the schema moves.

**Scene** — the unit of test.

````
```json
{
  "id": "scene.kebab-case-name",
  "type": "scene",
  "version": "1.0",
  "owned_by": "team-or-author",
  "status": "draft",
  "primary_character": "character.x",
  "location": "location.y",
  "object": "object.z",
  "scene_type": "standard",
  "coverage_role": "happy-path",
  "preconditions": [
    { "source": "scene.earlier-scene", "outcome": "outcome-id-declared-there" }
  ],
  "world_change": [
    { "id": "outcome-id", "description": "What is now true that was not before" }
  ],
  "character_state":       { "emotional": "...", "expectation": "...", "fear": "..." },
  "character_state_after": { "emotional": "...", "expectation": "...", "fear": "..." },
  "connections": {
    "follows_from":    ["scene.earlier-scene"],
    "rules_in_effect": ["rule.some-nfr"]
  }
}
```
````

Prose sections a scene must carry: `## Setup` (the fixture input), `## Interaction` (what happens), `## Expected Outcomes` (the assertions, each with a severity), `## When It Goes Wrong` (the adversarial cases), and `## World Change` (the prose statement of the post-conditions the frontmatter declares).

**Story** — the journey.

````
```json
{
  "id": "story.kebab-case-name",
  "type": "story",
  "version": "1.0",
  "owned_by": "team-or-author",
  "status": "draft",
  "story_type": "core-journey",
  "character": "character.x",
  "scenes": ["scene.a", "scene.b", "scene.c"],
  "entry_conditions": [],
  "world_effects": [],
  "connections": { "follows_from": [] }
}
```
````

`scenes[]` is ordered. A story needs a `threshold` scene (its entry) and a `resolution` scene (its ending). More than seven scenes trips the INVEST S check — that is a signal the story is really two stories.

**Character, location, object, rule, condition** — see the generated guide for the full field lists. Three things worth stating here because they are the ones authors get wrong:

- A **location** is a *world state*, not a screen. "Job results page" is a screen; "the moment the candidate first sees matches" is a location.
- A **rule** declares `applies_to` pointing at object IDs, and an `assertion` that is falsifiable — a threshold, not an aspiration. Rules govern objects; objects never declare their own thresholds inline.
- A **condition** is a named, reusable boolean world state, and it must declare `satisfied_by` — the scenes that make it true. A condition nothing satisfies can never be true, and the validator blocks it.

---

## Connections Are Claims

A connection is a typed assertion the validator will hold you to. It is not a tag.

| Connection | The sentence it asserts |
|---|---|
| `follows_from` | "This cannot occur unless the referenced node occurred first." Circular chains are a blocking error. |
| `leads_to` | The same edge seen from the enabling side. Declare it only when the earlier node's reviewer needs to know what it unlocks. |
| `contrasts_with` | "Same character, location, and object — different outcome." The pair must share at least two of the three. |
| `contradicts` | "These outcomes cannot both be true." **Both nodes are merge-blocked** until it is resolved. |
| `runs_parallel_to` | "These happen at once" — a shared-state conflict warning. Cannot coexist with `follows_from` on the same pair. |
| `foreshadows` | "Planned, not yet authored." The target need not exist. Replace it once it does. |
| `rules_in_effect` | "These NFRs govern this scene." More than two trips the SPIDR R signal. |
| `satisfied_by` | "These scenes produce the state this condition asserts." |

If you cannot say the sentence out loud about a pair of nodes, do not declare the edge.

---

## The Three Disciplines

Everything the validator enforces reduces to three habits. Learn these and most findings never fire.

**1 — Preconditions must be satisfiable.** Every typed precondition names a `{source, outcome}` pair, and that outcome must actually be declared in the source's `world_change[]`. Look it up; do not infer it from the source's prose. A precondition no earlier scene can produce is an orphaned scene, and it blocks. If you find yourself wanting a precondition nothing produces, the real problem is a missing scene upstream.

**2 — Flatness over branching.** When a story could branch, model the branch as a world-state `condition.` node rather than as parallel paths. The canonical case: an obligation is constant across outcomes, and only a variable differs. Author one story that *sets* the condition, then have downstream stories reference the condition as a typed precondition. Branching paths multiply; conditions do not.

**3 — Rules govern objects, not the reverse.** Performance, security, privacy, and reliability constraints live in `rule.` nodes with `applies_to` pointing at objects. An object node that declares a latency budget inline has put the contract in the wrong place, where nothing can enforce it globally.

---

## Naming

`{prefix}.{kebab-case-name}.md`, in the folder matching the prefix.

| Prefix | Folder |
|---|---|
| `character.` | `characters/` |
| `location.` | `locations/` |
| `object.` | `objects/` |
| `scene.` | `scenes/` |
| `story.` | `stories/` |
| `arc.` | `arcs/` |
| `rule.` | `rules/` |
| `condition.` | `conditions/` |
| `eval_result.` | `eval_results/` |

The folder structure is the ontology. A file in the wrong folder is a modelling error, not a filing error.

---

## Reading Validator Output

Run the validator before you commit. It reports at three severities, and they mean different things:

- **BLOCK** — the graph is structurally broken. The claim you made is false: a precondition nothing produces, a circular dependency, an unresolved contradiction, a condition nothing satisfies. Fix it before you commit. There is no override.
- **WARN** — the graph is valid but a quality gate fired. INVEST, SPIDR, coverage, emotional vocabulary. A warn is a question, not a verdict: usually the model is telling you a story is too big, or an object has no failure case authored. Answer it, or record why you are not, in the story's `decision_log`.
- **INFORM** — context, not a defect. Milestone boundary summaries, SPIDR single-dimension signals, self-model reminders. Read them; do not chase them.

A story that is soft-blocked by SPIDR (exactly two dimensions firing) may be kept unsplit — but the rationale goes in `decision_log`, in the node, where the next author will find it. A rationale that lives only in a PR comment is a rationale that is lost.

---

## What Not To Do

- Do not resolve a `contradicts` edge by deleting it. The contradiction is information. Resolve the design decision, document it, and correct the nodes — see the contradiction-resolution runbook.
- Do not lower a `pass_threshold` to make a finding go away.
- Do not name a framework, API, database, or vendor in any node. The universe describes what must be true, not how it is built. Technology belongs downstream, in the implementation repo.
- Do not author a `character_gate` that names a character ID — gates reference character *attributes*.
- Do not edit an `eval_result` node. It is an immutable run record; a new run is a new node.
- Do not use empty `scenes: []` to mean "not written yet." That hides planned work from the graph. Author the scene as a `status: stub` node so the graph can see it.
