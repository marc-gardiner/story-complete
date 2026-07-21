```json
{
  "id": "scene.node-renamed",
  "type": "scene",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "primary_character": "character.spec-author",
  "location": "location.authoring-environment",
  "object": "object.graph-writer",
  "scene_type": "standard",
  "coverage_role": ["happy-path", "adversarial"],
  "pass_threshold": 1.0,
  "prominence": "moderate",
  "preconditions": [
    "the node to be renamed exists and its header parses"
  ],
  "character_state": {
    "emotional": "resigned",
    "expectation": "The name is wrong and everyone knows it, but fixing it means opening every file that mentions it and hoping the search was complete",
    "fear": "Missing one reference, discovering it as a Pass 2 failure an hour later, in a node they had already finished thinking about"
  },
  "character_state_after": {
    "emotional": "relieved",
    "shift": "Renaming stopped being a decision about whether it is worth the risk, and became a decision about what the node should be called"
  },
  "world_change": [
    {
      "id": "references-repointed",
      "description": "The node's file, its id field, and every reference to it across the universe name the new id; the graph carries no edge and no header field naming the old one"
    },
    {
      "id": "rename-verified",
      "description": "Completeness has been confirmed by re-reading the universe from disk after the write, rather than inferred from the operation having completed"
    },
    {
      "id": "signatures-reported",
      "description": "Every ratified signature the rename invalidated is named in the result and left broken, so Pass 1 blocks until a human renews it"
    }
  ],
  "expected_outcomes": [
    {
      "id": "scene.node-renamed/o1",
      "outcome": "**Every reference is re-pointed, including those the edge model does not carry** — `applies_to` on a rule, `assertions[].subject` on a universe, and header-level `depends_on` are rewritten alongside the connection edges."
    },
    {
      "id": "scene.node-renamed/o2",
      "outcome": "**An invalid rename writes nothing** — an unknown id, an id already taken, a changed type prefix, or a name that is not kebab-case fails before any byte is written, and every file is byte-identical afterwards."
    },
    {
      "id": "scene.node-renamed/o3",
      "outcome": "**The diff shows only the references** — no header reformatting and no line-ending normalisation; a rename and a rename back leave the universe byte-for-byte as it was."
    },
    {
      "id": "scene.node-renamed/o4",
      "outcome": "**No approval is forged** — invalidated ratification signatures are reported by name and left broken rather than renewed."
    },
    {
      "id": "scene.node-renamed/o5",
      "outcome": "**A write that fails partway is rolled back** — a disk error mid-operation restores every file it had written."
    }
  ],
  "connections": {
    "rules_in_effect": ["rule.schema-conformance"]
  },
  "tags": ["story-complete", "product-governance"]
}
```

# Scene: The Node Is Renamed

## Setup

{{character.name}} is looking at a node whose name no longer fits. `object.job-matching` became the thing that ranks results, not the thing that matches them, three design conversations ago. Everyone on the team calls it the matcher. The spec calls it the matching.

Renaming it means changing the file name, the `id` field, and every reference to it — and {{character.name}} does not know how many of those there are. A search says fourteen files, but a search finds text, not references, and the ones in `applies_to` on a rule node look the same as the ones in prose that should be left alone.

The universe is `universes/career-compass`. Fifteen references across fourteen nodes, six prose mentions, and no way to tell which are which by eye.

## The Interaction

{{character.name}} runs `nsm-rename object.job-matching object.job-matcher --dry-run`.

The plan comes back before anything is written: the file rename, fifteen references in fourteen named nodes with a count each, and — separately, under its own heading — six prose mentions that will **not** be rewritten. Two of the fifteen are `applies_to` entries on rule nodes, which is exactly the kind {{character.name}} would have missed, because rules do not feel like they reference objects.

Nothing about the plan is surprising, so {{character.name}} runs it again without `--dry-run`. The operation applies the writes, then re-reads the universe from disk and confirms that no node and no edge still names the old ID.

The diff is thirty lines across fifteen files: one changed line per reference, plus the file rename. The rename did not reformat a single header it touched.

## Expected Outcomes

- **Every reference is re-pointed, including those the edge model does not carry** — `applies_to` on a rule, `assertions[].subject` on a universe, and header-level `depends_on` are rewritten alongside the connection edges.
- **An invalid rename writes nothing** — an unknown id, an id already taken, a changed type prefix, or a name that is not kebab-case fails before any byte is written, and every file is byte-identical afterwards.
- **The diff shows only the references** — no header reformatting and no line-ending normalisation; a rename and a rename back leave the universe byte-for-byte as it was.
- **No approval is forged** — invalidated ratification signatures are reported by name and left broken rather than renewed.
- **A write that fails partway is rolled back** — a disk error mid-operation restores every file it had written.

## When It Goes Wrong

**The obvious implementation, which was tried and rejected.** Asking the graph who points at the node misses every reference the edge model does not carry. In the self-model alone that is twenty-five references across `applies_to`, `assertions[].subject`, `assertions[].subjects[]`, `assertions[].target` and `depends_on`. A rename built that way leaves dangling references — the failure it exists to prevent, reintroduced by the automation, and now with the author's confidence behind it.

**The second implementation, also rejected.** Re-serializing the header with `json.dumps(indent=2)` produces correct content and expands every compact inline array. One rename in career-compass reformatted fifteen headers, turning a thirty-line diff into a few hundred lines of churn. The content is right and the change is unreviewable, which for a product whose durable form is a reviewable text diff is a worse failure than being slightly harder to write.

**A rename onto an existing ID** is refused rather than merged. Two nodes becoming one is a modelling decision.

**A rename that changes the type prefix** — `scene.one` to `object.one` — is refused. The prefix is what Pass 1 infers the type from, and the filename must agree with it.

**An unreadable node that mentions the ID** refuses the whole rename. A file whose header will not parse cannot be rewritten, and completing the rename around it would create the stale reference the operation is meant to prevent.

**A disk error partway through** rolls back every file already written. A half-applied rename is worse than a refused one: it is a universe where some references point at a node that no longer exists, and nothing announces it until the next validation run.
