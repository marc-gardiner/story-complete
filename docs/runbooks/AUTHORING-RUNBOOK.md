# Runbook — Authoring a Change to a Universe

One page. From "I have something to model" to "it merged."

**Before you start:** read [`AUTHORING-GUIDE.generated.md`](../AUTHORING-GUIDE.generated.md) for the field reference. Never infer a field from an existing node — it may predate the schema.

---

## 1. Scope the read

Do not load the whole universe. Read the frontmatter of every file in `stories/`, find the story your change touches, then read that story in full. Read the frontmatter of its scenes, and — one hop only — the `world_change[]` of any scene outside the story that your preconditions will reference. Read prose only for scenes whose *content* you must know.

If your change touches no existing story, you are adding a story. Same sequence: you still need to know what world state already exists, because your new story's entry conditions have to come from somewhere.

## 2. Establish what is already true

Run the context export:

```
python tools/nsm_context.py export --universe {name}
```

Section 2 — *Satisfiable World State* — is the list of every `{source, outcome}` pair you are allowed to write a precondition against. Anything not on that list does not exist yet. Section 3 — *Graph Gaps* — tells you what is already unfinished, so you do not build on sand.

## 3. Author

Work outside-in: the story first (who, what journey, where it ends), then the scenes.

For each scene, answer five questions. If you cannot answer all five, you do not have a scene yet — you have a step inside one.

1. **Who, where, what.** One character, one location, one object. If you need two objects, it is two scenes.
2. **What must already be true.** Each precondition is a `{source, outcome}` pair naming an outcome actually declared in that source's `world_change[]`. Look it up. Do not infer it from the source's prose.
3. **What success looks like.** The `## Expected Outcomes` section, each with a severity. This is the acceptance criteria list, and it is the only place acceptance criteria may come from.
4. **How it goes wrong.** The `## When It Goes Wrong` section. Specific to this interaction — not "the server is down." Every object needs at least one `coverage_role: adversarial` scene somewhere.
5. **What changed.** The `world_change[]` array. This is what makes the *next* scene possible. A scene that changes nothing is not a state transition.

New entities (character, location, object, rule) get authored first — a scene cannot reference a node that does not exist.

## 4. Validate

```
python nsm/validate.py --universe {name}
```

Fix every **BLOCK**. There is no override, and the block is almost always telling you something true: a precondition nothing produces means a scene is missing upstream, not that the check is wrong.

Answer every **WARN**. A warn is a question. The two you will meet most:

- *INVEST S — story oversized* (more than seven scenes). Usually two stories wearing a coat. Split it.
- *SPIDR — two dimensions firing* (soft block). Split it, or keep it and record why in the story's `decision_log`. A rationale that lives only in a PR comment is a rationale that is lost.

Read the **INFORM** lines; do not chase them.

## 5. Before the PR

- `python nsm/validate.py --test` — the full fixture corpus. Everything passes, or nothing merges.
- Any `contradicts` edge on a node you touched blocks the merge. See the [contradiction-resolution runbook](CONTRADICTION-RESOLUTION.md).
- If you changed the schema or a meta file: regenerate the authoring guide (`python tools/nsm_context.py guide`) and update the self-model. A schema change without a self-model update is drift, and it is a documentation failure, not a follow-up ticket.

---

## Common failures and what they actually mean

| What you see | What it is telling you |
|---|---|
| Precondition not satisfiable | The scene can never happen. A scene is missing upstream, or your `{source, outcome}` names an outcome the source does not declare. |
| Circular `follows_from` | Two scenes each claim to depend on the other. One of them does not. |
| Object has no scene | You modelled a capability nobody uses. Either it is not a capability, or you have not authored the scene that exercises it. |
| Object has no adversarial scene | You have specified how the capability succeeds and not how it fails. Half a spec. |
| Condition has no `satisfied_by` | You named a world state nothing produces. It can never be true. |
| Contradiction | A design decision nobody has made. Do not pick one side quietly. |
| `contrasts_with` shares fewer than two of character/location/object | The two scenes are not variants of each other; the edge is claiming something false. |
