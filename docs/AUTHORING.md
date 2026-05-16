# Story Complete — Authoring Reference

Node format, variable injection, and common session task templates for working with Story Complete universes.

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
- Scene types covered (threshold, standard, interlude, resolution)
- Missing adversarial coverage
- Whether precondition chains are complete
```
