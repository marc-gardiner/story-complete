```json
{
  "id": "scene.checked-thing",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "primary_character": "character.tester",
  "location": "location.bench",
  "object": "object.thing",
  "scene_type": "standard",
  "coverage_role": "happy-path",
  "pass_threshold": 1.0,
  "prominence": "moderate",
  "world_change": [
    { "id": "thing-checked", "description": "the thing was checked", "outcome_type": "verification" }
  ],
  "expected_outcomes": [
    { "id": "scene.checked-thing/o1", "outcome": "**The thing is checked** - and the result recorded." }
  ]
}
```

# Scene: Checked Thing

## Setup

A thing exists and is ready to be checked.

## The Interaction

The thing is checked.

## Expected Outcomes

- **The thing is checked** - and the result recorded.

## When It Goes Wrong

**The thing cannot be reached.** The check is inconclusive.

## World Change

After this scene, `thing-checked` holds.
