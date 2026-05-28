```json
{
  "id": "condition.trial-active",
  "type": "condition",
  "version": "1.0",
  "status": "active",
  "owned_by": "test",
  "assertion": "user is within their trial period",
  "satisfied_by": [
    "scene.closing-scene"
  ]
}
```

# Condition: Trial Active (test fixture)

World state condition representing that the user is still in their trial period.
A scene that closes this condition permanently ends the trial.
