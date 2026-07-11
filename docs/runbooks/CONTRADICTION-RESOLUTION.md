# Runbook — Resolving a Contradiction

One page. A `contradicts` edge merge-blocks **both** nodes. This is how you clear it.

---

## What a contradiction actually is

Two nodes are connected by `contradicts` when their expected outcomes cannot both be true. The validator blocks both until it is resolved.

This is not a validator defect and it is not a nuisance. It is the tool doing the one thing a flat backlog can never do: catching a product decision that nobody has made. Two people specified two futures, and both are sitting in the model. Somebody has to choose.

The block is deliberate. If contradictions could ship, they would ship — and they would surface later as a defect, an argument in a standup, or a rewrite.

## The four legitimate resolutions

Exactly one of these is true. Work out which.

**1 — One of them is wrong.** The most common case. One scene was authored against an older understanding, or on an assumption that has since been overtaken. Correct that scene's expected outcomes and `world_change`. Remove the `contradicts` edge. Note the correction in the story's `decision_log`.

**2 — They are not actually in conflict — they are gated.** Both outcomes are true, but under different world states. This is the case people miss. If scene A holds when the user is verified and scene B holds when they are not, the two do not contradict; they are guarded by a condition nobody declared. Author the `condition.` node, declare its `satisfied_by` scenes, add it as a typed precondition to both scenes, and remove the edge. Note that this keeps the graph flat — it is the same move as the flatness discipline: a world-state variable, not a branch.

**3 — They are the same scene, twice.** Two authors modelled the same interaction and diverged. Merge them into one scene. Decide which outcomes survive. Delete the loser and repoint every reference to it. Do not leave both with a `contrasts_with` — a contrast requires a *deliberate* difference in outcome, not an accidental one.

**4 — The product genuinely must choose, and hasn't.** This is not yours to resolve at the keyboard. Escalate to whoever owns the decision. Bring both nodes, state the incompatibility in one sentence, and state what is blocked by not deciding. Until it is decided, both nodes stay blocked — which is correct, because building either one would be building on a coin flip.

## The one illegitimate resolution

**Deleting the edge.** The nodes still contradict; you have only stopped the validator saying so. The contradiction now ships silently, which is strictly worse than the state you started in — you have removed the evidence and kept the defect.

If you find yourself reaching for this because the edge "was probably a mistake," check first: does the contradiction still hold? Read both nodes' `## Expected Outcomes`. If they can both be true, the edge was mis-declared, and removing it is resolution #1 (one of them — the edge — was wrong). Say that in the `decision_log`. The difference between a legitimate removal and an illegitimate one is entirely whether you checked.

## Procedure

1. **Read both nodes in full.** Frontmatter and prose, both sides. The contradiction usually lives in `## Expected Outcomes`; sometimes it lives in `world_change[].sets` assigning the same key two values.
2. **State the incompatibility in one sentence.** "`scene.a` says the recommendation is returned instantly; `scene.b` says the candidate reviews it before it is returned." If you cannot write that sentence, you do not yet understand the conflict — and you certainly cannot resolve it.
3. **Pick the resolution** from the four above.
4. **Apply it.** Correct the node(s), or author the gating condition, or merge, or escalate.
5. **Document it.** The design decision goes in the `decision_log` of the story that owns the scenes — in the node, in the repo, where the next author will find it without asking anyone. A decision that lives in a PR comment does not exist.
6. **Remove the edge** — only once the underlying conflict is gone.
7. **Revalidate.** `python nsm/validate.py --universe {name}`, then `python nsm/validate.py --test`.

---

## A related signal, one step earlier

The validator also warns (BR-I18, QUS conflict-free) when two scenes assign the same `world_change[].sets` key two different values with **no** `contradicts` edge between them. That is an *implicit* contradiction — the same defect, undeclared.

Two ways out: if the conflict is real, add the `contradicts` edge and come back to the top of this runbook. If it is not real, reconcile the values. Do not suppress the warning, and do not rename the key to make it go away — the key collision is the finding.
