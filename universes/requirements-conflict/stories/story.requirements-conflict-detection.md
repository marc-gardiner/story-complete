```json
{
  "id": "story.requirements-conflict-detection",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "character": "character.product-manager",
  "owned_by": "product-team",
  "tags": ["requirements-conflict", "product-governance"],
  "story_type": "core-journey",
  "scenes": [
    "scene.requirement-drafting",
    "scene.performance-req-approved",
    "scene.completeness-req-conflict-flagged"
  ],
  "entry_conditions": [],
  "world_effects": [
    "The 500ms response latency NFR is in the approved requirements set",
    "The completeness requirement is held in conflict-flagged status pending human resolution",
    "The PM has been presented with explicit resolution paths for the conflict"
  ],
  "connections": {
    "follows_from": [],
    "leads_to": ["story.design-validation"],
    "contrasts_with": [],
    "foreshadows": []
  }
}
```

# Story: Requirements Conflict Detection

## The Journey

The product manager arrives at the requirements registry with two requirements to author — one non-functional (response latency) and one functional (recommendation completeness). Both come directly from stakeholder conversations and both reflect real user needs. The PM authors the performance requirement, it passes peer review, and it enters the approved set cleanly. The PM then authors the completeness requirement. It also passes peer review. When the PM confirms the approval, the conflict checker flags a contradiction: the completeness requirement asserts that all historical activity must be processed per query, which is incompatible with the 500ms latency ceiling given current system performance characteristics. The completeness requirement does not enter the approved set. The story ends with the PM holding a conflict report — two requirements that cannot both be true — and three resolution paths to choose from.

This is not a failure of the PM's judgment. Both requirements are legitimate. The conflict is an emergent property of their combination. The value of the conflict detection story is that this contradiction is surfaced at authoring time, not at design review — before any engineering effort has been invested in satisfying an impossible brief.

## How We Know It Worked

- The performance NFR enters the approved set after peer review with no conflict
- The completeness requirement triggers the conflict checker when submitted for approval
- The conflict report identifies both requirement IDs and the specific world-state assertions that cannot coexist
- The completeness requirement is quarantined in conflict-flagged status — it does not enter the approved set
- The PM has actionable resolution paths, not a generic error

## Where It Can Go Wrong

The most dangerous failure in this story is a false negative in the conflict checker — both requirements pass and enter the approved set simultaneously. Engineering receives a brief that asserts two incompatible world states and must either choose one silently or escalate. The cost of this failure is proportional to how far into design work the contradiction is discovered.

The second failure mode is the PM dismissing the conflict flag without recording a resolution. The conflict report appears, the PM reads it, and closes the report without selecting a path forward. The approved set is frozen until the PM returns and records a resolution.

## Connections

This story leads to `{{connections.leads_to.0}}` once the requirements conflict is resolved. The resolution of the conflict (scoping the completeness requirement to 90 days) is not modelled as a scene — it is the world-state change that enables the entry condition for the design validation story.
