```json
{
  "id": "story.plugin-assisted-authoring",
  "type": "story",
  "version": "1.1",
  "status": "active",
  "owned_by": "story-complete-team",
  "character": "character.spec-author",
  "story_type": "core-journey",
  "scenes": [
    "scene.spec-validated-in-cowork",
    "scene.cowork-validation-silently-skipped"
  ],
  "entry_conditions": [
    "node-authored: at least one node file exists in the universe directory (scene.node-authored outcome)"
  ],
  "world_effects": [
    "the author has corrected the model and re-validated inside one surface, without writing JSON and without opening a terminal",
    "the author knows what the surface guarantees and what it does not — feedback, never enforcement; the merge gate is the gate"
  ],
  "emotional_arc": [
    {
      "scene": "scene.spec-validated-in-cowork",
      "beat": "compression — the feedback loop collapses from a context switch into the conversation the author was already having; a finding arrives as a question about the product rather than as an error about a file"
    },
    {
      "scene": "scene.cowork-validation-silently-skipped",
      "beat": "disillusion, and the useful kind — the surface goes quiet and the author learns that silence is not a pass. Trust moves from the surface to the merge gate, which is where it should have been"
    }
  ],
  "tags": ["story-complete", "product-governance"],
  "connections": {
    "leads_to": ["story.validation-driven-iteration"],
    "contrasts_with": ["story.spec-authoring"]
  }
}
```

# Story: Plugin-Assisted Authoring

## The Journey

{{character.name}} is a product manager. Authoring and validation have always been two surfaces for them, and the second one was a terminal — which meant, in practice, that validation was somebody else's job and arrived days later as a comment on a ticket.

The plugin collapses that. It is installed once and present in every project afterwards: an authoring skill that knows the narrative model, and the validator itself reachable from the conversation. {{character.name}} describes a scene in prose. The structure is written for them. The passes run against the folder they are working in.

Then a finding arrives — and the shape of it is the point. Not a rule ID and a field path, but a question: *this scene assumes the candidate already has a match to review, and nothing in the model produces one yet.* {{character.name}} recognises a gap that survived three sprint plannings because nobody was ever forced to say when matching happens. They answer it. The model gets a scene it was missing.

The second half of the journey is less comfortable and more important. In another session the surface goes quiet — a policy, a session mode, a dropped hook, it does not matter which, and {{character.name}} cannot tell which. No finding appears, and for a while they read that as approval. The pull request tells them otherwise.

What they end up with is a correct model of their own tooling: the surface gives them fast feedback where they are already working, and the merge gate is what actually guarantees anything. Those are two different promises, and believing the first is the second is the failure this story exists to prevent.

## How We Know It Worked

- The author corrected at least one validation finding without opening a terminal and without writing JSON
- Every finding they saw was in plain language — no rule ID, no field path
- An unsatisfiable precondition was raised as a question about the missing scene, not resolved by inventing one
- A session in which validation did not run was reported as not-run, and the author did not read the silence as a pass
- Nothing in the surface — skill, manifest, or reported result — described it as a gate

## Where It Can Go Wrong

The most damaging failure is invention. Asked to make a check pass, the surface authors the missing upstream scene instead of surfacing the gap. The finding disappears and the gap does not, and the exercise has produced the opposite of its value: the graph now hides an unmade decision behind a scene nobody chose to have.

The second is a claimed guarantee. If the packaging says every edit is checked and the mechanism that would check it is silently unavailable, the claim is false wherever it is installed and nobody finds out — a silent check fails silently by definition. The surface therefore claims feedback and nothing more, and the merge gate carries the guarantee.

The third is slow trust decay in the other direction. Findings that arrive untranslated cost the author a step rather than saving one, and an author who has to ask what a finding means twice will stop reading them.

## Connections

Leads to `story.validation-driven-iteration` — feedback in the authoring surface supplements the full pipeline; it does not replace it. Contrasts with `story.spec-authoring`, where the same author validates from a terminal: the nodes and the passes are identical, and only the surface and the vocabulary differ.

This story was rewritten when the Obsidian plugin was retired (see `object.obsidian-plugin`, deprecated 2026-07-21). The journey it describes — closing the authoring-validation loop for someone who does not live in a terminal — is unchanged. The vehicle is not.
