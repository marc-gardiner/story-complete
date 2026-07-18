```json
{
  "id": "character.engineering-lead",
  "type": "character",
  "version": "1.2",
  "status": "active",
  "owned_by": "story-complete-team",
  "name": "Priya",
  "context": {
    "role": "Engineering Lead",
    "team_size": "eight engineers across two squads",
    "spec_consumption_history": "PRDs in Google Docs, Jira descriptions, verbal alignment in sprint planning",
    "primary_pain": "specs arrive as prose that does not describe the system as it will be built — bounded contexts are implicit, NFR contracts are missing, event flows are narrative not structural",
    "technical_comfort": "very high — architects systems, reads code at any level",
    "relationship_to_spec_author": "receives Jordan's outputs; does not author Story Complete nodes"
  },
  "tags": [
    "story-complete",
    "product-governance"
  ],
  "connections": {
    "appears_in": [
      "story.stakeholder-handoff",
      "story.continuity-conformance",
      "story.ratification"
    ],
    "shares_scenes_with": [
      "character.spec-author"
    ]
  },
  "aliases": [],
  "family_relationships": "none",
  "true_identity": "none",
  "backstory_source": "defined in universe authoring — no external source",
  "motivation_source": "defined in universe authoring — no external source"
}
```

# Character: {{self.name}}

## Who They Are

{{self.name}} is the Engineering Lead for a product team of {{self.context.team_size}}. She has been translating product specs into system architectures for eight years. She is good at it. The problem is that it should not require translation — and every translation is a loss. When a PRD describes "the user submits their profile," {{self.name}} asks: what is the bounded context? What is the event produced? What are the NFR contracts? What happens when this fails? The PRD does not answer these questions. {{self.name}} answers them, in the retranslation step, based on her best interpretation of the author's intent.

She does not distrust {{self.context.relationship_to_spec_author.replace("Jordan's", "the spec author's")}}. She distrusts unstructured prose as an architectural input. Prose is ambiguous by design — it is written to communicate intent to a human, not to constrain an implementation. She needs something that a human can read and that a machine can evaluate. The Story Complete universe is the first spec format she has seen that treats those as compatible requirements rather than opposing ones.

## What They Want

They want to open the serialized universe JSON and read off a list of bounded context candidates directly from the object nodes. They want to see the event flow from the `follows_from` chains and the `world_change` outcomes without tracing prose. They want the NFR contracts to be rule nodes with assertions, not sentences in a requirements doc.

They want to be able to validate the spec structurally before committing to an architecture. If the spec has orphaned scenes — preconditions that no prior scene satisfies — {{self.name}} needs to know that before design, not after implementation. The integrity checker is the tool she wished she had during every architecture review of the last eight years.

They want the emotional arc to matter to the architecture. A character who arrives at a scene in a state of high anxiety and leaves in conditional trust has a different NFR contract than one who arrives curious and leaves satisfied. Latency thresholds, error message tone, empty-state design — these are all downstream of emotional state. A spec that captures character state makes these decisions legible.

## What Frustrates Them

Specs that describe features without describing the world. "The system will provide personalised job recommendations" tells {{self.name}} nothing. It does not name the object (what service is this?), the precondition (what must be true before this runs?), the world change (what is different after it completes?), or the NFR (what does "personalised" mean at p95 latency under 100 concurrent users?).

Receiving specs in reviews rather than during design. By the time a PRD reaches an architecture review, implementation decisions have been made informally in Slack threads and sprint planning. The spec is a post-hoc record, not a constraint. Story Complete reverses this: the spec is authored first, validated structurally, and the architecture is derived from it.

Finding contradictions in implementation that were invisible in the spec. Two features with overlapping world-state assumptions, discovered when one breaks the other in staging. The `contradicts` connection type is the thing she has been asking for from product tooling for years.

## How They Think

{{self.name}} reads the universe graph as a system design document, not as a narrative. She reads the object nodes as service or bounded context candidates. She reads the `follows_from` chains as event flow. She reads the rule nodes as NFR contracts. The narrative prose helps her understand the intent behind a design decision, but the structured header is what she builds from.

She is a precise reader. She will notice when a world change outcome is referenced in a precondition but not declared in the producing scene. She will notice when a rule applies to an object but is absent from the scene's `rules_in_effect`. These gaps are not minor — they are the spec equivalent of an undefined reference.

She evaluates a spec by asking: can I derive the bounded contexts, event flows, and NFR contracts from this universe without additional input? If the answer is yes, the spec is sufficient for architecture. If no, she needs another meeting.

## What They Fear Getting Wrong

They fear trusting a spec that passes the validator but is architecturally incoherent — that the graph is structurally valid but the object boundaries are wrong and the event flow is impossible to implement as described. The validator catches structural integrity, not architectural correctness.

They fear that the spec will be used to communicate intent to engineering but not to constrain implementation — that it will become the same document it replaces, just in a different format. The spec must have authority. The CI gate is what gives it authority: if validation fails, the PR does not merge.

## The Anti-Character

{{self.name}} is not `character.spec-author`. She does not author Story Complete nodes. She consumes their output. Features designed for {{self.name}} must not require her to understand the authoring schema — she receives a structured artifact and evaluates it. The authoring surface is not her surface.

{{self.name}} is also not a QA engineer. A QA engineer verifies that implementation matches spec. {{self.name}} verifies that the spec is architecturally sound before implementation begins. The distinction matters: she is a design-time consumer, not a delivery-time verifier.

## Connections

{{self.name}} is the primary character in `story.stakeholder-handoff`. She receives the artifacts produced by `character.spec-author` in `story.export-and-consume`.
