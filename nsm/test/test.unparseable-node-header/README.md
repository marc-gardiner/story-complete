# Not A Node

This file carries no node prefix, so it is not a node and must never be reported —
even though it contains a fenced JSON block that does not parse:

```json
{ "this": "is an example in prose", "and it is": deliberately broken, }
```

This is the control case for BR-S18. The rule keys on the **filename**, not the
content. Deciding by content would make this README a broken node, and would leave a
file named `scene.foo.md` with a truncated header invisible — which is the defect the
rule exists to close. READMEs and planning docs live beside node files throughout the
corpus (nine of them across `universes/`), and they must stay invisible.
