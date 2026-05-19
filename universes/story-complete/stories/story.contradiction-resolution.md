```json
{
  "id": "story.contradiction-resolution",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "character": "character.spec-author",
  "story_type": ["recovery", "adversarial"],
  "scenes": [
    "scene.contradiction-flagged",
    "scene.contradiction-resolved"
  ],
  "entry_conditions": [
    "at least one scene in the universe has a connections.contradicts entry"
  ],
  "world_effects": [
    "the contradicting scenes have been corrected or updated with a documented design decision",
    "the contradicts connections have been removed",
    "the universe passes Pass 3 with no contradiction-related failures"
  ],
  "tags": ["story-complete", "product-governance"],
  "connections": {
    "contrasts_with": ["story.validation-driven-iteration"]
  }
}
```

# Story: Contradiction Resolution

## The Journey

At some point in the authoring process, the validator finds two scenes whose expected outcomes conflict. In the product-spec genre, this is a blocking failure. The spec cannot proceed until the contradiction is resolved.

This story is not a failure of the system. It is the system working correctly. A contradiction that is visible in the graph as a blocking validator failure is strictly better than a contradiction that is invisible in the implementation as a runtime conflict. The validator moved the detection cost from staging to authoring.

{{character.name}} reads the failure. The validator has named both scenes and described the conflict. They read both scenes carefully, understanding what outcome each scene expects and why those outcomes cannot both be true. They identify the design question the contradiction represents.

They make the decision. Not delete — decide. Which outcome is correct? Or, if neither is wrong but a choice must be made, what is the rationale? They document the decision in the corrected scene's prose. They update both scenes. They remove the `contradicts` connection.

The validator runs again. No contradiction. The story ends.

## How We Know It Worked

- The validator reports no `contradicts`-related failures or warnings after resolution
- Both endpoint scenes have been updated — not just the one that was wrong
- The design decision is documented in prose legible to a reader who arrives without knowing the scene's history
- The resolution did not introduce a new failure (new broken reference, new unsatisfiable precondition)

## Where It Can Go Wrong

The most common failure is treating resolution as deletion — removing the `contradicts` connection without updating the expected outcomes. The graph looks clean. The conflict is still present. It will surface in implementation.

The second failure mode is a resolution cascade: correcting one scene's outcome invalidates a downstream precondition, which requires updating a second scene, which changes a world_change that a third scene depends on. This is the graph being honest about the extent of a design decision. The spec-author works through it.

## Connections

This story contrasts with `story.validation-driven-iteration` — both are validator-driven, but validation-driven iteration resolves graph coherence while contradiction resolution resolves a design conflict. The tools are the same; the work is different.
