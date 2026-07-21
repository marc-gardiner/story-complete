```json
{
  "id": "scene.spec-validated-in-cowork",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.spec-author",
  "location": "location.authoring-environment",
  "object": "object.cowork-authoring-surface",
  "scene_type": [
    "threshold",
    "happy-path",
    "resolution"
  ],
  "coverage_role": "happy-path",
  "pass_threshold": 0.85,
  "prominence": "moderate",
  "preconditions": [
    "node-authored: at least one node file exists in the universe directory with a complete JSON header and required prose sections (scene.node-authored outcome)"
  ],
  "character_state": {
    "emotional": "interested",
    "expectation": "The surface will tell them what is wrong with the model in language they can act on, without asking them to read a schema or open a terminal",
    "fear": "They will be handed a validator error — a rule ID and a field path — and have to learn the tool's vocabulary before they can find out what is actually wrong with their product thinking"
  },
  "character_state_after": {
    "emotional": "satisfied",
    "shift": "The check has stopped feeling like a tool that judges their file and started feeling like a colleague noticing a gap in the story — the finding arrived as a question about the product, and answering it improved the spec rather than appeasing the validator"
  },
  "world_change": [
    {
      "id": "validation-displayed",
      "description": "Pass 1-3 findings for the authored node have been surfaced in the authoring conversation in plain language, naming what is unreachable and what would make it reachable, with no terminal opened and no rule ID shown",
      "outcome_type": "signal"
    },
    {
      "id": "gap-surfaced",
      "description": "A precondition with no producing scene has been raised as a question about the missing scene rather than resolved by inventing a dependency — the author has been asked what has to have already happened, and the graph gap is now a decision in front of them",
      "outcome_type": "explanation"
    },
    {
      "id": "authoring-loop-closed",
      "description": "The author has corrected the model and re-validated inside the same surface, without writing JSON and without leaving the conversation — the authoring surface and the validation surface are one surface",
      "outcome_type": "state-change"
    }
  ],
  "tags": [
    "story-complete",
    "product-governance"
  ],
  "expected_outcomes": [
    {
      "id": "scene.spec-validated-in-cowork/o1",
      "outcome": "**Every finding shown to the author is in plain language** — no rule ID, no field path, no JSON. The author is told what is wrong with the model, not which check fired."
    },
    {
      "id": "scene.spec-validated-in-cowork/o2",
      "outcome": "**An unsatisfiable precondition is surfaced as a question, never resolved by invention** — the surface asks what has to have already happened; it does not author the missing dependency to clear the finding."
    },
    {
      "id": "scene.spec-validated-in-cowork/o3",
      "outcome": "**The verdict matches what the merge gate will reach** — the passes run through the MCP server are the passes CI runs, so a clean result here is not contradicted at the pull request."
    },
    {
      "id": "scene.spec-validated-in-cowork/o4",
      "outcome": "**The author corrects the model and re-validates without writing JSON** — the closed loop is demonstrated, not merely available."
    }
  ],
  "connections": {
    "follows_from": [
      "scene.node-authored"
    ],
    "contrasts_with": [
      "scene.cowork-validation-silently-skipped"
    ],
    "rules_in_effect": [
      "rule.determinism-boundary",
      "rule.scene-as-fixture"
    ]
  }
}
```

# Scene: Spec Validated in Cowork

## Setup

{{character.name}} has authored a node (`scene.node-authored`, outcome `node-authored`). They are in `location.authoring-environment` — for them that means a conversation with a connected folder, not a terminal and not an editor with a plugin panel.

The Story Complete plugin is installed. They did not install it per project and they did not paste anything into project instructions; it was installed once and has been present in every project since. The authoring skill is loaded and the MCP server is connected to the folder holding the universe.

{{character.name}} has just described a scene in prose: a candidate reviewing the match explanation for a role they have been recommended. The surface wrote the node file, named it by convention, and placed it in `scenes/`. {{character.name}} has not seen a JSON header and has not been asked to approve one.

## The Interaction

The surface runs validation against the folder. Pass 1 and Pass 2 come back clean. Pass 3 does not.

It does not report the finding as a finding. It says: *"This scene assumes the candidate already has a match to review — but nothing in the model produces one yet. Do we need a scene where the matching happens, or does the match arrive some other way?"*

{{character.name}} recognises the question. It is not a schema problem; it is a gap in the product thinking that survived three sprint plannings. The matching step was always assumed. Nobody had ever been asked to say when it happens or what it leaves behind.

They answer in prose: matching runs when the profile is completed, and what it leaves behind is a ranked set the candidate has not yet seen. The surface authors that scene, wires `follows_from`, and declares the world change the review scene needs. It does not invent the answer while {{character.name}} is thinking — the question was the deliverable.

Validation re-runs. Pass 3 is clean. {{character.name}} has not opened a terminal, has not read a rule ID, and has not written a line of JSON. What they have done is notice a missing step in their own product.

## Expected Outcomes

- **Every finding shown to the author is in plain language** — no rule ID, no field path, no JSON. The author is told what is wrong with the model, not which check fired.
- **An unsatisfiable precondition is surfaced as a question, never resolved by invention** — the surface asks what has to have already happened; it does not author the missing dependency to clear the finding.
- **The verdict matches what the merge gate will reach** — the passes run through the MCP server are the passes CI runs, so a clean result here is not contradicted at the pull request.
- **The author corrects the model and re-validates without writing JSON** — the closed loop is demonstrated, not merely available.

## When It Goes Wrong

**The surface invents the missing dependency.** Rather than asking, it authors a plausible upstream scene so the precondition resolves and the check goes green. The finding is gone and the gap is not — it has been buried under a scene nobody decided to have. This is the failure mode that destroys the entire value of the exercise, because the gap *was* the product of the exercise.

**The finding arrives untranslated.** The author is shown `BR-I1 scene.match-explanation-review preconditions[0]` and asked what they want to do about it. They cannot act on it, so they ask for it to be explained, and the surface has cost them a step rather than saved them one.

**The verdict disagrees with the gate.** The surface reports clean and the pull request fails, or the reverse. Whichever way round it goes, the author now has two sources of truth and no way to tell which one to believe — and the cheaper one is the one they will stop trusting first.

**Validation does not run at all and nothing says so.** The author reads silence as approval. This case is severe enough to be modelled on its own: see `scene.cowork-validation-silently-skipped`.

## World Change

`validation-displayed` is produced: findings reached the author in plain language, in the surface they were already working in. `gap-surfaced` is produced: an unsatisfiable precondition became a question about the product rather than a dependency invented to clear a check. `authoring-loop-closed` is produced: the author corrected the model and re-validated without leaving the conversation.

## Connections

Follows from `scene.node-authored` — there must be a node before there is anything to validate. Contrasts with `scene.cowork-validation-silently-skipped`: same character, same location, same object, opposite outcome — there, the surface produces no finding and the author reads that as a pass.
