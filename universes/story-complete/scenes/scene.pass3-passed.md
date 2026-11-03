```json
{
  "id": "scene.pass3-passed",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.spec-author",
  "location": "location.validation-pipeline",
  "object": "object.nsm-validator",
  "scene_type": "standard",
  "pass_threshold": 0.85,
  "prominence": "major",
  "preconditions": [
    { "source": "scene.pass2-passed", "outcome": "references-resolved" }
  ],
  "character_state": {
    "emotional": "hopeful",
    "expectation": "The semantic checks will surface a few INVEST or coverage warnings but no blocking failures",
    "fear": "An orphaned precondition or a circular follows_from loop that requires significant graph restructuring to fix"
  },
  "character_state_after": {
    "emotional": "satisfied",
    "shift": "The graph is semantically valid — preconditions are satisfiable, coverage is sufficient, the INVEST criteria are met; the spec is coherent as a system"
  },
  "world_change": [
    {
      "id": "semantic-graph-valid",
      "description": "Pass 3 has confirmed: preconditions are satisfiable, no circular follows_from loops exist, coverage checks pass, INVEST and SPIDR gates produce no hard blocks, genre-specific narrative integrity checks produce no blocking failures, and arc health checks have run against all active arc nodes",
      "outcome_type": "verification"
    },
    {
      "id": "semantic-validity-explained",
      "description": "The validator's Pass 3 output explains exactly which checks ran, which passed, and which produced warnings — the spec-author can read the output and understand what semantic-graph-valid means for this universe",
      "outcome_type": "explanation"
    }
  ],
  "tags": ["story-complete", "product-governance", "happy-path"],
  "expected_outcomes": [
    {
      "id": "scene.pass3-passed/o1",
      "outcome": "**No blocking failures in Pass 3** — no circular loops, no unsatisfiable preconditions, no INVEST E or SPIDR hard blocks, no blocking genre-profile checks."
    },
    {
      "id": "scene.pass3-passed/o2",
      "outcome": "**The validator identifies and reports all warnings with specific node IDs and field paths** — each warning is actionable: it names the node, the field, and the failure reason."
    },
    {
      "id": "scene.pass3-passed/o3",
      "outcome": "**The INVEST and SPIDR warnings reflect genuine design choices, not errors** — a story with a `follows_from` connection that is genuinely sequential earns the INVEST I warning and no correction is needed."
    },
    {
      "id": "scene.pass3-passed/o4",
      "outcome": "**Coverage checks confirm every declared object, character, and rule is exercised** — no orphaned nodes."
    }
  ],
  "connections": {
    "follows_from": ["scene.pass2-passed"],
    "leads_to": ["scene.universe-fixture-passes"],
    "contrasts_with": ["scene.contradiction-flagged"],
    "rules_in_effect": ["rule.determinism-boundary", "rule.graph-flatness", "rule.precondition-satisfiability", "rule.spidr-gate"]
  }
}
```

# Scene: Pass 3 Passed

## Setup

Pass 2 has confirmed that all references resolve (`scene.pass2-passed` outcome `references-resolved`). Pass 3 now runs the semantic graph checks — the substantive evaluation of whether the universe makes narrative and product-spec sense.

{{character.name}} knows Pass 3 is where the interesting failures happen. Pass 1 and Pass 2 catch structural errors. Pass 3 catches design errors: a scene whose preconditions no prior scene in its story chain can satisfy; an object with no scenes; a story with no adversarial coverage; a rule that is declared but referenced by no scene. These failures are harder to fix than structural ones — they require design decisions, not just field corrections.

For a product-spec genre universe, Pass 3 also runs the Narrative Integrity Framework checks: Greimas actant role validation, Propp sequence checks (product stories only), Dramatica signal-reaction symmetry, and Genette focalization validation.

## The Interaction

Pass 3 constructs the full follows_from graph and checks for cycles. It resolves every typed precondition's satisfiability: for each `{ source, outcome }` precondition on a scene, is there a follows_from path from a scene in the same story that produces the named outcome? If not, the scene is unreachable — an orphaned precondition is a blocking failure.

Coverage checks run: every object has at least one scene; every character appears in at least one story; every rule is referenced by at least one scene. Absences are warnings, not blocks (except object coverage, which is a warn).

INVEST compliance is evaluated per story: independent (no `follows_from`), valuable (at least one happy-path scene), estimable (non-empty `scenes[]`), small (≤7 scenes), testable (adversarial scene or `contrasts_with`). Failures are warnings except INVEST E (estimable) which blocks.

SPIDR sizing signals are computed. One dimension is an inform. Two dimensions is a soft block (warn). Three or more is a hard block (fail).

Narrative integrity checks run for the product-spec genre.

Arc health checks run for every active arc node: `deep.d-stub-at-top` warns if the arc's first two stories are stubs; `deep.e-unestimateable-arc` warns if every story in the arc lacks `world_effects`; `deep.p-no-ordering` warns if no `follows_from` ordering exists between constituent stories. These checks are warnings, not blocks — an arc in early authoring is expected to trigger them.

Pass 3 completes:

```
--- Pass 3: Semantic Graph ---
Pass 3: WARN
```

One INVEST I warning fires: `story.validation-driven-iteration` has a `follows_from` connection to `story.spec-authoring`. The spec-author reads this as expected — the stories are genuinely sequential. They acknowledge the warning and continue.

## Expected Outcomes

- **No blocking failures in Pass 3** — no circular loops, no unsatisfiable preconditions, no INVEST E or SPIDR hard blocks, no blocking genre-profile checks.
- **The validator identifies and reports all warnings with specific node IDs and field paths** — each warning is actionable: it names the node, the field, and the failure reason.
- **The INVEST and SPIDR warnings reflect genuine design choices, not errors** — a story with a `follows_from` connection that is genuinely sequential earns the INVEST I warning and no correction is needed.
- **Coverage checks confirm every declared object, character, and rule is exercised** — no orphaned nodes.

## When It Goes Wrong

**An orphaned precondition is found.** A scene requires `{ source: "scene.X", outcome: "Y" }` but no scene in any story that contains the target scene has a `follows_from` path to `scene.X`. The precondition is unsatisfiable. Pass 3 blocks. {{character.name}} either authors the missing scene or restructures the precondition chain.

**A circular `follows_from` loop is detected.** Scene A follows from scene B which follows from scene A — or story A follows from story B which follows from story A; the check runs over scenes and stories alike (BR-I2). Pass 3 blocks with a cycle detection report. {{character.name}} breaks the cycle — one of the connections is wrong.

**An object has no scenes.** `object.execution-connectors` is declared in the universe but no scene exercises it. Pass 3 warns. Because the object is a stub, the warn is expected and documented. {{character.name}} acknowledges it and continues.

**A SPIDR hard block fires.** A story triggers three SPIDR dimensions: I (object has `depends_on`), D (a scene has 4+ preconditions), and R (a scene has 3+ rules_in_effect). The story is too large. {{character.name}} splits it along the SPIDR dimension boundary.

## World Change

After this scene, the universe has been confirmed semantically valid. `semantic-graph-valid` is produced. The spec is not just structurally correct — it is a coherent graph where preconditions are satisfiable, coverage is adequate, and the narrative integrity checks have passed.

## Connections

This scene follows from `scene.pass2-passed` and leads to `scene.universe-fixture-passes`. It contrasts with `scene.contradiction-flagged`.
