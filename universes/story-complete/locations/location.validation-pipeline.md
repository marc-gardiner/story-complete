```json
{
  "id": "location.validation-pipeline",
  "type": "location",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "spine_function": "test",
  "system_state": "{ node_files_present: true, validator_running: true, pass_results_pending: true }",
  "tags": ["story-complete", "product-governance"],
  "connections": {
    "reached_from": ["location.authoring-environment"],
    "leads_to": ["location.serialized-output"],
    "characters_who_visit": ["character.spec-author"],
    "objects_present": ["object.nsm-validator"],
    "rules_in_effect": ["rule.determinism-boundary"]
  }
}
```

# Location: The Validation Pipeline

## What This Place Is

The validation pipeline is the environment in which the NSM validator evaluates a universe. In practice this is a terminal, a CI check, or a pre-commit hook — but the location is the state of judgment. The spec-author's work is being measured against the schema, the reference graph, and the semantic rules. The validator is the authority here.

This location exists at two scales: local (the spec-author running `python nsm/validate.py` in their terminal) and remote (GitHub Actions running the same validator on a PR). The rules are identical at both scales. The consequence differs: a local failure is a signal to the author; a remote failure is a blocked merge.

## The Atmosphere

The validation pipeline is terse and precise. It reports pass, warn, or fail. It names the node, the field, the failure reason. It does not soften the output. The spec-author in this location is receiving a judgment, not a suggestion.

There is a particular quality to a clean pass. When all three deterministic passes return green, the universe has been declared structurally valid by the same validator that governs every other universe in the corpus. That is not a guarantee of product correctness. It is a guarantee that the graph is internally consistent — references resolve, preconditions are satisfiable, coverage is sufficient.

Warnings are different. A warning is the validator saying: this is allowed, but you should know about it. A story with a `follows_from` connection is less independent than the INVEST criterion prefers. A scene with four preconditions may be testing a data-convergence scenario that could be split. The validator reports these, passes, and leaves the decision to the author.

## What Is Present Here

The NSM validator (`object.nsm-validator`) is the only object. It runs Pass 1 (schema conformance), Pass 2 (reference resolution), Pass 3 (semantic graph), and Pass 3L2 (universe fixture assertions). Each pass is deterministic. Pass 3.5 (prose precondition satisfiability via constrained LLM) is available but not required.

The validator emits structured output: pass/warn/fail per pass, with specific node IDs, field paths, and failure reasons for every issue. The output is human-readable in the terminal and machine-readable with `--format json`.

## How You Arrive

You arrive at the validation pipeline by running the validator — manually in a terminal, or automatically via a pre-commit hook or CI trigger. The universe does not know when it is being evaluated. The validator reads the files.

You also arrive here involuntarily when a PR is opened and CI runs automatically. At that point the spec-author may not be present. The validator reports to the PR, not to the author.

## How You Leave

You leave when the validator run completes. On a clean pass, you leave toward `location.serialized-output` — the spec is valid and ready to export. On a fail, you leave back toward `location.authoring-environment` to correct the issue. On a warn, you leave with a decision to make: acknowledge the warning and continue, or return to authoring to address it.

## Connections

This location is reached from `location.authoring-environment`. It transitions to `location.serialized-output` on a clean or warned pass.
