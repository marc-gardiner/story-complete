# Setup Instructions — Story Complete

## Overview

This document covers how to initialise, validate, and maintain a Story Complete constellation using Claude Code. A constellation is a set of narrative node files — characters, locations, objects, scenes, stories, rules — whose relationships form a validated story graph.

---

## Prerequisites

- Claude Code installed and authenticated
- Git for version control
- A text editor with markdown support (VS Code recommended)
- Node.js 20+ (for the graph validator CLI, when built in Phase 2)

---

## Step 1 — Repository Initialisation

Create the directory structure:

```bash
mkdir -p constellations/{name}/characters
mkdir -p constellations/{name}/locations
mkdir -p constellations/{name}/objects
mkdir -p constellations/{name}/scenes
mkdir -p constellations/{name}/stories
mkdir -p constellations/{name}/rules
mkdir -p constellations/{name}/conditions
mkdir -p constellations/{name}/eval_results
mkdir -p process
mkdir -p docs
```

Copy the `nsm/meta.*` schema files into `nsm/`. These are the governance layer — do not modify them without a PR.

---

## Step 2 — Node File Format

Every node is a markdown file with a JSON front-matter block followed by free-form prose:

````
```json
{
  "id": "scene.first-match-encounter",
  "type": "scene",
  "version": "1.0",
  "status": "draft",
  "owned_by": "product-team",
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

Always read `nsm/meta.schema.yaml` before authoring a new node type. Never infer the schema from an example file.

---

## Step 3 — Claude Code Session Workflow

### Authoring a new character

```
Read nsm/meta.schema.yaml (character section).
Help me write a character file for [user type].
Ask about: prior experience, current frustration, specific fear, the moment
they'd abandon this product, and who they are NOT (the anti-character).
```

### Authoring a new scene

```
Read nsm/meta.schema.yaml (scene section).
Read constellations/{name}/characters/character.[name].md.
Read constellations/{name}/locations/location.[name].md.
Read constellations/{name}/objects/object.[name].md.
Help me write the scene where [character] [does something] at [location].
Ask: what is the character's state entering this scene?
     what does success look like (expected outcomes)?
     what is the worst realistic failure mode (when it goes wrong)?
     what changes in the world after this scene (world change)?
     what must be true before this scene can occur (preconditions)?
```

### Authoring a new story

```
Read nsm/meta.schema.yaml (story section).
Read constellations/{name}/characters/character.[name].md.
Read all scene files this story will reference.
Help me write the story where [character] accomplishes [goal].
Ask: what is the entry condition for this story?
     what scenes form the journey in order?
     what is the cumulative world effect on completion?
     what stories does this foreshadow?
```

---

## Step 4 — Graph Integrity Check

Until the CLI validator is built (Phase 2), run integrity checks via Claude Code:

```
Read all files in constellations/{name}/ and verify:
1. All connection references resolve to existing node files
2. Every scene precondition is satisfiable by a prior scene's world_change
3. Every object has at least one scene
4. Every character appears in at least one story
5. Every rule is referenced by at least one scene
6. No circular follows_from chains exist
7. No unresolved contradicts connections exist
Report failures with node ID, connection field, and broken reference.
```

### Check scene coverage for an object

```
Read constellations/{name}/objects/object.[name].md and all scenes in constellations/{name}/scenes/.
For the object, list:
- Scenes that exercise it
- Scene types covered (full-profile, sparse-profile, adversarial, edge-case)
- Missing adversarial coverage
- Whether precondition chains are complete
```

### Review a story for a stakeholder

```
Read constellations/{name}/stories/story.[name].md and all scenes it references.
Produce a stakeholder summary (no JSON syntax, no markdown headers):
1. Who this story is about and what they are trying to accomplish
2. What a successful outcome looks like in plain language
3. Where this story can go wrong
4. Review status with one-sentence reason
```

---

## Step 5 — Git Conventions

Branch and PR for every change. Never push directly to main.

```
feat(character): add character.career-changer
feat(scene): add scene.match-explanation-review
feat(story): add story.sparse-profile-journey
feat(rule): add rule.data-privacy
fix(scene): correct sparse-profile threshold rationale
refactor(meta): clarify world-change integrity rule
risk(meta): log contradiction-resolution latency concern
```

---

## Step 6 — Maintenance Triggers

Update `nsm/meta.scalability-constraints.yaml` whenever:
- A new experimental pattern is introduced
- A known risk threshold is reached or validated
- A mitigation is proven or disproven
- The constellation exceeds 20 nodes (triggers scheduled review)

Run a full graph integrity check after:
- Any new scene, story, or object is merged
- Any meta schema changes
- Any reasoning module prompt is updated (also increment `prompt_version`)
- Any rule assertion threshold changes

---

## Troubleshooting

### "Connection reference does not resolve"
The target node file does not exist yet. If the node is planned but not yet authored, use a `foreshadows` connection instead of `follows_from` or `leads_to`. Dangling hard references are a blocking integrity error.

### "Scene precondition is unsatisfiable"
No earlier scene in any story containing this scene produces the required world_change. Either author the missing preceding scene, or adjust the precondition to match what actually exists in the graph.

### "Object has no scene"
Every object must be exercised by at least one scene. Author the scene before merging the object node.

### "Contradicts connection is unresolved"
Two scenes make incompatible assumptions. Read both scenes, identify the design decision that must be made, document it in the resolution_note, update both scenes, and replace the `contradicts` connection with `contrasts_with` if the scenes are now intentional variants.

### "Circular follows_from chain"
Scene A follows from Scene B which follows from Scene A. Introduce a shared precondition node, or invert one of the connections.
