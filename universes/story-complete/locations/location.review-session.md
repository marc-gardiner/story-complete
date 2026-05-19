```json
{
  "id": "location.review-session",
  "type": "location",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "spine_function": "return",
  "system_state": "{ export_produced: true, summary_extracted: true, stakeholders_present: true }",
  "tags": ["story-complete", "product-governance"],
  "connections": {
    "reached_from": ["location.serialized-output"],
    "characters_who_visit": ["character.spec-author", "character.engineering-lead"],
    "objects_present": ["object.serialized-universe"],
    "rules_in_effect": ["rule.scene-as-fixture"]
  }
}
```

# Location: The Review Session

## What This Place Is

The review session is the state of the world in which the validated spec is being consumed by stakeholders. The spec-author is present as the author. The engineering lead is present as a consumer. The artifact under review is a narrative summary, an architecture brief, or a structured set of outputs derived from the serialized universe.

This is the return point. The spec-author departed from the authoring environment, traversed the validation pipeline and the serialized output, and has now returned — in a different form — with evidence that the spec is coherent. The review session is where that evidence is evaluated by the people who will build from it.

## The Atmosphere

The review session has a different quality depending on whether the spec-author arrives with a clean validation pass or with warnings. A clean pass gives the spec-author authority to say: the graph is internally consistent, the precondition chains are satisfiable, the coverage checks passed. The review can focus on product decisions, not spec integrity.

With warnings, the review session is a negotiation. The warnings are documented. The engineering lead reads them. Decisions are made: acknowledge and continue, or return to authoring to address. The validator's warning is not a blocker in the review session — it is a prompt for a conversation.

The engineering lead arrives here as a reader, not an editor. They do not author nodes. They evaluate whether the spec is sufficient to drive architecture and implementation decisions. If it is not, they send the spec-author back to the authoring environment with specific questions.

## What Is Present Here

The serialized universe (`object.serialized-universe`) is present as an artifact — typically in a reduced or extracted form. The engineering lead does not read the full 200KB JSON. They read the prose sections from specific scenes, the object node summaries, and the rule assertions. The spec-author has extracted the relevant portions.

## How You Arrive

You arrive at the review session after assembling outputs from the serialized universe at `location.serialized-output`. You have extracted the narrative summaries, identified the object candidates, and prepared the architecture-relevant rule assertions.

## How You Leave

A successful review session ends with the engineering lead having sufficient context to begin architectural design from the spec. The narrative is accepted. The object boundaries are understood. The NFR contracts are identified. The review session does not produce more nodes — it produces a decision to proceed.

An unsuccessful review session ends with the spec-author returning to `location.authoring-environment` with specific questions that the current spec cannot answer.

## Connections

This location is reached from `location.serialized-output`. It is the final location in the Story Complete product narrative spine.
