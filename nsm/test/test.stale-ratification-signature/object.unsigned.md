```json
{
  "id": "object.unsigned",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "fixture"
}
```

# Object: Unsigned

The other control, and the rule's deliberate limit. This node carries no `ratified`
block at all. An unsigned node is not a violation — it is unsigned, which is a fact,
not a defect. BR-S19 must stay silent here: the rule is narrower than the gap it
addresses, and "nothing merges unless signed" is the consuming repo's CI policy, not
an engine rule.
