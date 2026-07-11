# Setup Instructions — Story Complete

## Overview

This document covers how to initialise, validate, and maintain a Story Complete universe using Claude Code. A universe is a set of narrative node files — characters, locations, objects, scenes, stories, rules — whose relationships form a validated story graph.

---

## Prerequisites

- Claude Code installed and authenticated
- Git for version control
- A text editor with markdown support (VS Code recommended)
- Python 3.11+ with PyYAML (`pip install -r requirements.txt`)

---

## Two Ways to Run the Engine

**Working on the engine itself (this repository).** Clone it and run the scripts directly — `python nsm/validate.py`. That is what the rest of this document assumes.

**Authoring universes in a spec repository.** Your repo holds `universes/` and no engine. Install the engine as a package, pinned to a released version:

```bash
pip install "story-complete @ git+https://github.com/marc-gardiner/story-complete@v0.1.0"
```

That gives you `nsm-validate`, `nsm-context`, and `nsm-serialize`, which operate on the `universes/` directory of whatever repository you are standing in. Pin the version — an unpinned engine lets a node validate clean on your machine and fail at the merge gate, with no way to tell which run is telling the truth.

See [`templates/spec-repo/README.md`](../templates/spec-repo/README.md) for the full spec-repo setup (hooks, CI merge gate, branch protection) and [`VERSIONING.md`](VERSIONING.md) for the release and upgrade policy.

---

## Step 1 — Repository Initialisation

Create the directory structure:

```bash
mkdir -p universes/{name}/characters
mkdir -p universes/{name}/locations
mkdir -p universes/{name}/objects
mkdir -p universes/{name}/scenes
mkdir -p universes/{name}/stories
mkdir -p universes/{name}/rules
mkdir -p universes/{name}/conditions
mkdir -p universes/{name}/eval_results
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

### Authoring a new story

```
Read nsm/meta.schema.yaml (story section).
Read universes/{name}/characters/character.[name].md.
Read all scene files this story will reference.
Help me write the story where [character] accomplishes [goal].
Ask: what is the entry condition for this story?
     what scenes form the journey in order?
     what is the cumulative world effect on completion?
     what stories does this foreshadow?
```

---

## Step 4 — Graph Integrity Check

Run the NSM validator to check all universes:

```bash
python nsm/validate.py                             # all universes
python nsm/validate.py --universe {name}           # single universe
python nsm/validate.py --test                      # full regression suite (required before PR)
```

Pass 1 checks schema conformance, Pass 2 checks reference resolution, Pass 3 checks semantic graph integrity (preconditions, coverage, INVEST, SPIDR), Pass 4 evaluates the universe node's fixture assertions. All 94 fixtures must pass before opening a PR — run `python -m pytest tests/ -q` as well, which carries the drift checks.

### Check scene coverage for an object

```
Read universes/{name}/objects/object.[name].md and all scenes in universes/{name}/scenes/.
For the object, list:
- Scenes that exercise it
- Scene types covered (full-profile, sparse-profile, adversarial, edge-case)
- Missing adversarial coverage
- Whether precondition chains are complete
```

### Review a story for a stakeholder

```
Read universes/{name}/stories/story.[name].md and all scenes it references.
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
- The universe exceeds 20 nodes (triggers scheduled review)

Run a full graph integrity check after:
- Any new scene, story, or object is merged
- Any meta schema changes
- Any reasoning module prompt is updated (also increment `prompt_version`)
- Any rule assertion threshold changes

---

## Starting an Implementation Project

An implementation project builds against a validated Story Complete universe. It consumes the graph as a read-only specification; it does not author or modify nodes.

### Step 1 — Export the universe context

From the Story Complete repository, export the target universe:

```bash
python tools/nsm_context.py export --universe {universe-name} --output path/to/impl-project/story-spec/context.md
```

This produces the serialized NSM graph — all nodes, all connections, schema version — in a single Claude-friendly file.

### Step 2 — Install the CLAUDE.md template

Copy `templates/CLAUDE.md` from this repository to the root of the implementation project:

```bash
cp templates/CLAUDE.md path/to/impl-project/CLAUDE.md
```

The template references `story-spec/context.md` by convention. Do not rename that file or move it out of `story-spec/`. Claude reads it at the start of every implementation session — no manual configuration required.

### Step 3 — Conventions the template assumes

| Convention | Path |
|---|---|
| Serialized universe context | `story-spec/context.md` |
| CLAUDE.md template (source) | `templates/CLAUDE.md` in this repo |
| CLAUDE.md (destination) | root of the implementation project |

The template contains no user-fillable placeholders. Universe name, schema version, and all node IDs are discovered by Claude from `story-spec/context.md` at session start.

### Step 4 — Re-export when the spec changes

Whenever a Story Complete universe is updated and merged, re-run the export and commit the updated `story-spec/context.md` in the implementation project. Implementation sessions started before the re-export are working against a stale spec.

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
