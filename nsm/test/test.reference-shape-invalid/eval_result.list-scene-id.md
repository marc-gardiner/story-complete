```json
{
  "id": "eval_result.list-scene-id",
  "type": "eval_result",
  "version": "1.0",
  "owned_by": "fixture",
  "scene_id": ["scene.nowhere"],
  "run_date": "2026-09-26",
  "pass_rate": 1.0,
  "threshold": 1.0,
  "result": "pass",
  "outcome_block_sha": "0000000000000000000000000000000000000000000000000000000000000000"
}
```

# Eval result: list-valued scene_id

`scene_id` is a list, not a single node ID. `_p2_check_eval_result_refs` indexes
`nodes` with this raw value, so an unguarded list crashed Pass 2 with an
unhashable-type TypeError (BUG-C06) before BR-S23 was extended to cover this field.
