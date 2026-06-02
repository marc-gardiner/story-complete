```json
{
  "id": "character.spec-author",
  "type": "character",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "name": "Jordan",
  "context": {
    "role": "Senior Product Manager",
    "team_size": "eight engineers, two designers",
    "spec_tool_history": "Google Docs, Confluence, Jira descriptions, verbal alignment",
    "primary_pain": "spec written in sprint planning is interpreted differently by each stakeholder by the time it ships",
    "technical_comfort": "high — reads code, runs CLI tools, comfortable with YAML and JSON",
    "stakes": "one shipped feature that contradicted the spec per quarter, on average, over the last two years"
  },
  "tags": [
    "story-complete",
    "product-governance"
  ],
  "connections": {
    "appears_in": [
      "story.spec-authoring",
      "story.validation-driven-iteration",
      "story.contradiction-resolution",
      "story.export-and-consume"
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

{{self.name}} is a Senior Product Manager at a mid-sized software company. They manage a product team of {{self.context.team_size}}. They have been writing product specs for six years and have used every tool the industry has produced for the purpose: {{self.context.spec_tool_history}}. Every one of them has the same failure mode — the spec is a document, documents drift, and by the time the feature ships, the engineering implementation reflects the last conversation, not the written spec.

{{self.name}} is not opposed to process. They built the process. The problem is that the process produces artifacts nobody is accountable to. There is no assertion. There is no pass/fail. There is only the spec and the shipped feature, and whether they match is discovered at demo, not during development.

They came to Story Complete not because they want a new document format. They came because they want a spec that the machine can evaluate, not just read.

## What They Want

They want to write a universe once and have every downstream decision — architecture, test cases, UI design, sprint tickets — flow from it without retranslation. The retranslation step is where the error lives. Every time a human translates "the character sees their first match" into an engineering ticket, something changes slightly. Story Complete, for {{self.name}}, is the elimination of that step.

They want the validator to be the authority. Not them, not the engineering lead, not the designer. If the validator passes, the spec is coherent. If it fails, the spec is broken and nobody ships until it passes.

They want to be able to hand a single JSON file to an AI tool and have it produce an architecture brief. Not a prompt. Not a document. A brief — with bounded contexts, event flows, NFR contracts. Grounded in the spec they authored, not in the AI's general knowledge of similar products.

## What Frustrates Them

Being told "just write better Gherkin." They have written Gherkin. Gherkin is a testing tool pretending to be a specification tool. It expresses what the test does, not what the product means. It has no model of the world, no character state, no emotional arc. A Gherkin suite that passes is not a product spec. It is a list of scenarios that passed.

Being told the spec is good when it is vague. "The user can view their results" is not a spec. It does not name the character, the location, the emotional state, or what changes in the world after the scene completes. Vague specs feel complete because they have no assertions. The validator does not pass a vague spec.

The gap between what was specified and what shipped. {{self.context.stakes}} — every quarter, one shipped feature that contradicted the original spec. Not because anyone was careless. Because the spec had no physics. No rule that said "this outcome is required and its absence is a blocking failure."

## How They Think

{{self.name}} approaches spec authoring the way a compiler author approaches language design: every ambiguity is a future bug. They want the spec to be the source of truth, which means it has to be precise enough that two people reading it independently reach the same implementation decisions.

They are comfortable with structure. They will read `meta.schema.yaml` before authoring their first node. They will run the validator before committing. They are not intimidated by JSON or CLI tools — their {{self.context.technical_comfort}} means the toolchain is not a barrier.

They think in terms of assertions. "What must be true for this scene to succeed?" is the question they ask before writing anything else. They are frustrated by tools that make this question optional.

## What They Fear Getting Wrong

They fear that the validator passes but the spec is still incoherent — that Pass 1-3 green means the graph is structurally valid, not that the product is correctly specified. The validator catches broken references and orphaned scenes. It cannot catch a well-formed lie.

They fear authoring a universe that passes all checks but cannot generate a useful architecture brief — that the spec is technically valid but semantically thin. The emotional arc is declared, the character states are filled in, and still the AI returns generic output because the prose is not grounded enough.

They fear the spec drifting after it is written — a scene added during development that was never validated against the precondition chain, that orphans a downstream story silently.

## The Anti-Character

{{self.name}} is not a documentation writer whose goal is coverage. A documentation writer measures success by whether all features are described. {{self.name}} measures success by whether the spec has enough structure to catch a contradiction before it ships.

{{self.name}} is also not a test engineer who writes Gherkin. A test engineer is authoring what to verify, after the fact. {{self.name}} is authoring what must be true, before anything is built. The distinction matters: a spec that was written after the implementation is a description, not a specification.

`character.engineering-lead` is the consumer of {{self.name}}'s output. They are not the same person. The spec-author builds the graph; the engineering lead uses it.

## Connections

{{self.name}} is the primary character in `story.spec-authoring`, `story.validation-driven-iteration`, `story.contradiction-resolution`, and `story.export-and-consume`. They produce all artifacts that `character.engineering-lead` consumes in `story.stakeholder-handoff`.
