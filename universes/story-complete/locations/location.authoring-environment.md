```json
{
  "id": "location.authoring-environment",
  "type": "location",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "spine_function": "departure",
  "system_state": "{ node_files_present: false_or_partial, validator_not_yet_run: true }",
  "tags": ["story-complete", "product-governance"],
  "connections": {
    "leads_to": ["location.validation-pipeline"],
    "characters_who_visit": ["character.spec-author"],
    "objects_present": ["object.node-schema", "object.universe-graph"]
  }
}
```

# Location: The Authoring Environment

## What This Place Is

The authoring environment is where universe nodes are created. In practice this is a text editor — Obsidian, VS Code, a terminal — but the location is not the software. It is the state of the world in which the universe graph does not yet exist, or exists incompletely, and the spec-author is the agent responsible for changing that.

This is the departure point. Every validated universe began here, in a state of absence — no nodes, no connections, no rules. The authoring environment is where the spec-author decides what will exist and how it will be connected before any of it is evaluated.

## The Atmosphere

The authoring environment is quiet and uncertain. The schema is open. The validator has not run. The author is making decisions — what to name the character, what outcomes to declare, whether this precondition needs a first-class condition node or can remain inline.

This is the only location where mistakes are cheap. A broken reference here is a warning in a text editor, not a failing CI check. A missing required field is a note in the author's mental queue, not a blocked PR. The validator has not yet passed judgment. The cost of error is revision time.

The atmosphere changes when the universe grows past the first few nodes. The authoring environment becomes a place of maintenance as well as creation — editing scenes to satisfy precondition chains that were added by other scenes, updating world_change entries to match new downstream preconditions. The spec-author who arrives here later in the lifecycle arrives with constraints, not a blank slate.

## What Is Present Here

The authoring schema (`object.node-schema`) is the primary reference. It defines every valid field, every required section, every allowed value. The spec-author consults it before authoring each new node type.

The universe graph (`object.universe-graph`) is both the work product and the working context. As nodes accumulate, they become the environment — each new node is authored in relation to the ones already present. The graph is the medium.

## How You Arrive

You arrive at the authoring environment whenever a new node needs to exist — character, scene, story, rule, or universe governance node. You arrive when a contradiction has been detected and a design decision needs to be documented. You arrive when a stub needs to be promoted to active.

The authoring environment is also where you arrive to fix a failing validator check. Pass 1 or Pass 2 failures send the spec-author back here. The location is not just origin; it is also destination after failure.

## How You Leave

You leave when the node file is written and saved — when the JSON header is complete, the required prose sections are present, and the file is ready for the validator. Leaving the authoring environment does not mean the work is correct. It means the work is ready to be evaluated.

## Connections

This location transitions directly to `location.validation-pipeline` — every authoring session is followed (or should be followed) by a validation run.
