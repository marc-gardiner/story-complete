# Story Complete — Authoring Reference

Node format, variable injection, and common session task templates for working with Story Complete universes.

**For the full field reference, read [AUTHORING-GUIDE.generated.md](AUTHORING-GUIDE.generated.md).** It is generated from the meta files by `python tools/nsm_context.py guide` and lists every node type's fields, every allowed value, every connection's semantics, and every integrity rule the validator enforces — at the current schema version. It cannot drift: a stale copy fails CI (BR-G10). This file is the hand-written companion covering format, variable injection, and session patterns.

---

## Node File Format

Every node is a markdown file with a JSON front-matter block in a fenced code block, followed by free-form prose:

````
```json
{
  "id": "scene.first-match-encounter",
  "type": "scene",
  "version": "1.0",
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
...prose...
````

The JSON block is machine-parseable. The prose is human-readable. Never infer a schema from an example — always read `nsm/meta.schema.yaml` and `nsm/meta.connection-types.yaml` before authoring a new node.

### Variable Injection

Prose sections may reference structured field values from connected nodes using `{{scope.field.path}}` tokens. The resolver reads the referenced node's JSON header at render and validation time.

| Scope | Resolves from |
|---|---|
| `{{self.*}}` | Current node's own JSON header |
| `{{character.*}}` | The character node declared in the header |
| `{{location.*}}` | The location node declared in the header |
| `{{object.*}}` | The object node declared in the header |
| `{{preconditions.N.*}}` | Nth entry in the `preconditions` array |
| `{{connections.*}}` | The current node's `connections` block |

Additional scopes can be declared via `context_refs` in the header. Unresolved variables block merge. See `nsm/meta.variable-injection.yaml` for the full spec.

---

## Field Reference — Additions Since v1.2

These fields were added after the initial authoring guide was written. All are documented in `nsm/meta.schema.yaml`; this section is the quick-reference for authors.

### Character Provenance Fields (schema v1.8, BR-S14)

Required by the authoring workflow; Pass 1 warns if absent. Not blocking — a node missing one of these is structurally valid but represents a documentation gap.

| Field | Purpose | Value when not applicable |
|---|---|---|
| `aliases` | Alternative names the character is known by (list) | `[]` |
| `family_relationships` | Biological or adopted relationships in the narrative | `"none"` |
| `true_identity` | Concealed identity, if any | `"none"` |
| `backstory_source` | Page/section cite confirming backstory facts | `"none — original universe character"` |
| `motivation_source` | Page/section cite confirming motivation facts | `"none — original universe character"` |

For universes adapted from published source material (e.g., Curse of Strahd), use direct citations (`"Curse of Strahd, p. 231"`). Use `"TODO: verify against source"` when the source exists but has not been confirmed against this node's content.

### Scene Fields (schema v1.3–v1.6)

**`character_state` / `character_state_after`** — The character's internal emotional and motivational state entering and leaving the scene. When `character_state` is declared, `character_state_after` is also required. Fields:
- `emotional`: a term from `nsm/meta.emotion-vocabulary.yaml` (any level of the three-level hierarchy). Pass 3 warns if the term is not found.
- `expectation`: what the character expects to happen.
- `fear`: what the character is afraid of getting wrong.

**`world_change[].outcome_type`** — Classifies the kind of world change each outcome produces. Optional per entry. Values: `signal`, `explanation`, `state-change`, `verification`. Used by `cov.signal-reaction-symmetry` (Phase B) to verify every signal outcome has a paired explanation.

**`world_change[].sets`** — Maps world-state keys to the values this outcome assigns them. Used by `qus.conflict-free-candidate` (3.15) to surface implicit contradictions proactively.

**`scene_type`** — Structural role of the scene: `threshold` (entry point), `standard` (narrative beat), `interlude` (bridge between stories), `resolution` (ending). Pass 3 warns if absent.

**`coverage_role`** (schema v1.10) — What the scene proves, orthogonal to its structural position: `happy-path` (the success case — satisfies INVEST V), `adversarial` (a specified failure mode — satisfies INVEST T and object adversarial coverage), `edge-case`, `discovery`, or `decision`. Optional; string or list. Values are enum-checked at Pass 1 (BR-S16). Before v1.10 this classification rode inside compound `scene_type` arrays (e.g. `["resolution", "happy-path"]`) — that convention is deprecated but still honoured by the INVEST checks; new scenes must use `coverage_role`.

### Story Fields (schema v1.2–v1.3)

**`decision_log`** — Documents design decisions constraining the story's scope. Expected in two situations:
1. **SPIDR soft-block override**: when exactly 2 SPIDR dimensions fire and the story is kept unsplit, record the PM rationale here.
2. **Scope-narrowing `follows_from`**: when a story declares another story as a prerequisite in `connections.follows_from`, explain why the dependency is a world-state requirement (not a sequencing preference). Pass 3 emits an inform when this is absent.

Format: a string or list of strings.

**`emotional_arc`** — An ordered array of beat declarations, one per scene, naming the emotional event at each beat. When declared, Pass 3 checks that every referenced scene has a `character_state` field. Each entry has `scene` (scene node ID) and `beat` (the emotional event — internal, not plot).

**`story_type`** — The narrative classification. References `story_types` in `nsm/meta.story-taxonomy.yaml`. Pass 3 warns if absent (cov.unclassified-story). Examples: `onboarding`, `core-journey`, `exploratory`, `transactional`, `recovery`, `adversarial`, `return-visit`.

### Universe Governance Files

Each universe directory contains two governance YAML files managed alongside node files:

**`canonical-glossary.yaml`** — Maps canonical term names to their universe node IDs, `also_known_as` aliases, and source citations. Prevents vocabulary drift across nodes. Authors should add terms here before using them in prose. Sections: `characters`, `roles`, `domain_terms`, `locations`.

**`valid-tags.yaml`** — Controlled vocabulary for all tag values used in this universe's nodes. Before adding a tag to any node, add it here first. A tag not listed here used in a node is a validation gate failure. Each entry includes a comment explaining the tag's meaning.

Both files live in the universe root directory (alongside `universe.*.md`). They are created as part of the new-universe ingestion skill and maintained as the universe evolves.

---

## Quality Gate References

Two meta-gate files define the INVEST and SPIDR quality checks run at Pass 3:

- **`nsm/meta.invest-gate.yaml`** — INVEST gate spec. Checks I (Independent), N (Negotiable), V (Valuable), E (Estimatable), S (Small), T (Testable). Stories failing 3+ INVEST criteria trigger a Pass 3 warning.
- **`nsm/meta.spidr-gate.yaml`** — SPIDR decomposition gate spec. Mike Cohn's SPIDR: checks P (Paths), I (Interfaces), D (Data), R (Rules) from the graph; S (Spike) is Pass 4 only. 3+ dimensions → hard block (forced split). Exactly 2 → soft block (split recommended; PM override via `decision_log`). 1 → inform only.

Run `python nsm/validate.py --universe {name}` to see all gate findings for a universe.

---

## Common Session Tasks

### Author a new character
```
Read nsm/meta.schema.yaml (character section).
Help me write a character file for [user type].
Ask about: prior experience, current frustration, specific fear, the moment
they'd abandon this product, and who they are NOT (the anti-character).
```

### Author a new scene
```
Read nsm/meta.schema.yaml (scene section).
Read universes/{name}/characters/character.[name].md.
Read universes/{name}/locations/location.[name].md.
Read universes/{name}/objects/object.[name].md.
Help me write the scene where [character] [does something] at [location].
Ask: what is the character's state entering this scene?
     what does success look like (expected outcomes)?
     what is the worst realistic failure mode (when it goes wrong)?
     what changes in the world after this scene (world change)?
     what must be true before this scene can occur (preconditions)?
```

### Run graph integrity check
```
Read all files in universes/{name}/ and verify:
1. All connection references resolve to existing node files
2. Every scene precondition is satisfiable by a prior scene's world_change
3. Every object has at least one scene
4. Every character appears in at least one story
5. Every rule is referenced by at least one scene
6. No circular follows_from chains exist
7. No unresolved contradicts connections exist
Report failures with node ID, connection field, and broken reference.
```

### Review a story for a stakeholder
```
Read universes/{name}/stories/story.[name].md and all scenes it references.
Produce a stakeholder summary (no YAML syntax, no markdown headers):
1. Who this story is about and what they are trying to accomplish
2. What a successful outcome looks like in plain language
3. Where this story can go wrong
4. Review status with one-sentence reason
```

### Check scene coverage for an object
```
Read universes/{name}/objects/object.[name].md and all scenes in universes/{name}/scenes/.
For the object, list:
- Scenes that exercise it
- Structural scene types covered (threshold, standard, interlude, resolution)
- Coverage roles covered (happy-path, adversarial, edge-case, discovery, decision) — flag missing `coverage_role: adversarial` coverage (BR-I6)
- Whether precondition chains are complete
```
