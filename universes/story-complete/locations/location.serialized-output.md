```json
{
  "id": "location.serialized-output",
  "type": "location",
  "version": "1.1",
  "status": "active",
  "owned_by": "story-complete-team",
  "spine_function": "acquisition",
  "system_state": "{ validation_passed: true, export_produced: true, json_file_present: true }",
  "tags": ["story-complete", "product-governance"],
  "connections": {
    "reached_from": ["location.validation-pipeline"],
    "leads_to": ["location.review-session", "location.conformance-check"],
    "characters_who_visit": ["character.spec-author"],
    "objects_present": ["object.serialized-universe"]
  }
}
```

# Location: The Serialized Output

## What This Place Is

The serialized output is the state of the world after the validator has passed and `tools/serialize.py` has run. The universe now exists as a single JSON file: all node headers, all prose, all edges, structured for AI consumption and downstream processing. This is the acquisition point — the place where the spec-author picks up the artifact that enables every downstream use.

The location is a file on disk. `universes/{name}/{name}.json`. But the location is not the file — it is the state in which the spec is ready to be used by tools and people who did not author it.

## The Atmosphere

There is a completeness here that the authoring environment and the validation pipeline do not have. The authoring environment is where work is in progress. The validation pipeline is where work is judged. The serialized output is where work is finished — for this iteration.

The JSON file is large and dense. It contains every node header, every prose section, every edge. It is not meant to be read by a human directly. It is meant to be injected into an AI context window, parsed by downstream tools, or fed to the architecture and UI brief generators. The human-readable version is the markdown. The machine-readable version is the JSON.

## What Is Present Here

The serialized universe (`object.serialized-universe`) is the only object at this location. It is the output of `tools/serialize.py` and the input to every downstream consumer: AI tools, architecture brief generators, Gherkin exporters, Jira connectors.

## How You Arrive

You arrive at the serialized output by running `python tools/serialize.py --universe {name}` after validation passes. The file is written to `universes/{name}/{name}.json`. The spec-author arrives here when they are ready to consume the spec rather than author it.

## How You Leave

You leave toward `location.review-session` when you have assembled an artifact from the serialized output to share with stakeholders. You leave toward an AI tool's context window when you are using the spec for architecture or test generation.

## Connections

This location is reached from `location.validation-pipeline`. It transitions to `location.review-session` when outputs are assembled for stakeholder consumption.
