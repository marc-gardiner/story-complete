# Narrative Framework Integration Plan

## What This Is

A phased implementation plan for introducing four narrative framework extracts
(Greimas, Propp, Dramatica, Genette) as integrity rules and schema extensions.
This plan is self-contained: a new session can execute it without access to the
conversation that produced it.

**Source analysis:** `docs/NARRATIVE-FRAMEWORK-PLAN.md` (this file)
**Affected meta files:** `meta.schema.yaml`, `meta.story-taxonomy.yaml`,
`meta.domain-vocabulary.yaml`, `meta.scalability-constraints.yaml`
**Affected app nodes:** `constellations/{name}/rules/*.md`, `constellations/career-compass/objects/object.onboarding.md`,
`constellations/{name}/stories/*.md`
**New test fixtures:** 7 (extends corpus from 25 to 32)

---

## What Was Declined and Why

Before the plan: items that were explicitly not adopted.

| Item | Decision | Reason |
|---|---|---|
| Taxonomy renaming (`prd.`, `nfr.`, `persona.`, `eval.`) | Declined | Erases the `location.`/`object.` distinction, which the graph depends on; `eval.` collides with `eval_result.` |
| `focalization_level` field on every node | Declined | Conceptual label, not machine-enforceable; the `exposes` field does the enforcement work |
| `meta.solid-rubric.yaml` references | Declined | File does not exist; referencing a phantom schema creates dangling references |
| n8n verification loop | Deferred to Phase 3 | Requires Phase 2 validator CLI and a deployment pipeline; logged in `meta.scalability-constraints.yaml` |

---

## Framework Responsibility Assignment

Each framework governs one specific relationship in the spec graph.
This partitioning is the organizing principle of the plan — every rule
in Phases A and B maps to exactly one cell in this table.

| Framework | Governs | Mechanism | Phase B rule(s) |
|---|---|---|---|
| **Propp** | Rule × Location — moving to a new location triggers the correct spine function or interdiction | `spine_function` on location nodes; scene-level transition check | B3, B3b (narrative), B3c (product) |
| **Greimas** | Integrity between Stories — a rule must not switch from Constraint to Feature across story boundaries without a recorded narrative reason | `actant_roles` on rule nodes; cross-reference with `contradicts` | B1, B2 |
| **Dramatica** | Character × Object eligibility (deferred) + Signal × Reaction symmetry (active) | `outcome_type` on `world_change` entries; character attribute typing in Phase 2 | B4 |
| **Genette** | Scene × Object knowledge boundary — a scene knows only what its object exposes | `exposes` on object nodes | B5 |

### Genre Scoping

Not all rules apply to all constellation genres. Propp's narrative spine is
most natural for linear folk narratives; product navigation is non-linear by
design. The plan applies rules as follows:

| Rule | Applies to | Exempt |
|---|---|---|
| B1, B2 — Greimas actant roles | All genres | — |
| B3 — Propp story sequence | All genres | — |
| B3b — Propp location transition | `narrative` genre only | `product-story` constellations |
| B3c — Acquisition outcome required | `product-story` genre only | `narrative` constellations |
| B4 — Dramatica signal-reaction | `product-story` genre only | `narrative` constellations |
| B5 — Genette exposes | All genres (opt-in) | — |

**Genre tagging prerequisite:** B3b and B3c require a constellation-level
genre declaration before they can be scoped correctly. This does not yet
exist in the schema. Before B3b and B3c are merged, add a `constellation_genre`
field to a new top-level constellation manifest file (or derive genre from
the constellation's shared node tag set). Career Compass and Plausible
Analytics are `product-story`; Three Pigs is `narrative`. This field is
also the prerequisite for the full genre profile system described in the
roadmap (Near-Term Goal 3).

---

## Phases

- **Phase A** — Schema field additions (additive, non-breaking; no new rules fire)
- **Phase B** — Integrity rules (depend on Phase A; rules begin firing)
- **Phase C** — Backfill existing constellation nodes (bring live nodes into compliance)
- **Phase D** — Test fixtures (one per new rule; corpus grows from 25 to 30)

**Execution constraint:** Phase B steps must not be merged until their Phase A
dependency is complete. Phase C must not begin until Phase B rules are active,
so backfill can be verified against the live checker. Phase D fixtures may be
authored in parallel with Phase A and B; they are validated after B rules are active.

---

## Phase A — Schema Field Additions

### A1 — `actant_roles` field on rule nodes

**File:** `nsm/meta.schema.yaml`
**Section:** `node_types.rule.optional_header_fields`
**Type:** Additive — optional field; no existing node is broken by absence

Add the following entry to the rule node's `optional_header_fields` block:

```yaml
actant_roles:
  type: list of objects
  description: >
    Declares the Greimas actant role this rule plays in each object context
    it governs. A rule may function as a Helper (enables the character's goal),
    an Opponent (constrains or blocks it), or a Sender (initiates the integrity
    obligation — the rule sends the object on its quest to be valid). Roles
    are context-dependent: the same rule may be Helper in one story and
    Opponent in another. Undeclared roles are the primary source of NFR drift.
  item_shape:
    object_ref:
      type: string
      description: >
        Object node ID this role declaration covers. Must appear in this
        rule's applies_to array. The integrity checker blocks an actant_roles
        entry whose object_ref is not in applies_to.
    role:
      values: [helper, opponent, sender]
      description: >
        helper — the rule guides the character toward the story goal.
        opponent — the rule constrains or limits what the character can do.
        sender — the rule initiates the integrity obligation; it is the
          authority that defines what the object must do to be valid.
        Note: receiver and subject are character roles, not rule roles.
        A rule is never the entity pursuing or receiving value.
    condition:
      type: string
      description: >
        Natural-language description of when this role applies. Specific
        enough that a reviewer can determine whether a new story activates
        this role or a different one.
        Example: "when profile data volume exceeds consent scope"
  integrity_note: >
    actant_roles entries are validated by greimas.undeclared-actant-role
    (Pass 3 warn, Phase B1) and greimas.opponent-without-mitigation
    (Pass 3 warn, Phase B2). Until Phase B is merged, this field is
    schema-documented but not actively checked.
```

**Impact on existing nodes:**
All four existing rule nodes require backfill in Phase C1:
`rule.response-latency`, `rule.data-privacy`, `rule.no-personal-data`,
`rule.structural-integrity`. No node is blocked by absence at Phase A.

---

### A2 — `spine_function` annotation on story_type entries

**File:** `nsm/meta.story-taxonomy.yaml`
**Section:** `story_types` entries; new top-level `proppian_spine` block
**Type:** Additive annotation — no change to required fields on story nodes

**Step 1:** Add a `proppian_spine` block at the top of the taxonomy file,
after the header and before `story_types`:

```yaml
proppian_spine:
  description: >
    The Proppian narrative spine defines the canonical sequence of story
    functions. In SDD, each story_type is anchored to one spine position.
    The propp.sequence-violation integrity check uses these positions to
    verify that follows_from chains respect narrative order: a story
    declared to come first cannot sit at a later spine position than
    the story that follows from it.
  ordered_functions:
    1: mediation      # character becomes aware of the lack; need is established
    2: departure      # character engages the system to address the lack
    3: acquisition    # character receives what was sought; value is delivered
    4: return         # character integrates the outcome; recovery or consolidation
  sequence_enforcement: >
    If story A follows_from story B, then B precedes A in the journey.
    B's spine_position must be <= A's spine_position.
    Violation: B's spine_position > A's spine_position.
    Adversarial stories (spine_function: exempt) are never checked.
    Stories without story_type are not checked (cov.unclassified-story
    fires first; sequence cannot be validated without a declared type).
```

**Step 2:** Add `spine_function` and `spine_position` to each `story_types` entry:

```yaml
# onboarding
spine_function: mediation
spine_position: 1

# core-journey
spine_function: [departure, acquisition]
spine_position: [2, 3]
spine_note: >
  Stories that span departure and acquisition are positioned at their
  earliest function (2) for sequence comparison purposes.

# recovery
spine_function: return
spine_position: 4

# adversarial
spine_function: exempt
spine_position: null
spine_note: >
  Adversarial events may occur at any spine position. Adversarial
  stories are exempt from propp.sequence-violation checks.

# migration
spine_function: mediation
spine_position: 1
spine_note: >
  Migration stories occur at the onboarding position — the character
  is arriving, not yet engaged with the system's core value.

# accessibility
spine_function: mediation
spine_position: 1
spine_note: >
  Accessibility stories re-tell the core journey from a different
  access modality. They are positioned at mediation because they
  establish the access contract before core value delivery begins.
```

**Impact on existing story nodes:** None. Story nodes declare `story_type`,
not `spine_function` directly. The sequence check reads `story_type` from
the node header and looks up `spine_position` in the taxonomy. No node file
needs to change as a result of A2.

---

### A2b — `spine_function` as optional field on location nodes

**File:** `nsm/meta.schema.yaml`
**Section:** `node_types.location.optional_header_fields`
**Depends on:** A2 (spine vocabulary must be defined in taxonomy before referencing it)
**Type:** Additive — optional field on location nodes; no existing location is broken by absence

Propp's insight is not only about story-to-story sequencing — it is about
**location transitions triggering narrative functions**. Moving from
`location.job-results-page` to `location.match-explanation-panel` is a
departure→acquisition transition. That transition should be governed by the
same spine rules as story sequencing, but at the scene level. This field
enables scene-level Proppian enforcement via B3b.

Add to location node `optional_header_fields`:

```yaml
spine_function:
  type: string
  values: [mediation, departure, acquisition, return, exempt]
  description: >
    The Proppian spine position this location represents. Declares at which
    narrative stage characters inhabit this location. Used by
    propp.location-transition-violation (Pass 3 warn, Phase B3b) to verify
    that scene-level location transitions respect spine order: a character
    cannot move from an acquisition location to a departure location without
    the scene being typed as adversarial or recovery.
    When absent, this location is not subject to spine transition checks.
    spine_function is opt-in on locations — declare it on locations that
    are canonical to a specific narrative stage. Transitional or
    genre-neutral locations (error pages, loading states) should use exempt.
  spine_position_ref: >
    Position values are inherited from the proppian_spine block in
    meta.story-taxonomy.yaml: mediation=1, departure=2, acquisition=3,
    return=4, exempt=null.
```

**Career Compass location mapping (for Phase C backfill guidance):**

| Location | Spine Function | Rationale |
|---|---|---|
| location.profile-setup | mediation | character becomes aware of what the system needs from them |
| location.job-results-page | departure | character engages the matching capability |
| location.match-explanation-panel | acquisition | character receives the signal and its explanation |
| location.saved-jobs | return | character integrates outcomes into an action plan |
| location.no-results | return | character encounters a failure return — no acquisition occurred |
| location.search-refinement | departure | character re-engages matching with adjusted parameters |

**Impact on existing location nodes:** All existing location nodes lack
`spine_function`. None are blocked by absence. Backfill in Phase C5
(added below).

---

### A3a — Signal outcome vocabulary

**File:** `nsm/meta.domain-vocabulary.yaml`
**Section:** New section after existing terms; add a `# Signal and outcome type terms` header
**Type:** Additive — new vocabulary entries

```yaml
# Signal and outcome type terms

outcome_type:
  definition: >
    An optional classification tag on a world_change entry, declaring the
    semantic category of what that outcome produces. Used by
    cov.signal-reaction-symmetry (Pass 3 warn, Phase B4) to identify
    scenes that deliver a signal to the character and verify that a
    corresponding explanation exists in the same story.
  values:
    signal: >
      A scored, ranked, or assessed output delivered directly to the character —
      a relevance number, a ranked list, a recommendation, or a confidence
      indicator. Signal outcomes require a paired reaction in the same story.
      A signal without a reaction is a Dramatica symmetry violation.
      Examples: match-returned, relevance-score-shown, recommendation-presented.
    explanation: >
      A scene or outcome that contextualizes a prior signal for the character.
      An explanation is the systemic reaction required by a signal — it tells
      the character not just WHAT the signal is but WHY it has the value it
      does. An explanation without a prior signal in the same story is an
      orphaned reaction.
    state-change: >
      A durable modification to world state — a record written, a profile saved,
      a decision logged. State-change outcomes do not require a paired reaction;
      they are preconditions for future scenes, not deliverables to the character.
      Examples: profile-saved, account-created, result-saved.
    verification: >
      Confirmation that a prior state-change is correct and operative. Distinct
      from explanation: verification confirms a system state; explanation
      contextualizes a character-facing signal.
      Examples: tracker-confirmed, email-verified.
  do_not_confuse_with: >
    world_change (the parent structure containing outcome entries).
    outcome_type is an annotation on individual entries within world_change.

signal:
  definition: >
    A scored, ranked, or assessed output the system delivers to a character.
    Signals are the primary value output of matching and explanation objects.
    A signal is always character-facing — something the character sees, reads,
    or acts on. A signal is not an internal system state.
  usage: >
    "the match signal", "the relevance signal", "the career clarity signal"
    Do not use "score" as a synonym in spec prose — score implies a raw number;
    signal implies a normalised, meaningful output calibrated to the character's
    context.
  do_not_confuse_with: score (a raw number); result (the list, not the ranking)

reaction:
  definition: >
    A scene or scene outcome that contextualizes, acknowledges, or explains a
    prior signal in the same story. Reactions are required by the Dramatica
    symmetry principle: every signal action must be balanced by a systemic
    reaction. The reaction is what transforms the signal from data into meaning.
  usage: >
    "the explanation scene is the reaction to the match signal",
    "the reaction completes the action-reaction pair"
  do_not_confuse_with: >
    response (a system response to user input — a UI or API concept, not
    a narrative reaction)
```

---

### A3b — `outcome_type` field on `world_change` item_shape

**File:** `nsm/meta.schema.yaml`
**Section:** `node_types.scene.optional_header_fields.world_change.item_shape`
**Depends on:** A3a (vocabulary must be defined before referencing it)
**Type:** Additive — extends the item_shape with an optional field

In the `world_change` field definition, extend `item_shape` with:

```yaml
outcome_type:
  type: string
  values: [signal, explanation, state-change, verification]
  description: >
    Optional semantic classification of this outcome. Required for
    cov.signal-reaction-symmetry to operate deterministically. When absent,
    the symmetry check cannot run for this entry and a Pass 4 note is added
    recommending manual review. See meta.domain-vocabulary.yaml for
    outcome_type definitions.
  required: false
```

**Impact on existing nodes:** All existing `world_change` entries lack
`outcome_type`. The Phase B4 check skips entries without it (degrades to
Pass 4 advisory). Backfill in Phase C4 enables deterministic enforcement.

---

### A4 — `exposes` field on object nodes

**File:** `nsm/meta.schema.yaml`
**Section:** `node_types.object.optional_header_fields`
**Type:** Additive — optional, opt-in focalization enforcement

Add to object node `optional_header_fields`:

```yaml
exposes:
  type: list of outcome IDs
  description: >
    Declares which entries from this object's outcomes map are accessible
    to downstream nodes — scenes that declare this object as their primary
    object. This is the Genette internal focalization contract: a scene
    knows only what its object exposes. Outcomes present in the outcomes
    map but absent from exposes are implementation internals — valid to
    produce but not valid to reference in scene preconditions,
    expected_outcomes, or world_change entries.
    When exposes is absent, the check is skipped: all outcomes are
    assumed accessible. Exposes is opt-in; absence is not a violation.
    Checked by genette.focalization-violation (Pass 3 warn, Phase B5).
  example:
    - profile-saved
    - profile-incomplete
```

**Impact on existing nodes:** Only `object.onboarding` has an `outcomes` map
and is the only immediate candidate for `exposes` backfill (Phase C3).
`object.job-matching` and `object.match-explanation` do not yet have `outcomes`
maps and cannot declare `exposes` until those maps are authored — a separate
backlog item outside this plan's scope.

---

## Phase B — Integrity Rules

All Phase B entries are added to the `integrity_rules` block in
`nsm/meta.schema.yaml` (B1, B2, B5) or the `coverage_rules` block
in `nsm/meta.story-taxonomy.yaml` (B3, B4).

**Merge order within Phase B:** B1, B2, B4, B5 are warns — merge freely.
B3 is the only block-severity rule; merge it last within Phase B to avoid
blocking the constellation before Phase C2 (story_type audit) is complete.

---

### B1 — `greimas.undeclared-actant-role` (Pass 3, warn)

**Depends on:** A1

```yaml
- rule: greimas.undeclared-actant-role
  description: >
    A scene's rules_in_effect references a rule that has actant_roles
    declared, but no actant_roles entry covers the scene's primary object.
    The rule's behavior in this context is undeclared — its role as Helper
    or Opponent for this object is unknown. Undeclared roles are the primary
    source of NFR drift: a rule silently changes function when applied to a
    new object without a role declaration being made.
  condition: >
    scene.connections.rules_in_effect contains rule.X,
    AND rule.X.actant_roles is non-empty,
    AND no entry in rule.X.actant_roles has object_ref == scene.object
  severity: warn
  pass: 3
  message: >
    rule {rule_id} has actant_roles declared but no entry covers object
    {object_id}; declare the role (helper, opponent, or sender) this rule
    plays when governing this object in this scene's context
  exemption: >
    Rules with no actant_roles declared are not checked. The rule is opt-in:
    once any actant_roles entry exists, all objects in the rule's applies_to
    are subject to role declaration.
  contradicts_note: >
    When an actant role reversal is detected across two stories — a rule that
    is Helper in story A and Opponent in story B for the same object, or vice
    versa — this is a candidate for a contradicts connection between the scenes
    where the conflict is most acute. A role reversal that cannot be explained
    by the rule's declared conditions represents an unrecorded design decision:
    the constraint became a feature (or vice versa) somewhere in the story
    graph without a documented reason. This is the structural issue that
    contradicts connections exist to surface and require resolution before merge.
    Reviewers should assess whether the role change warrants a contradicts edge.
```

---

### B2 — `greimas.opponent-without-mitigation` (Pass 3, warn)

**Depends on:** A1

```yaml
- rule: greimas.opponent-without-mitigation
  description: >
    A rule node declares an Opponent actant role in at least one actant_roles
    entry but has no mitigation field, or its mitigation is empty. An Opponent
    rule with no mitigation is a Dramatica imbalance: the system has a
    constraint with no relief valve. Every constraint that can block the
    character's goal must declare how the system routes around it.
  condition: >
    rule.actant_roles contains any entry with role: opponent,
    AND (rule.mitigation is absent OR rule.mitigation is empty string)
  severity: warn
  pass: 3
  message: >
    rule {rule_id} has role: opponent in actant_roles but no mitigation
    declared; add a mitigation stating how the system handles constraint
    activation (Dramatica: every Opponent requires a balancing relief valve)
  note: >
    The mitigation field already exists as an optional field on rule nodes
    (schema v1.0). This check enforces it contextually — only when the rule
    declares an Opponent role. Rules with only helper or sender roles are
    not subject to this check.
```

---

### B3 — `propp.sequence-violation` (Pass 3, block)

**Depends on:** A2
**File:** `nsm/meta.story-taxonomy.yaml` `coverage_rules`
**Merge last within Phase B** — it is the only block-severity addition

```yaml
- id: propp.sequence-violation
  rule: >
    A story's follows_from chain must respect Proppian spine order.
    If story A follows_from story B, then B precedes A in the journey.
    B's spine_position must be less than or equal to A's spine_position.
    A story declared to come first cannot sit at a later spine position
    than the story that follows from it.
  condition: >
    story A has follows_from containing story B,
    AND story_type(A) resolves to spine_position PA (using lowest position
      when story_type is a list),
    AND story_type(B) resolves to spine_position PB (using lowest position
      when story_type is a list),
    AND PB > PA
  severity: block
  pass: 3
  message: >
    story {A.id} (spine_position: {PA}, type: {A.story_type}) follows_from
    story {B.id} (spine_position: {PB}, type: {B.story_type}); {B.id} is at
    a later spine position than {A.id} but is declared to precede it —
    Proppian sequence violation; review the follows_from declaration or
    correct the story_type on one of the two stories
  exemptions:
    - Stories with story_type containing adversarial: exempt (spine_function: exempt)
    - Stories without story_type: not checked; cov.unclassified-story fires first
    - Stories with no follows_from: not checked; no sequence to validate
  multi_type_note: >
    When a story declares multiple story_types with different spine_positions
    (e.g., [onboarding, core-journey] spanning positions 1 and 2), use the
    lowest (earliest) spine_position for the comparison. A story spanning
    two spine functions is positioned at the first of them.
```

---

### B3b — `propp.location-transition-violation` (Pass 3, warn)

**Depends on:** A2, A2b
**File:** `nsm/meta.schema.yaml` `integrity_rules`

This is the scene-level complement to B3. Where B3 checks story-to-story
sequence via `follows_from`, B3b checks that individual scene transitions
between locations respect the same spine order. A character at an acquisition
location should not move backward to a departure location unless the scene
is explicitly typed as adversarial or recovery — otherwise the narrative
logic has regressed without explanation.

```yaml
- rule: propp.location-transition-violation
  description: >
    A scene whose location has spine_function declared transitions the
    character to a new location (via the location's leads_to connections)
    whose spine_function is earlier in the Proppian spine. Moving backward
    through spine positions at the scene level is a narrative regression:
    the character moves from acquisition back toward departure, or from
    departure back to mediation, without an adversarial or recovery framing
    to justify it. When intentional (an adversarial path, a failure return),
    the scene must declare its scene_type accordingly.
  condition: >
    scene.location == location.X,
    AND location.X.spine_function is declared and not exempt,
    AND location.X.connections.leads_to contains location.Y,
    AND location.Y.spine_function is declared and not exempt,
    AND spine_position(location.Y) < spine_position(location.X),
    AND scene.scene_type does not contain adversarial AND does not contain recovery
  severity: warn
  pass: 3
  message: >
    scene {scene_id} at location {X.id} (spine: {X.spine_position}) transitions
    to location {Y.id} (spine: {Y.spine_position}), which is an earlier spine
    position — Proppian location regression; if this is an adversarial or
    recovery scenario, declare scene_type: adversarial or scene_type: recovery
  exemptions:
    - Locations with spine_function: exempt are not checked on either side
    - Locations without spine_function declared are not checked
    - Scenes with scene_type containing adversarial or recovery are exempt —
      backward spine movement is expected and valid in failure and recovery scenarios
  applies_to_genres: [narrative]
  genre_note: >
    Product constellations are exempt from this check. Product UX navigation
    is inherently non-linear — a user moving from a match explanation panel
    back to search results is using a back button, not regressing narratively.
    Applying Proppian spine constraints to product navigation would generate
    constant false positives. The product-appropriate equivalent is B3c.
  genre_prerequisite: >
    This rule requires a constellation_genre field or tag-derived genre
    classification before it can be scoped correctly. Do not merge B3b
    until genre tagging is in place. See Genre Scoping section above.
```

---

### B3c — `propp.acquisition-outcome-required` (Pass 3, warn)

**Depends on:** A2, A2b
**File:** `nsm/meta.schema.yaml` `integrity_rules`
**Applies to:** `product-story` constellations only

This is the product-appropriate replacement for B3b's intent. Rather than
constraining navigation direction (which is non-linear in products), it
enforces that any scene at an acquisition-typed location — a location where
the product is supposed to deliver value — must have at least one blocking
expected outcome before the character moves on. This captures the Proppian
principle (acquisition must actually deliver something) without modeling
product navigation as a linear folk narrative.

```yaml
- rule: propp.acquisition-outcome-required
  description: >
    A scene at an acquisition-typed location that transitions the character
    to another location must have at least one expected outcome with
    severity: blocking. An acquisition scene with no blocking outcome is
    specifying a location where value should be delivered but not asserting
    that the value actually was delivered. The character moves on without the
    spec confirming they received what the acquisition stage promises.
  condition: >
    scene.location == location.X,
    AND location.X.spine_function == acquisition,
    AND scene.connections.leads_to is non-empty (character transitions out),
    AND scene has no expected_outcome entry with severity: blocking
  severity: warn
  pass: 3
  message: >
    scene {scene_id} is at an acquisition location ({location_id}) and
    transitions the character out, but has no blocking expected outcome;
    the spec does not assert that value was delivered at this acquisition
    point — add at least one blocking expected outcome before the transition
  applies_to_genres: [product-story]
  genre_note: >
    Narrative constellations are exempt. In folk narratives the acquisition
    is structurally guaranteed by the Proppian function — the hero receives
    the magical object. In product constellations, acquisition must be
    explicitly asserted via blocking outcomes because delivery can fail.
  genre_prerequisite: >
    Requires constellation_genre field or tag-derived genre classification.
    Do not merge B3c until genre tagging is in place.
```

---

### B4 — `cov.signal-reaction-symmetry` (Pass 3, warn)

**Depends on:** A3a, A3b
**File:** `nsm/meta.story-taxonomy.yaml` `coverage_rules`

```yaml
- id: cov.signal-reaction-symmetry
  rule: >
    Any scene in a story whose world_change contains an entry with
    outcome_type: signal must be accompanied in the same story by at least
    one scene whose world_change contains an entry with outcome_type:
    explanation, OR a scene with scene_type containing 'explanation'.
    A signal without a reaction is a Dramatica symmetry violation: the system
    has delivered an output to the character without providing the context
    that makes it meaningful.
  condition: >
    story S contains scene A where A.world_change has any entry with
    outcome_type: signal,
    AND story S contains no scene B (B != A) where either:
      B.world_change has any entry with outcome_type: explanation,
      OR B.scene_type contains 'explanation'
  severity: warn
  pass: 3
  message: >
    story {story_id} contains scene {scene_id} producing signal outcome
    {outcome_id} but has no explanation scene or explanation world_change
    entry in the same story; add a scene that contextualizes this signal
    for the character (Dramatica symmetry: every signal requires a reaction)
  degradation_note: >
    When world_change entries lack outcome_type, this check cannot run
    deterministically for those entries. Affected entries are skipped;
    a Pass 4 advisory is added recommending manual review. Add outcome_type
    to world_change entries to enable deterministic enforcement.
  canonical_example: >
    In story.job-search-journey: scene.first-match-encounter produces a
    world_change outcome of outcome_type: signal (match-returned).
    scene.match-explanation-review is the required reaction — it produces
    outcome_type: explanation (why-this-match). This pair is the canonical
    Career Compass action-reaction pair and demonstrates the check passing.
  dramatica_scope_note: >
    B4 covers the action-reaction (signal-symmetry) half of Dramatica.
    The second Dramatica half — Character/Object eligibility, ensuring a
    character has the Ability and Motivation to exercise an object —
    is deferred to Phase 2. See the deferred item
    risk.dramatica-character-object-eligibility in the Deferred section.
```

---

### B5 — `genette.focalization-violation` (Pass 3, warn)

**Depends on:** A4

```yaml
- rule: genette.focalization-violation
  description: >
    A scene whose primary object has exposes declared references an outcome
    from that object that is not in the exposes list. The scene is claiming
    knowledge of an object-internal outcome — one the object produces but
    does not declare visible to downstream nodes. This is a Genette internal
    focalization violation: the scene knows more than its declared object
    exposes to it.
  condition: >
    scene.object == object.X,
    AND object.X.exposes is declared and non-empty,
    AND scene references outcome Y from object.X in any of:
      preconditions entry { source: "object.X", outcome: "Y" },
      expected_outcomes referencing Y,
      world_change entry referencing Y as a typed outcome
    AND Y is not in object.X.exposes
  severity: warn
  pass: 3
  message: >
    scene {scene_id} references outcome {outcome_id} from object {object_id},
    but {outcome_id} is not in {object_id}.exposes; either add {outcome_id}
    to exposes (making it part of the object's public contract) or remove
    the reference from this scene (it is an implementation internal the
    scene should not know about)
  exemption: >
    Objects without exposes declared are not subject to this check.
    The focalization contract is opt-in: once exposes is declared on an
    object, all scenes using that object are subject to it.
```

---

## Phase C — Backfill Existing Constellation Nodes

Brings live career-compass nodes into compliance with Phase B rules.
Three Pigs and Plausible Analytics nodes have no rule nodes requiring
actant_roles and no story type audit issues expected; verify but do not
prioritise over career-compass backfill.

---

### C1 — Add `actant_roles` to existing rule nodes

**Read each rule file before editing.** The actant_roles below are derived
from analysis of the current constellation; verify against the file state
at time of execution.

**`rule.response-latency`** (`applies_to: [object.job-matching]`):
```yaml
actant_roles:
  - object_ref: object.job-matching
    role: opponent
    condition: when matching complexity or concurrent load exceeds the latency budget
```
`mitigation` already declared on this node — B2 will pass immediately.

**`rule.data-privacy`** (`applies_to: [object.job-matching, object.match-explanation, object.onboarding]`):
```yaml
actant_roles:
  - object_ref: object.job-matching
    role: opponent
    condition: when a feature attempts to use profile data beyond the character's consent scope
  - object_ref: object.job-matching
    role: helper
    condition: when privacy constraints guide the character toward trusting the system's data boundary
  - object_ref: object.match-explanation
    role: opponent
    condition: when explanation content risks exposing PII to external parties
  - object_ref: object.onboarding
    role: sender
    condition: always — onboarding establishes the consent contract that all downstream objects must respect
```
`mitigation` already declared — B2 will pass immediately.

**`rule.no-personal-data` and `rule.structural-integrity`:** Read these files
at execution time to determine `applies_to` scope and appropriate roles before
authoring actant_roles entries. Do not assume roles without reading the files.

---

### C2 — Story type audit (Proppian pre-check)

Before B3 fires automatically, manually verify that all active and draft
story nodes in `constellations/{name}/stories/` have correct `story_type` declared and that
no existing `follows_from` chain inverts spine order.

**Expected result for career-compass stories:**

| Story | story_type | spine_position | follows_from | Valid? |
|---|---|---|---|---|
| story.account-creation | onboarding | 1 | (none) | ✓ |
| story.job-search-journey | core-journey | 2 | story.account-creation | ✓ (1 → 2) |

Any story without `story_type` will trigger `cov.unclassified-story`
(already active). Resolve missing story_type declarations before merging B3,
as sequence checking requires a declared type to operate.

---

### C3 — Add `exposes` to `object.onboarding`

`object.onboarding` is the only existing object with an `outcomes` map and
therefore the only object immediately eligible for `exposes` declaration.

**Process at execution time:**
1. Read `constellations/career-compass/objects/object.onboarding.md` — note current `outcomes` map keys
2. Read all scenes that reference `object.onboarding` as a precondition source
3. Identify which outcome IDs those scenes reference via `{ source: "object.onboarding", outcome: "X" }`
4. Declare those IDs in `exposes`; any outcome not referenced externally is an implementation internal

`object.job-matching` and `object.match-explanation` cannot declare `exposes`
until their `outcomes` maps are authored. This is out of scope for this plan.

---

### C4 — Add `outcome_type` to existing `world_change` entries (career-compass)

Identify all career-compass scenes with `world_change` declared and annotate
each entry with the appropriate `outcome_type`. This enables B4 to run
deterministically rather than degrading to Pass 4 advisory.

Reference the `outcome_type` vocabulary in `meta.domain-vocabulary.yaml`
(added in A3a) to classify each entry. Do not guess — read the scene's
narrative prose to confirm whether the outcome is a signal, explanation,
state-change, or verification before annotating.

Scenes known to require this annotation at plan authoring time:
`scene.wolf-challenges-straw-house`, `scene.wolf-challenges-stick-house`,
`scene.wolf-challenges-brick-house`, `scene.embed-tracking-script`,
`scene.first-data-arrives`. Read the actual world_change content at execution.

---

### C5 — Add `spine_function` to existing location nodes (career-compass)

Annotate career-compass location nodes with `spine_function` per the mapping
provided in A2b. This enables B3b to enforce scene-level transition order
for the career-compass constellation.

**Process at execution time:**
1. Read each location file in `constellations/{name}/locations/` tagged `career-compass`
2. Assign `spine_function` per the A2b mapping table; verify against the
   location's prose (`## How You Arrive` and `## How You Leave` sections
   describe the transition context and should confirm the spine position)
3. For locations not in the A2b table, read the prose and determine whether
   to assign a spine function or use `exempt`

Three Pigs and Plausible Analytics locations may be annotated in a separate
pass — they are not required for B3b to operate on career-compass scenes.

---

## Phase D — Test Fixtures

Seven new fixtures extending the corpus from 25 to 32. Each follows the
existing pattern: a minimal self-contained constellation directory with an
`expected.yaml` declaring the exact pass/fail per validation pass.

Fixtures may be authored during Phase A. They are validated after Phase B
rules are active — a fixture authored before its rule exists will have an
`expected.yaml` that cannot yet be verified against the live checker.

---

### D1 — `test.rule-undeclared-actant-role`

**Tests:** B1 (`greimas.undeclared-actant-role`)

**Constellation contents:**
- `rule.X` with `actant_roles: [{object_ref: object.A, role: helper, condition: "..."}]`
  and `applies_to: [object.A, object.B]`
- `object.A`, `object.B` (minimal stub nodes)
- `scene.test-scene` with `object: object.B` and `connections.rules_in_effect: [rule.X]`
- `character.test-char`, `story.test-story` (to satisfy `every_character_has_story`)

**expected.yaml:**
```yaml
pass_1_result: pass
pass_2_result: pass
pass_3_result: warn
warnings:
  - node_id: scene.test-scene
    pass: 3
    rule: greimas.undeclared-actant-role
    severity: warn
    reason: "rule.X has actant_roles but no entry covers object.B"
```

---

### D2 — `test.rule-opponent-without-mitigation`

**Tests:** B2 (`greimas.opponent-without-mitigation`)

**Constellation contents:**
- `rule.Y` with `actant_roles: [{object_ref: object.A, role: opponent, condition: "..."}]`
  and NO `mitigation` field
- `object.A`, one character, one story

**expected.yaml:**
```yaml
pass_1_result: pass
pass_2_result: pass
pass_3_result: warn
warnings:
  - node_id: rule.Y
    pass: 3
    rule: greimas.opponent-without-mitigation
    severity: warn
    reason: "rule.Y has role: opponent in actant_roles but no mitigation declared"
```

---

### D3 — `test.propp-sequence-violation`

**Tests:** B3 (`propp.sequence-violation`)

**Constellation contents:**
- `story.onboarding-story` with `story_type: onboarding` (spine_position: 1)
  and `follows_from: [story.recovery-story]`
- `story.recovery-story` with `story_type: recovery` (spine_position: 4)

An onboarding story (spine 1) follows_from a recovery story (spine 4).
Recovery's position (4) exceeds onboarding's position (1): violation.

**expected.yaml:**
```yaml
pass_1_result: pass
pass_2_result: pass
pass_3_result: fail
failures:
  - node_id: story.onboarding-story
    pass: 3
    rule: propp.sequence-violation
    severity: block
    reason: "story.onboarding-story (spine_position: 1) follows_from story.recovery-story (spine_position: 4); recovery is at a later spine position but declared to come first"
```

---

### D4 — `test.signal-no-reaction`

**Tests:** B4 (`cov.signal-reaction-symmetry`)

**Constellation contents:**
- `story.test-story` containing `scene.signal-scene` and `scene.state-scene`
- `scene.signal-scene` has `world_change: [{id: match-returned, outcome_type: signal, description: "..."}]`
- `scene.state-scene` has `world_change: [{id: profile-saved, outcome_type: state-change, description: "..."}]`
- No scene with `outcome_type: explanation` or `scene_type: explanation`

**expected.yaml:**
```yaml
pass_1_result: pass
pass_2_result: pass
pass_3_result: warn
warnings:
  - node_id: story.test-story
    pass: 3
    rule: cov.signal-reaction-symmetry
    severity: warn
    reason: "story.test-story contains scene.signal-scene producing signal outcome match-returned but has no explanation scene or explanation world_change entry"
```

---

### D5 — `test.genette-focalization-violation`

**Tests:** B5 (`genette.focalization-violation`)

**Constellation contents:**
- `object.test-object` with:
  ```json
  "outcomes": {"public-outcome": "visible result", "internal-outcome": "implementation detail"},
  "exposes": ["public-outcome"]
  ```
- `scene.test-scene` with `object: object.test-object` and a precondition:
  `{ source: "object.test-object", outcome: "internal-outcome" }`

The scene references an outcome not in `exposes`.

**expected.yaml:**
```yaml
pass_1_result: pass
pass_2_result: pass
pass_3_result: warn
warnings:
  - node_id: scene.test-scene
    pass: 3
    rule: genette.focalization-violation
    severity: warn
    reason: "scene.test-scene references outcome internal-outcome from object.test-object, but internal-outcome is not in object.test-object.exposes"
```

---

### D6 — `test.propp-location-transition-violation`

**Tests:** B3b (`propp.location-transition-violation`)
**Genre:** narrative constellation only

**Constellation contents:**
- `constellation_genre: narrative` declared (or derived from tag set)
- `location.acquisition-loc` with `spine_function: acquisition` (spine_position: 3)
  and `connections.leads_to: [location.departure-loc]`
- `location.departure-loc` with `spine_function: departure` (spine_position: 2)
- `scene.test-scene` with `location: location.acquisition-loc`
  and `scene_type: happy-path` (no adversarial or recovery exemption)
- Minimal character, object, story to satisfy graph integrity rules

The scene is at an acquisition location that transitions to a departure
location (3 → 2). The scene is not typed adversarial or recovery:
violation. The constellation is tagged narrative so B3b fires; a product
constellation with the same setup would be exempt.

**expected.yaml:**
```yaml
pass_1_result: pass
pass_2_result: pass
pass_3_result: warn
warnings:
  - node_id: scene.test-scene
    pass: 3
    rule: propp.location-transition-violation
    severity: warn
    reason: "scene.test-scene at location.acquisition-loc (spine: 3) transitions to location.departure-loc (spine: 2); declare scene_type: adversarial or recovery if this regression is intentional"
```

---

### D7 — `test.propp-acquisition-outcome-required`

**Tests:** B3c (`propp.acquisition-outcome-required`)
**Genre:** product-story constellation only

**Constellation contents:**
- `constellation_genre: product-story` declared (or derived from tag set)
- `location.value-delivery` with `spine_function: acquisition`
- `scene.test-scene` with `location: location.value-delivery`,
  `connections.leads_to: [location.next-loc]`, and expected_outcomes
  containing only `severity: warning` entries — no blocking outcome
- `location.next-loc` (minimal stub)
- Minimal character, object, story

The character transitions out of an acquisition location without a blocking
expected outcome asserting value was delivered.

**expected.yaml:**
```yaml
pass_1_result: pass
pass_2_result: pass
pass_3_result: warn
warnings:
  - node_id: scene.test-scene
    pass: 3
    rule: propp.acquisition-outcome-required
    severity: warn
    reason: "scene.test-scene at acquisition location location.value-delivery transitions out but has no blocking expected outcome; add a blocking outcome asserting value delivery"
```

---

## Deferred Items

### Deferred Item 2 — n8n Verification Loop

**Target file:** `nsm/meta.scalability-constraints.yaml`

Add to `known_risks`:

```yaml
- id: risk.dramatica-character-object-eligibility
  description: >
    Dramatica's Character/Object relationship requires that a character can
    only exercise an object they have the Ability or Motivation to use. In
    SDD terms: a scene's primary_character must satisfy at least one declared
    character_gate on the scene's object, or the character's declared attributes
    must be compatible with the object's entry_conditions. This check is
    currently unenforced at the schema level — compatibility is verified only
    through story-level entry_conditions prose, not as a deterministic
    scene-level check. Implementing it requires character nodes to declare
    typed attributes that can be matched against object preconditions — a
    Phase 2 schema addition not in the current schema.
    Until then, this half of Dramatica is covered only by Pass 4 reasoning:
    "does this character plausibly have the ability and motivation to use
    this object?" B4 (cov.signal-reaction-symmetry) covers the Dramatica
    action-reaction half; this item covers the eligibility half.
  category: planned-check
  threshold: Phase 2 character attribute typing
  mitigation: >
    cov.signal-reaction-symmetry (B4) covers the Dramatica action-reaction
    half. Pass 4 (module.invest-gate, criterion V) provides partial coverage
    through the question "does this character's goal align with this
    object's value?" Full deterministic enforcement deferred to Phase 2.
  status: deferred
  phase_target: Phase 2
  plan_ref: docs/NARRATIVE-FRAMEWORK-PLAN.md
  last_reviewed: 2026-05-11

- id: risk.n8n-verification-loop
  description: >
    The four-framework verification loop (Proppian sequence, Greimas role check,
    Dramatica symmetry, Genette focalization) has been specified as a potential
    n8n automation: changes to object or eval nodes in Git trigger a webhook
    that runs all four gate checks against affected scenes and stories, then
    posts a report to Slack or GitHub with affected node IDs, gate number,
    principle violated, and owner from the owned_by field.
    This pattern requires a running validator CLI (Phase 2), a deployment
    pipeline, and an n8n instance. None exist at Phase 1 completion.
  category: planned-automation
  threshold: Phase 2 CLI complete
  mitigation: >
    All four gate checks are implemented as Pass 3 deterministic rules in
    Phase B of the narrative framework integration plan. The pre-PR gate
    (manual corpus run) enforces them synchronously until the automation
    loop is wired. Automation is a delivery optimization, not a correctness
    requirement — the rules fire correctly without it.
  status: deferred
  phase_target: Phase 3
  plan_ref: docs/NARRATIVE-FRAMEWORK-PLAN.md
  last_reviewed: 2026-05-11
```

---

## Sequencing Summary

| Step | File | Depends on | Severity when active |
|---|---|---|---|
| A1 | meta.schema.yaml | — | no rules yet |
| A2 | meta.story-taxonomy.yaml | — | no rules yet |
| A2b | meta.schema.yaml | A2 | no rules yet |
| A3a | meta.domain-vocabulary.yaml | — | no rules yet |
| A3b | meta.schema.yaml | A3a | no rules yet |
| A4 | meta.schema.yaml | — | no rules yet |
| B1 | meta.schema.yaml | A1 | warn |
| B2 | meta.schema.yaml | A1 | warn |
| B3 | meta.story-taxonomy.yaml | A2 | **block** — merge last in Phase B |
| B3b | meta.schema.yaml | A2, A2b, genre tagging | warn — narrative only |
| B3c | meta.schema.yaml | A2, A2b, genre tagging | warn — product-story only |
| B4 | meta.story-taxonomy.yaml | A3a, A3b | warn |
| B5 | meta.schema.yaml | A4 | warn |
| C1 | constellations/{name}/rules/*.md | B1, B2 | clears B1/B2 warns |
| C2 | constellations/{name}/stories/*.md | B3 | pre-check; clears B3 preconditions |
| C3 | constellations/career-compass/objects/object.onboarding.md | B5 | enables B5 enforcement |
| C4 | constellations/{name}/scenes/*.md (world_change entries) | B4 | enables B4 deterministic mode |
| C5 | constellations/{name}/locations/*.md | B3b, B3c | enables B3b and B3c enforcement |
| D1–D7 | nsm/test/ | B1–B5, B3b, B3c active | verifies new rules |
| Deferred | meta.scalability-constraints.yaml | — | informational |

**Within Phase A:** A1, A2, A3a, A4 are independent — merge in any order.
A2b requires A2 first. A3b requires A3a first.

**Within Phase B:** B1, B2, B4, B5 are warns — merge in any order after
their A dependencies. B3 is the only block — merge it after C2 confirms
no existing story violates the sequence rule. Merge B3b and B3c only after
both C5 (location spine annotations) and genre tagging are in place; these
rules cannot scope correctly without a constellation_genre declaration.

**Phase C before Phase D verification:** Fixtures D1–D6 are self-contained
minimal constellations. Author them any time. Verify expected.yaml output
only after Phase B rules are active in the checker.
