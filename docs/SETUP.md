# Setup Instructions — Story Complete

## Overview

This document covers how to initialise, validate, and maintain a Story Complete universe using Claude Code. A universe is a set of narrative node files — characters, locations, objects, scenes, stories, rules — whose relationships form a validated story graph.

---

## Prerequisites

- Claude Code installed and authenticated
- Git for version control
- A text editor with markdown support (VS Code recommended)
- Python 3.11+ — the floor is real, not cosmetic: the engine reads `.story-complete.toml` with `tomllib`, which is stdlib only from 3.11

Pass 1–3 need nothing beyond the standard library and PyYAML. That is deliberate: the local tier must install and run on an engineer's machine with no Docker, no service, and no network.

---

## Two Ways to Run the Engine

### A. Working on the engine itself (this repository)

Clone it and run the scripts directly — `python nsm/validate.py`. Install PyYAML with `pip install -r requirements.txt`. The rest of this document assumes this mode.

### B. Governing a separate repository (a spec repo)

Your repo holds the universes; it holds no copy of the engine. Install the engine **once, user-level**, so it serves every repo you point it at.

**Install it where your PATH can find it.** The engine's value rests on your machine and CI running identical logic, so the commands have to actually resolve:

```bash
pipx install "story-complete @ git+https://github.com/marc-gardiner/story-complete@v0.2.0"
```

`pipx` is the right tool: an isolated environment, but the commands land on your PATH — which is exactly the requirement, because git hooks and Claude Code invoke them with no virtualenv active.

If you would rather not add pipx, install into a Python whose `Scripts/` (or `bin/`) directory is **already** on your PATH. **Do not use `pip install --user`** unless you have checked: on Windows it installs to `AppData\Roaming\Python\...\Scripts`, which is typically *not* on PATH. The install succeeds, and then nothing can find `nsm-validate` — a failure that looks like the engine is broken when it is merely invisible.

Verify before going further:

```bash
nsm-validate --help     # must resolve, from any directory
```

**Pin the version.** An unpinned engine lets a node validate clean on your machine and fail at the merge gate, with no way to tell which run is telling the truth. CI installs the immutable wheel published under the same tag — see [`VERSIONING.md`](VERSIONING.md).

---

## Telling the Engine Where Your Universes Live

By default the engine looks for `universes/` in the repository you are standing in. **If that is your layout, you need no configuration — skip this section.**

A repository that already exists, though, already has a directory layout, and its own tooling already refers to those paths. You do not have to move anything. Declare the root instead, in `.story-complete.toml` at the repo root:

```toml
# The universes live in universe/ (singular), not the default universes/.
universes_root = "universe"
```

The path is relative to the config file and may be nested (`spec/universes`). Commit the file — an untracked config means CI resolves a different root than you do, which is precisely the disagreement pinning exists to prevent.

Ask the engine what it resolved:

```bash
nsm-context root        # prints the resolved universe root, or exits 1 with the reason
```

Only the **anchor** is configurable. Beneath the root the structure is fixed — one directory per universe, each containing `characters/`, `locations/`, `objects/`, `scenes/`, `stories/`, `rules/`. The folder structure is the ontology, and an ontology each repo may rename is not one.

**A declared root that does not exist is a hard failure, never a fallback (BR-G12).** Typo `universe` as `univrse` and the engine exits non-zero and names the typo. It does not quietly validate `universes/` instead, and it never reports success on a run that found no universes. A validator that silently checks nothing is worse than no validator, because you trust it.

See [`templates/spec-repo/README.md`](../templates/spec-repo/README.md) for the full spec-repo setup — hooks, CI merge gate, branch protection.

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

### Step 1 — Run the init command

From the Story Complete repository, with the target universe validated (`python nsm/validate.py --universe {universe-name}`):

```bash
python tools/init_impl_project.py --universe {universe-name} --output path/to/impl-project
```

This writes `story-spec/context.md` (the authoring view) and `story-spec/universe.json` (every node and edge) under the output folder, creating the folder if it is missing. It installs `templates/CLAUDE.md` as `CLAUDE.md` only when the project has none; an existing `CLAUDE.md` is left as it is. It exits 2 if the universe root cannot be resolved and 1 if the universe does not exist, and in both cases writes nothing.

The template references the `story-spec/` files by convention. Do not rename them or move them out of `story-spec/`. Claude reads them at the start of every implementation session — no manual configuration required.

### Step 2 — Conventions the template assumes

| Convention | Path |
|---|---|
| Authoring view of the universe (state, gaps) | `story-spec/context.md` |
| Full graph: every node, its prose sections and every edge | `story-spec/universe.json` |
| CLAUDE.md template (source) | `templates/CLAUDE.md` in this repo |
| CLAUDE.md (destination) | root of the implementation project |

The template contains no user-fillable placeholders. Universe name, schema version, and all node IDs are discovered by Claude from `story-spec/universe.json` at session start.

### Step 3 — Re-export when the spec changes

Whenever a Story Complete universe is updated and merged, re-run the command from Step 1 with the same arguments and commit the updated `story-spec/` files in the implementation project. It rewrites both files and keeps your `CLAUDE.md`. Implementation sessions started before the re-export are working against a stale spec.

---

## Troubleshooting

### "Error: universes directory not found at ...\your-repo\universes"
The engine looked in the default location and found nothing. Either your universes are not under `universes/` — declare the root in `.story-complete.toml` (see *Telling the Engine Where Your Universes Live*) — or you are standing in the wrong repository. Run `nsm-context root` to see what the engine resolved.

### "universes_root '...' does not exist. Refusing to fall back to a default"
You declared a root that is not there — usually a typo, occasionally a path relative to the wrong directory (it is relative to the config file, not to your shell). The engine refuses to guess: falling back would validate a directory you never named and report success. Fix the value; do not delete the config to make the message go away.

### `nsm-validate: command not found`
The engine installed but its scripts are not on your PATH — most often the result of `pip install --user`, which on Windows targets `AppData\Roaming\Python\...\Scripts`, a directory that is usually not on PATH. Reinstall with `pipx`, or into a Python whose scripts directory is already on PATH. See *Two Ways to Run the Engine*.

### The hooks are installed but nothing ever gets validated
Before v0.2.0 the hooks hardcoded `universes/`, so against any other layout they matched no files and exited green — validating nothing while appearing to pass. Upgrade to v0.2.0 or later, and confirm with `nsm-context root` that the engine resolves the root you expect. If a hook cannot find the engine at all, it says so rather than passing silently.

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
