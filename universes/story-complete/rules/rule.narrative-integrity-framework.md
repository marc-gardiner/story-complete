```json
{
  "id": "rule.narrative-integrity-framework",
  "type": "rule",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "category": "reliability",
  "assertion": "Four narrative theory frameworks each govern exactly one structural relationship in the spec graph. Propp governs Rule x Location (spine transitions). Greimas governs Story x Rule integrity (actant role consistency). Dramatica governs Signal x Reaction symmetry. Genette governs Scene x Object knowledge boundaries. Each framework's rules fire only for the genres where they apply.",
  "applies_to": ["object.nsm-validator"],
  "review_frequency": "on-architecture-change",
  "mitigation": "Narrative integrity violations are warnings, not blocks (except propp.sequence-violation, which is blocking for all genres). Violations signal design decisions that require documentation — either correct the structure or document why the violation is intentional in the story's decision_log.",
  "tags": ["story-complete", "product-governance"]
}
```

# Rule: Narrative Integrity Framework

## The World Physics

Story Complete's semantic graph checks are grounded in four narrative theory frameworks, each mapped to exactly one structural dimension of the spec graph. This partitioning is a foundational closed decision â€” see `docs/PRINCIPLES.md` Â§ Narrative Framework Responsibility Assignment.

**The full assertion:** `{{self.assertion}}`

## Framework Assignments

### Propp â€” Rule Ã— Location (spine transitions)

Propp's morphology defines a strict sequence of narrative functions. In product-spec universes, these map to the product arc: lack â†’ departure â†’ acquisition â†’ return â†’ resolution. Spine violations reveal stories that require world states before the world states that produce them exist.

- **`propp.sequence-violation`** (block, all genres): A `follows_from` chain places a story covering higher spine ordinals before one covering lower ordinals.
- **`propp.location-transition-violation`** (warn, narrative genres only): Scene sequence visits a higher-ordinal spine location before a lower-ordinal one.
- **`propp.acquisition-outcome-required`** (warn, product-spec only): A core-journey story has no scene with `outcome_type: signal` â€” the primary value delivery must produce an observable signal.

### Greimas â€” Story Ã— Rule (actant role consistency)

Greimas's actantial model defines how roles â€” Subject, Object, Helper, Opponent â€” interact in a narrative. A world rule may act as Helper in one story (enabling a character) and Opponent in another (constraining them). When a rule switches roles without documentation, the transition is an unacknowledged design decision.

- **`greimas.undeclared-actant-role`** (warn, all genres): A rule appears in a story's `rules_in_effect` without an `actant_roles` entry for that story.
- **`greimas.opponent-without-mitigation`** (warn, all genres): A rule plays `Opponent` in `actant_roles` but declares no `mitigation` field â€” the story names an adversary without specifying how the character overcomes it.

### Dramatica â€” Signal Ã— Reaction symmetry

Dramatica's throughline model requires that when a signal (state change, outcome announcement) is produced, a corresponding reaction (explanation, interpretation) follows. A signal without a reaction leaves the character â€” and the reader â€” without the meaning of the state change.

- **`cov.signal-reaction-symmetry`** (warn, product-spec only): A story contains a `signal` outcome in `world_change` but no scene in the story declares an `explanation` outcome.

### Genette â€” Scene Ã— Object (knowledge boundary)

Genette's focalization theory limits what a narrator can know to what their focalized position allows. In Story Complete, a scene's character can only act on information that the object exposes. Preconditions referencing internal object outcomes the character cannot observe are epistemically incoherent.

- **`genette.focalization-violation`** (warn, all genres, opt-in): A scene precondition references an object outcome not in the object's `exposes` list â€” the character is acting on knowledge they cannot have from their position.

## Connections

```json
{
  "rules": [],
  "applies_to": ["object.nsm-validator"]
}
```

