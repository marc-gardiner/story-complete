```json
{
  "id": "scene.scene-a",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test-harness",
  "primary_character": "character.support-char",
  "location": "location.support-loc",
  "object": "object.support-obj",
  "tags": ["test-corpus"],
  "resolution_note": "design decision documented: scene-b wins",
  "connections": {
    "follows_from": [],
    "leads_to": [],
    "contrasts_with": [],
    "contradicts": ["scene.scene-b"],
    "rules_in_effect": []
  }
}
```

# Scene: Scene A (Test Fixture)

This scene declares `contradicts: [scene.scene-b]`. The contradiction is unresolved — no design decision has been documented and neither scene has been updated to reflect a resolution. Pass 3 must block until the contradiction is resolved.

The contradiction can only be resolved by: (a) correcting one scene so it no longer conflicts, or (b) documenting the design decision explicitly and updating both scenes accordingly. Removing the `contradicts` connection without doing either is not permitted.

## Setup
Test fixture — not evaluated for prose quality.

## The Interaction
Test fixture.

## Expected Outcomes
- The character achieves outcome X.

## When It Goes Wrong
Test fixture.

## World Change
Test fixture.

## Connections
Contradicts: `scene.scene-b` (unresolved — intentional for this fixture).
