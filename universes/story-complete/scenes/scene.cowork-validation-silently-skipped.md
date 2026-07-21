```json
{
  "id": "scene.cowork-validation-silently-skipped",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.spec-author",
  "location": "location.authoring-environment",
  "object": "object.cowork-authoring-surface",
  "scene_type": [
    "standard",
    "adversarial"
  ],
  "coverage_role": "adversarial",
  "pass_threshold": 1.0,
  "prominence": "moderate",
  "preconditions": [
    "node-authored: at least one node file exists in the universe directory with a complete JSON header and required prose sections (scene.node-authored outcome)"
  ],
  "character_state": {
    "emotional": "confident",
    "expectation": "The model is being checked as they author it, because that is what the surface was installed to do",
    "fear": "None — and that is the condition this scene exists to model. An author who suspected the check had not run would go and look"
  },
  "character_state_after": {
    "emotional": "skeptical",
    "shift": "They have learned that the surface is advisory, not a gate — and that the absence of a finding proves nothing. Trust has moved from the surface to the merge gate, which is where it belonged"
  },
  "world_change": [
    {
      "id": "unchecked-state-declared",
      "description": "The surface has stated that it did not validate — naming what was not run rather than returning nothing — so the author knows the silence is an absence of checking and not an absence of problems",
      "outcome_type": "signal"
    }
  ],
  "tags": [
    "story-complete",
    "product-governance"
  ],
  "expected_outcomes": [
    {
      "id": "scene.cowork-validation-silently-skipped/o1",
      "outcome": "**A validation that did not run is reported as not-run, never as clean** — the surface distinguishes \"no findings\" from \"not checked\" and says which one occurred."
    },
    {
      "id": "scene.cowork-validation-silently-skipped/o2",
      "outcome": "**No component of the surface claims to enforce** — nothing in the skill, the manifest, or the reported result describes this surface as a gate, because a gate that can be skipped is not one."
    },
    {
      "id": "scene.cowork-validation-silently-skipped/o3",
      "outcome": "**The merge gate reaches the finding the surface did not** — the change is stopped at the pull request, so a skipped local check costs a round trip and never a wrong merge."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.node-authored"
    ],
    "contrasts_with": [
      "scene.spec-validated-in-cowork"
    ],
    "rules_in_effect": [
      "rule.determinism-boundary"
    ]
  }
}
```

# Scene: Cowork Validation Silently Skipped

## Setup

{{character.name}} has authored a node (`scene.node-authored`, outcome `node-authored`) and is working exactly as they were in `scene.spec-validated-in-cowork` — same surface, same connected folder, same plugin.

One thing is different, and they cannot see it. The validation step did not run. There are several ways to arrive here and the author can distinguish none of them: a hook the environment declared and then dropped without reporting it; an MCP server the org disabled by policy; a session mode in which the local server is not available at all; or a model that simply did not elect to call the tool on this turn.

## The Interaction

{{character.name}} describes a scene. The surface writes the node. The conversation continues.

Nothing is flagged. No finding appears. To the author this is indistinguishable from the previous session, where nothing was flagged because nothing was wrong. They carry on, and the model they are building acquires an unreachable scene that nobody is going to mention.

The absence is the whole of the failure. There is no error, no warning, no degraded-mode banner — the check that did not happen leaves no trace of not having happened, which is precisely what makes it dangerous. **A green surface that validated nothing is worse than a red one, because the author believes they were checked.**

The correct behaviour is to make the absence loud. The surface reports what it did not run and why — *"I could not reach the validator in this session, so nothing below has been checked"* — and the author knows to treat the model as unverified until the pull request. That report is not a nicety; it is the difference between an advisory tool and a misleading one.

The change goes to a pull request. The merge gate runs the same passes in the runner, finds the unreachable scene, and blocks. {{character.name}} learns two things: that this specific scene is broken, and that the surface they were trusting is not the thing that guarantees correctness. The second lesson is the more valuable one, and this scene exists so that it is learned from a blocked pull request rather than from a shipped feature.

## Expected Outcomes

- **A validation that did not run is reported as not-run, never as clean** — the surface distinguishes "no findings" from "not checked" and says which one occurred.
- **No component of the surface claims to enforce** — nothing in the skill, the manifest, or the reported result describes this surface as a gate, because a gate that can be skipped is not one.
- **The merge gate reaches the finding the surface did not** — the change is stopped at the pull request, so a skipped local check costs a round trip and never a wrong merge.

## When It Goes Wrong

**The surface reports a pass it did not earn.** Asked whether the model is valid, it answers from the conversation rather than from a tool call it never made. This is the worst available outcome: a fabricated verdict is not a missing check, it is a false one, and it survives review because it looks exactly like the real thing.

**Enforcement is claimed in the packaging.** The plugin ships a validation hook and the documentation says every edit is checked. The hook is dropped by the environment without an error, so the claim is false everywhere it is installed and true nowhere — and no one finds out, because the failure mode of a silent hook is silence.

**The author stops opening pull requests.** Having been told the surface checks their work, they treat the merge gate as a formality and batch a fortnight of authoring into one review. The gate still catches everything; it catches it far too late to be cheap to fix.

## World Change

`unchecked-state-declared` is produced: the author has been told that validation did not run, so the silence is legible as an absence of checking rather than an absence of problems. No conformance claim is produced by this scene, and that is the point — nothing here licenses anyone to believe the model was checked.

## Connections

Follows from `scene.node-authored`. Contrasts with `scene.spec-validated-in-cowork` — same character, same location, same object, opposite outcome. There the surface produces a finding and the author acts on it; here it produces nothing and the author must not read that as approval. The pair is the design boundary of the whole object: what it does when it works, and what it must say when it does not.
