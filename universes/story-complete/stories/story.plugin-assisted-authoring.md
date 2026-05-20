```json
{
  "id": "story.plugin-assisted-authoring",
  "type": "story",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "character": "character.spec-author",
  "story_type": "core-journey",
  "scenes": [
    "scene.spec-validated-in-obsidian"
  ],
  "entry_conditions": [
    "node-authored: at least one node file exists in the universe directory (scene.node-authored outcome)"
  ],
  "world_effects": [
    "the spec-author has corrected a validation issue without leaving the Obsidian editor",
    "the authoring-validation feedback loop is demonstrated as a single-surface workflow — no terminal context switch required for iterative schema conformance"
  ],
  "emotional_arc": [
    {
      "scene": "scene.spec-validated-in-obsidian",
      "beat": "compression — the feedback loop collapses from a context switch to a keystroke; what used to be a task boundary (stop authoring, open terminal, run validator, read output, return to editor) is now a save event"
    }
  ],
  "tags": ["story-complete", "product-governance", "phase-5"],
  "connections": {
    "leads_to": ["story.validation-driven-iteration"],
    "contrasts_with": ["story.spec-authoring"]
  }
}
```

# Story: Plugin-Assisted Authoring

## The Journey

{{character.name}} has been authoring universe nodes in the Obsidian markdown editor. Authoring and validation have been two separate surfaces: write in Obsidian, open a terminal, run `python nsm/validate.py`, read the output, return to Obsidian, correct, repeat.

Phase 5 collapses this loop. The Obsidian plugin surfaces validation results inline — inline Pass 1 annotations appear on file save, broken reference highlights appear on the broken ID in the connections block, INVEST and SPIDR signals appear in the sidebar panel.

{{character.name}} authors a node. They save. The plugin runs validation. A Pass 1 failure appears inline: a missing `owned_by` field is highlighted in the JSON header. {{character.name}} adds the field without leaving the editor. They save again. The highlight clears. The panel shows `Pass 1 PASS`.

The feedback loop that used to span two surfaces and require a context switch now happens within a single editor session. The spec-author's attention never leaves the authoring surface.

## How We Know It Worked

- The spec-author corrected at least one validation issue (Pass 1, 2, or 3) without opening a terminal
- Inline annotations appeared within 2 seconds of file save — the feedback latency does not force a context switch
- Re-saving after a correction cleared the resolved annotation — stale results are not persisted
- The spec-author can complete a full authoring session (node authored, validated, connections verified) without leaving the Obsidian editor

## Where It Can Go Wrong

The most significant failure mode is slow inline validation. If the plugin takes 15 seconds to re-run the validator after each save, the spec-author will open a terminal rather than wait. The Phase 5 target: Pass 1 within 500ms (single-file re-parse), Pass 2 within 2s (universe reference scan), Pass 3 deferred or shown with a loading indicator.

The second failure mode is false positives. A broken reference annotation that does not correspond to a real failure — because the node index is stale — erodes trust. The spec-author begins to ignore inline feedback. The plugin must surface a "last indexed at" timestamp and a manual re-index command to restore confidence when the spec-author suspects stale results.

## Connections

This story leads to `story.validation-driven-iteration` — the plugin's inline Pass 3 output supplements but does not replace the full pipeline validation. It contrasts with `story.spec-authoring` — both involve authoring nodes and running validation; this story adds the closed feedback loop that Phase 5 introduces.
