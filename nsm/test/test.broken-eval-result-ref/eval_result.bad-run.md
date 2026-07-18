```json
{
  "id": "eval_result.bad-run",
  "type": "eval_result",
  "version": "1.0",
  "scene_id": "scene.nonexistent-scene",
  "run_date": "2026-05-27",
  "pass_rate": 0.6,
  "threshold": 0.8,
  "result": "fail",
  "outcome_block_sha": "0000000000000000000000000000000000000000000000000000000000000000",
  "owned_by": "test-harness",
  "tags": [
    "test-corpus"
  ]
}
```

Test fixture — not evaluated for prose quality. eval_result.scene_id references
scene.nonexistent-scene which has no node file. Pass 2 must block on the scene_id field.
