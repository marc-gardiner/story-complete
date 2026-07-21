# What to do with the outcomes no test suite can assert

**Date:** 2026-07-21
**Status:** **§ 6 sequence approved 2026-07-21** — groups A, B and C are resolved first and
the `verified_by` escape hatch ships last, as recommended. One condition added to § 5 that
this memo did not propose: **every use of the hatch requires Marc's explicit approval**, and
that approval must be mechanically enforced rather than left to review. See § 5.1.
**Occasion:** Continuity slice 4. Tagging this repo's own suite left 11 of 24 self-model
scenes uncovered, and BR-CT2 blocks on any of them, so Layer 3 has still never executed
against the self-model.
**Reading:** `docs/BUSINESS-RULES.md` § Category 11, ROADMAP Goal #9.

---

## 1. The finding: this is four problems, not one

The uncovered scenes were first written up as "human scenes needing an escape hatch."
That was too coarse. Read outcome by outcome rather than scene by scene, they fall into
four groups that want four different answers — and one of them is a real bug in the
self-model rather than a limitation of testing.

| | Group | Outcomes | Wants |
|---|---|---|---|
| **A** | Evidence exists, bound to another scene | `node-authored/o1–o4`, `contradiction-resolved/o1`, `/o3` | a tooling change |
| **B** | Human outcome with a machine-checkable proxy | all of `schema-consulted`, `summary-extracted`, most of `narrative-reviewed` | re-authoring |
| **C** | An outcome about someone else's product | all of `ai-context-injected` | a boundary decision |
| **D** | Genuinely unverifiable judgement | `node-authored/o5`, `narrative-reviewed/o4`, `contradiction-resolved/o2`, `/o4` | the escape hatch |

Only group D actually needs a new schema affordance. It is four outcomes, not six scenes.

---

## 2. Group A — the evidence exists and is spoken for

`scene.node-authored` declares:

> o1 — the node file has all required fields populated with valid values
> o3 — all node IDs referenced in `connections` exist as files in the universe
> o4 — the `id` field matches the file prefix and the kebab-case filename

Those are Pass 1 and Pass 2. They are tested — thoroughly — in `tests/test_pass1.py` and
`tests/test_pass2.py`. But **the extractor takes one scene per test**
(`tools/extract_pytest.py`: the marker loop overwrites), and those tests are tagged to
`scene.pass1-passed` and `scene.pass2-passed`, which claim the same behaviour from the
validator's side rather than the author's.

So the self-model contains two scenes describing one verification from two narrative
angles, competing for the same evidence. Same for `contradiction-resolved/o1` and `/o3`.

**This is worth naming plainly: it is a modelling defect, not a testing one.** A scene is
one character × one location × one object. `scene.node-authored` (Jordan, authoring
environment, node-schema) and `scene.pass1-passed` (Jordan, validation pipeline,
nsm-validator) are legitimately different scenes — but they should not declare the same
outcomes, and the fact that they do was invisible until something tried to join tests to
outcomes.

**Three options:**

1. **Let a test claim more than one scene.** The manifest format already carries a list
   per test; the extractor's marker loop is what collapses it. Smallest change, and it is
   *true* — a Pass 1 test genuinely is evidence for both scenes. Risk: it makes coverage
   look better without any new testing, and a test claiming six scenes is a tag nobody
   audits.
2. **Re-author the narrative scene's outcomes** so they describe the author's experience
   rather than restating the validator's behaviour — "the author learns which field is
   wrong without opening the schema", not "required fields are populated".
3. **Accept the overlap** and leave one of the pair uncovered forever.

**Recommendation: 2, with 1 as a follow-up if it is still needed.** Option 2 fixes the
actual defect. Two scenes asserting identical outcomes is duplication in the spec, and
resolving it by teaching the tooling to double-count is the wrong direction — it makes
the graph's redundancy permanent and invisible.

---

## 3. Group B — re-author the comprehension as the artifact

`scene.schema-consulted` declares four outcomes of the form *"Jordan can name every
required field for the node type they plan to author."*

No test can assert what Jordan can name. But every one of these has a **checkable proxy**:
the artifact that makes the comprehension possible. Rewrite the outcome to describe the
artifact and it becomes both testable *and* a better specification, because it names what
the product must deliver rather than what a person must feel:

| Today (unverifiable) | Rewritten (checkable) | Already tested? |
|---|---|---|
| Jordan can name every required field for the node type | the field reference lists every required field for every node type, current with the schema | ✅ `test_guide_covers_every_node_type` |
| Jordan can name the required prose sections | the field reference lists the required prose sections for every node type | ✅ `test_guide_lists_every_required_narrative_section` (added 2026-07-21) |
| Jordan understands the id prefix pattern | the field reference states the id pattern per node type | ✅ (guide covers node types) |
| Jordan understands `follows_from` / `leads_to` directionality | the field reference states the direction and inverse of every connection type | ✅ `test_guide_covers_every_connection_type` |

**Row two is a live gap that this exercise found — and fixing it, on 2026-07-21, found a
larger one.** `meta.schema.yaml` declares `required_narrative_sections` for seven node
types and `docs/AUTHORING-GUIDE.generated.md` never listed them, which was the BR-G10
coverage gap this row names. It is now closed: the guide renders each type's prose
skeleton and a test asserts every declared heading reaches it.

What the fix corrected is this memo's own premise. **Pass 1 does not block when a section
is missing.** No pass reads the field — `required_narrative_sections` appears in the
schema and in no line of validator code, and a node carrying none of its declared sections
validates clean. The claim was wrong when written here and wrong when copied into the
roadmap. So the guide documents the skeleton as unenforced, and the real gap — a schema
declaration no check honours, with 20% of the corpus already drifted from it — moves to
the roadmap as its own item. It is not a decision this memo needs to make.

`summary-extracted` and `narrative-reviewed` follow the same pattern: their comprehension
outcomes proxy onto "the stakeholder slice carries every story journey and every rule
assertion", which is checkable and currently untested.

**Recommendation: re-author these outcomes against the artifact.** It is the change that
improves the spec rather than working around it.

---

## 4. Group C — `ai-context-injected` measures the wrong subject

Its outcomes are about a third party's behaviour:

> o1 — **the AI tool's response** names specific node IDs from the universe
> o4 — **the AI tool** distinguishes between active and stub nodes

Story Complete's stated boundary is that it produces the validated input and existing AI
harnesses generate the artifacts. These outcomes assert the quality of the harness's
output — the same class of claim as Layer 4 semantic adequacy, which was deferred on
2026-07-21 for exactly this reason: *Story Complete says whether the spec is covered, not
whether the work built on it is any good.*

**Recommendation: re-author against what the export contains**, which is the part this
product controls and can be held to — the context package names every active node, marks
every stub as a stub, and carries every rule assertion. If instead the scene is meant to
describe an evaluation of a harness, it belongs in an eval fixture, not in the self-model's
active graph.

---

## 5. Group D — the escape hatch, and where it belongs

What is left is genuinely unverifiable, and legitimately worth having written down:

> `node-authored/o5` — the prose in the Setup section is specific enough to serve as a fixture input
> `narrative-reviewed/o4` — the review produces no open questions that should have been in the spec
> `contradiction-resolved/o2` — the design decision is documented in prose
> `contradiction-resolved/o4` — the corrected scene's expected outcomes are internally consistent

Four outcomes. No test settles any of them.

### The affordance goes on the outcome, not the scene

This is the load-bearing design point. A scene-level "not machine-checkable" flag would
exempt `node-authored`'s **four checkable outcomes along with its one unverifiable one** —
losing real coverage silently, which is the precise failure BR-G12 and BR-CT2 exist to
prevent. Every scene in group D is *mixed*. The exemption has to be as fine-grained as the
thing being exempted.

### Proposed shape

An optional field on each `expected_outcomes[]` entry:

```json
{
  "id": "scene.node-authored/o5",
  "outcome": "**The prose in the Setup section is specific enough...**",
  "verified_by": "judgement",
  "verification_note": "no deterministic test can settle whether prose is specific enough"
}
```

- Permitted values: `test` (default, current behaviour), `observation` (proven in
  production via a telemetry binding), `judgement` (a human decides).
- BR-CT3 requires a covering assertion only for `verified_by: test`.
- **The report always states the count and lists them.** An exemption that does not appear
  in the output is indistinguishable from coverage, and the whole argument for this arm is
  that those two must never look alike.
- `verification_note` is required whenever the value is not `test`, so the exemption
  carries its reason at the point of use rather than in a commit message.

### The obvious risk, and the mitigation

An escape hatch is an invitation to mark inconvenient outcomes as unverifiable. Three
things hold against that: the reason is mandatory and reviewed like any other spec change;
the count is always reported, so the number is visible and can be trended; and — the real
defence — **groups A, B and C are resolved first**, so by the time the hatch exists there
are four outcomes using it and any fifth stands out.

If the hatch shipped first, it would be the cheapest way to clear every finding in this
document, and that is the argument for doing it last.

### 5.1 Approval is a condition of the hatch (added 2026-07-21)

The three defences above are all *visibility* defences — the reason is written down, the
count is reported, the population is small. None of them stops an outcome being exempted;
they only make it noticeable afterwards. The approved design adds the missing one:
**every non-`test` value requires Marc's explicit approval.** Author discretion is not
permitted, and a populated `verification_note` is not sufficient.

**It must be enforced by the engine, not by review habit.** A hatch whose only guard is
"someone will notice in review" is persuasion, and the whole architecture exists because
persuasion loses. The natural mechanism already exists and needs no new primitive:
`nsm-ratify` writes a `ratified` block carrying `by`, `on` and a content `sha`, and
BR-S19 blocks at Pass 1 when the sha no longer matches the node. So:

> An `expected_outcomes[]` entry declaring `verified_by` other than `test` requires its
> scene to carry a valid `ratified` block. Absent or stale ratification is a Pass 1 block.

This gets the property that matters for free: because the sha covers the node's content,
**editing the scene after approval invalidates the approval**. An author cannot get a
scene ratified and then quietly widen what the exemption covers. That is the same
tamper-evidence BR-S19 already provides for design sign-off, applied to the one field
whose abuse would be hardest to see.

Note this makes the hatch *more* expensive than leaving an outcome uncovered, which is the
correct incentive: the easy path should be fixing the spec, not exempting it.

---

## 6. Recommended sequence

| # | Work | Why this order |
|---|---|---|
| 1 | ~~Document `required_narrative_sections` in the generated authoring guide~~ **Done 2026-07-21** | A live gap for real authors; independent of every decision here. Turned up that nothing enforces these sections — see § 2, and the roadmap item it spawned |
| 2 | Re-author group B against the artifact | Improves the spec; makes ~11 outcomes checkable |
| 3 | Decide group C — re-author or move out of the active graph | A boundary question, and the boundary is already stated |
| 4 | Re-author group A's narrative scenes so they stop restating the validator | Removes duplication rather than teaching the tooling to double-count |
| 5 | **Then** schema change for `verified_by`, with BR-CT9 and its fixture | Last, so it is used by four outcomes rather than as a general amnesty |

Steps 1–4 need no schema change. Step 5 follows the standard sequence
(BUSINESS-RULES → self-model → schema → fixture → code) and needs a version bump.

**What this buys:** Layer 3 executes against the self-model for the first time, and the
number it reports is a claim about this product that a reader can check, rather than a
floor nobody can clear.
