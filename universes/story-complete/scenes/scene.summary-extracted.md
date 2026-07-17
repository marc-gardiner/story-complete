```json
{
  "id": "scene.summary-extracted",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.spec-author",
  "location": "location.serialized-output",
  "object": "object.serialized-universe",
  "scene_type": "threshold",
  "pass_threshold": 0.9,
  "prominence": "moderate",
  "preconditions": [
    "the serialized universe JSON exists and is current (scene.universe-serialized outcome: export-produced)"
  ],
  "character_state": {
    "emotional": "interested",
    "expectation": "The prose sections in the serialized JSON are complete enough to stand alone as a stakeholder-readable narrative",
    "fear": "The prose sections were authored as schema scaffolding rather than as readable narrative \u2014 they will not be legible to a non-technical stakeholder"
  },
  "character_state_after": {
    "emotional": "trusting",
    "shift": "The narrative summary is assembled; it tells the product story in terms a non-technical stakeholder can evaluate; the review session can proceed"
  },
  "world_change": [
    {
      "id": "summary-ready",
      "description": "Prose sections from the serialized universe have been extracted and assembled into a stakeholder-readable narrative: story journeys, scene setups and expected outcomes, and rule assertions in plain language",
      "outcome_type": "state-change"
    },
    {
      "id": "summary-format-explained",
      "description": "The summary format is curated \u2014 not a raw JSON dump and not a flat markdown export, but story journeys + scene expected outcomes + rule assertions; this selection answers architecture questions without requiring knowledge of the NSM schema",
      "outcome_type": "explanation"
    }
  ],
  "tags": [
    "story-complete",
    "product-governance",
    "happy-path"
  ],
  "expected_outcomes": [
    {
      "id": "scene.summary-extracted/o1",
      "outcome": "**Every story's `the_journey` prose is extracted** \u2014 the journey narratives are the primary stakeholder artifact."
    },
    {
      "id": "scene.summary-extracted/o2",
      "outcome": "**Every rule's `assertion` field is extracted** \u2014 the NFR contracts are the primary engineering input."
    },
    {
      "id": "scene.summary-extracted/o3",
      "outcome": "**The assembled summary is readable without knowledge of the Story Complete schema** \u2014 no raw JSON, no node IDs in isolation, no unexplained technical terms."
    },
    {
      "id": "scene.summary-extracted/o4",
      "outcome": "**The summary reflects the current validated state of the universe** \u2014 not a stale export, not a manually-maintained document."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.universe-serialized"
    ],
    "leads_to": [
      "scene.narrative-reviewed"
    ],
    "rules_in_effect": [
      "rule.scene-as-fixture"
    ]
  }
}
```

# Scene: Summary Extracted

## Setup

The serialized universe JSON exists (`scene.universe-serialized` outcome `export-produced`). {{character.name}} is preparing for the stakeholder review session. They need to extract the human-readable portions of the spec — the narrative prose that tells the product story — and assemble them into a format suitable for the engineering lead.

The full JSON is not the review artifact. The engineering lead does not read 200KB of structured JSON. They read story journeys, scene summaries, and rule assertions extracted from it.

## The Interaction

{{character.name}} reads the serialized JSON. They iterate through the `nodes` array, filtering to `type: story` nodes. For each story, they extract the `sections.the_journey` prose — the narrative arc summary written for a stakeholder audience.

For each story's scenes, they extract `sections.expected_outcomes` — the assertion list for each scene, which is both a test specification and a plain-language description of what success looks like.

They extract the rule nodes and pull `header.assertion` from each — the measurable NFR contracts.

The assembled summary reads like a product narrative: what journey the character takes, what success looks like at each step, and what physics govern the system. It is readable by a product manager, an engineering lead, or an executive without prior knowledge of the Story Complete schema.

{{character.name}} prepares this summary in whatever format works for the review session: a shared document, a structured Markdown file, or a presentation. The extraction is manual in Phase 3; Phase 4 will automate it via reasoning modules.

## Expected Outcomes

- **Every story's `the_journey` prose is extracted** — the journey narratives are the primary stakeholder artifact. `severity: blocking`
- **Every rule's `assertion` field is extracted** — the NFR contracts are the primary engineering input. `severity: blocking`
- **The assembled summary is readable without knowledge of the Story Complete schema** — no raw JSON, no node IDs in isolation, no unexplained technical terms. `severity: warning`
- **The summary reflects the current validated state of the universe** — not a stale export, not a manually-maintained document. `severity: warning`

## When It Goes Wrong

**The story prose sections are too thin.** The journey prose was written as a structural scaffold, not as a readable narrative. It describes what happens in schema terms ("the character transitions from state A to state B") rather than in narrative terms ("{{character.name}} arrives with her first node authored and finds the validator telling her definitively whether the schema contract has been met"). The prose must be rewritten.

**The rule assertions are too technical.** `rule.determinism-boundary.assertion` is written for an implementer. The engineering lead can read it, but an executive cannot. {{character.name}} prepares plain-language paraphrases alongside the raw assertions for the review session.

## World Change

After this scene, a stakeholder-readable narrative summary has been assembled from the serialized universe. `summary-ready` is produced. The review session can proceed.

## Connections

This scene follows from `scene.universe-serialized` and leads to `scene.narrative-reviewed`.
