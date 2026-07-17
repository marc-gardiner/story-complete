```json
{
  "id": "scene.telemetry-validated",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.spec-author",
  "location": "location.validation-pipeline",
  "object": "object.nsm-validator",
  "scene_type": "standard",
  "pass_threshold": 0.85,
  "prominence": "moderate",
  "preconditions": [
    { "source": "scene.pass3-passed", "outcome": "semantic-graph-valid" }
  ],
  "character_state": {
    "emotional": "trusting",
    "expectation": "The semantic graph is valid; now the telemetry check should confirm that the blocking outcomes the spec promises are actually observable in production",
    "fear": "A blocking outcome that no telemetry event can witness — a promise the running product can never be measured against"
  },
  "character_state_after": {
    "emotional": "confident",
    "shift": "Every blocking outcome is bound to a registered telemetry event; the coverage summary confirms the spec is observable, not just internally coherent"
  },
  "world_change": [
    {
      "id": "telemetry-coverage-confirmed",
      "description": "Pass 3 has run the instrumentation-registry checks (T1 unregistered event, T2 success-criteria event, T3 unobservable blocking outcome) and reported a coverage summary (T4); every telemetry.event reference resolves to nsm/meta.instrumentation-registry.yaml and the proportion of instrumented blocking outcomes is reported at the universe level",
      "outcome_type": "verification"
    },
    {
      "id": "observability-explained",
      "description": "The validator's telemetry output names each unregistered event and each unobservable blocking outcome with its node ID and field path, so the spec-author knows exactly which promises the running product cannot yet witness",
      "outcome_type": "explanation"
    }
  ],
  "tags": ["story-complete", "product-governance"],
  "expected_outcomes": [
    {
      "id": "scene.telemetry-validated/o1",
      "outcome": "**Every referenced telemetry event resolves to the registry** — no scene or story names a `telemetry.event` absent from `nsm/meta.instrumentation-registry.yaml`."
    },
    {
      "id": "scene.telemetry-validated/o2",
      "outcome": "**No blocking outcome is unobservable** — every blocking expected outcome that should be measured in production carries a telemetry binding, or its absence is a deliberate, reviewed choice."
    },
    {
      "id": "scene.telemetry-validated/o3",
      "outcome": "**The coverage summary is emitted and actionable** — the universe-level inform reports the instrumented proportion of blocking outcomes, and each gap names a node ID and field path."
    },
    {
      "id": "scene.telemetry-validated/o4",
      "outcome": "**The telemetry pass is deterministic** — it reads only the static registry; no API call is made inside Pass 3."
    }
  ],
  "connections": {
    "follows_from": ["scene.pass3-passed"],
    "leads_to": ["scene.universe-fixture-passes"],
    "rules_in_effect": ["rule.determinism-boundary"]
  }
}
```

# Scene: Telemetry Validated

## Setup

Pass 3's semantic graph checks have passed (`scene.pass3-passed` outcome `semantic-graph-valid`). The graph is coherent — preconditions are satisfiable, coverage holds, the narrative integrity checks produce no blocks. But a structurally valid spec can still promise outcomes the running product has no way to observe. A blocking expected outcome that no telemetry event witnesses is a claim that can never be measured in production.

{{character.name}} knows the difference between a spec that is internally coherent and one that is observable. The instrumentation registry (`nsm/meta.instrumentation-registry.yaml`) is the contract between the spec and production telemetry: every `telemetry.event` a scene or story references must be a registered event, and every blocking outcome should be bound to one.

## The Interaction

The telemetry pass (`nsm/_pass3_telemetry.py`) runs as part of Pass 3, but only when an instrumentation registry exists and only against nodes that declare structured `expected_outcomes` or `success_criteria` — prose-only outcomes are not examined. It runs four checks:

- **T1 (BR-T2) — unregistered event.** Each `expected_outcomes[i].telemetry.event` value on a scene must appear in the registry. An unregistered event is a warning: the spec references a signal production does not emit.
- **T2 (BR-T3) — success-criteria event unregistered.** Each story `success_criteria[i].event` where `measurement: telemetry` must likewise resolve to a registered event.
- **T3 (BR-T1) — unobservable blocking outcome.** A `blocking` expected outcome that declares no `telemetry` binding is flagged: the outcome cannot be observed in production, so the product can never be measured against it.
- **T4 (BR-T4) — coverage report.** A universe-level inform reports the proportion of blocking outcomes that carry a telemetry binding.

Every check is deterministic — the registry is a static file, the comparison is set membership. No LLM call is involved, so `rule.determinism-boundary` holds.

For this self-model universe the registry exists globally, but the self-model's own scenes declare their outcomes in prose rather than as structured `expected_outcomes` arrays, so the telemetry pass emits nothing here. The check is exercised against product universes such as Career Compass, whose scenes bind blocking outcomes to registered events.

## Expected Outcomes

- **Every referenced telemetry event resolves to the registry** — no scene or story names a `telemetry.event` absent from `nsm/meta.instrumentation-registry.yaml`. `severity: blocking`
- **No blocking outcome is unobservable** — every blocking expected outcome that should be measured in production carries a telemetry binding, or its absence is a deliberate, reviewed choice. `severity: warning`
- **The coverage summary is emitted and actionable** — the universe-level inform reports the instrumented proportion of blocking outcomes, and each gap names a node ID and field path. `severity: warning`
- **The telemetry pass is deterministic** — it reads only the static registry; no API call is made inside Pass 3. `severity: blocking`

## When It Goes Wrong

**A referenced event is not registered.** A scene declares `expected_outcomes[i].telemetry.event: "match.viewed"` but the registry has no such event. T1 warns (BR-T2). {{character.name}} either registers the event in `nsm/meta.instrumentation-registry.yaml` or corrects the reference to an existing event.

**A blocking outcome has no telemetry binding.** A scene promises a blocking outcome but declares no `telemetry` block on it. T3 warns (BR-T1): the outcome cannot be witnessed in production. {{character.name}} binds it to a registered event or downgrades the outcome's severity if it is genuinely not a production-observable claim.

**The registry does not exist.** A universe with no `nsm/meta.instrumentation-registry.yaml` suppresses every telemetry check. This is expected for universes that have not yet defined their production instrumentation — the absence is silent, not a failure.

## World Change

After this scene, the universe's observable promises have been checked against the instrumentation contract. `telemetry-coverage-confirmed` is produced: every telemetry reference resolves and the blocking-outcome coverage is reported. The spec is not just coherent — it is measurable against the running product.

## Connections

This scene follows from `scene.pass3-passed` and leads to `scene.universe-fixture-passes`. It is governed by `rule.determinism-boundary` — the telemetry pass reads a static registry and makes no LLM call.
