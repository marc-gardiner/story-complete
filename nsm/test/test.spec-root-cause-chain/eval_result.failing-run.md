```json
{
  "id": "eval_result.failing-run",
  "type": "eval_result",
  "version": "1.0",
  "scene_id": "scene.failing-scene",
  "run_date": "2026-05-22",
  "pass_rate": 0.4,
  "threshold": 0.8,
  "result": "fail",
  "outcome_block_sha": "0a691b06d32a65609eece5e39a7a08f689dc8fb023e8d6e1f863e3c302d34c6d",
  "owned_by": "test-harness",
  "tags": [
    "test-corpus"
  ]
}
```

Test fixture — not evaluated for prose quality. eval_result with result: fail.
The spec root-cause traversal should trace scene.failing-scene back to scene.root-scene
and emit an inform on eval_result.failing-run with the chain.
