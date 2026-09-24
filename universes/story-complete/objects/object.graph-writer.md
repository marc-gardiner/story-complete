```json
{
  "id": "object.graph-writer",
  "type": "object",
  "version": "1.0",
  "status": "active",
  "owned_by": "story-complete-team",
  "outcomes": {
    "rename-complete": "a node's id, its filename, and every reference to it across the universe have been re-pointed as one operation, leaving no dangling reference",
    "rename-refused": "an invalid rename fails before any byte is written, and the universe is exactly as it was",
    "rename-verified": "the completeness of a rename is confirmed by re-reading from disk, not assumed from the operation having run",
    "approval-not-forged": "ratification signatures the rename invalidates are reported by name and never renewed on the author's behalf",
    "diff-stays-reviewable": "a rename changes the reference lines and nothing else — no header reformatting, no line-ending normalisation",
    "derived-ids-follow": "outcome ids of the form {scene-id}/o{n} are re-pointed with the node they belong to, so the join key every conformance capability reads follows the rename"
  },
  "exposes": ["rename-complete", "rename-refused", "approval-not-forged"],
  "depends_on": ["object.universe-graph"],
  "tags": ["story-complete", "product-governance"],
  "connections": {
    "scenes": ["scene.node-renamed"],
    "depends_on": ["object.universe-graph"],
    "rules": ["rule.schema-conformance"]
  }
}
```

# Object: The Graph Writer

## What This Does

The graph writer is `nsm-rename` — the fifth console entrypoint, and the first that changes the **shape** of the graph rather than recording a fact about a node. `nsm-ratify` writes an approval; the eval-writer writes a run record. This re-points references.

`nsm-rename <old-id> <new-id>` renames a node's file, its `id` field, and every reference to it across the universe, as one operation. `--dry-run` prints the plan and writes nothing. The same operation is exposed as the `rename_node` MCP tool, which defaults to `dry_run=True` — a write tool whose default is to write is one accidental call away from a change nobody asked for.

It exists because renaming was the one structural edit with no answer. An author changing a node's ID had to find every referencing file by hand, and the reward for missing one was a Pass 2 failure pointing at a node they had already finished thinking about. The edits are mechanical and the set is knowable, which is the definition of work a tool should do.

**It walks headers, not edges.** The obvious implementation asks the graph who points at the node. It would be wrong: `applies_to` on a rule, `assertions[].subject` on a universe, and header-level `depends_on` all hold node IDs and produce no edge. An edge-driven rename would leave those dangling — the failure being automated away, reintroduced by the automation. So the rewrite is a structural walk of the header: every string equal to the old ID, wherever it sits, becomes the new one. Exhaustive by construction, and still correct when a future schema adds an ID-bearing field the edge model does not carry.

**The write is surgical, not a re-serialization.** The header text is edited in place rather than re-emitted from parsed JSON. Re-emitting expands compact inline arrays, so a single rename reformatted the header of every referencing file — fifteen of them in career-compass, almost entirely churn. A spec change being a reviewable diff is why the markdown files are the durable form at all; a write that spends that to save itself work is a bad trade. Two independent implementations of the same intent run on every file — the structural walk decides what the header must become, the textual edit performs it — and a disagreement between them refuses the rename rather than guessing.

## What It Does Not Do

**It does not own every write, and does not claim to.** A hand edit in an editor, a find-and-replace, and above all a merge resolution all reach the repository without passing any API. Two branches can each hold a valid graph and merge into one with a dangling reference, with no write path violated. That is why the validator remains the gate and why this is a *preferred* path rather than an exclusive one. What a graph-mediated write buys is that the edits it performs are complete, so a class of error stops being introduced rather than merely being caught.

**It does not re-sign.** A rename changes node content, which invalidates any `ratified` signature on the renamed node and on every node that referenced it. The invalidated signatures are reported by name and left broken. Renewing on the author's behalf would record an approval nobody gave. (Since ratification was disabled on 2026-09-24, Pass 1 no longer blocks on a broken signature, so the report is information rather than a gate; the rule against forging an approval stands either way.)

**It does not rewrite prose.** A node ID in prose is documentation, and blind replacement through free text is how a rename corrupts a sentence. Occurrences are counted and reported for the author to review.

**Derived identifiers follow the node.** An outcome id is `{scene-id}/o{n}` — derived from the node id rather than a reference to it, and the join key every downstream conformance capability reads. Whole-string replacement alone left them carrying the old prefix, and Pass 1 blocked on it. The `{old-id}/` prefix is re-pointed wherever it appears. This was found by renaming a real scene rather than a synthetic one: a derived identifier looks like ordinary data until the rule that derives it fires.

**It does not merge nodes.** Renaming onto an existing ID is refused. Two nodes becoming one is a modelling decision, not a mechanical edit.

**It does not change a node's type.** The new ID must carry the same type prefix, because the prefix is what Pass 1 infers the type from and the filename must agree with it.

## What It Depends On

The graph writer depends on `object.universe-graph` for verification: after applying a rename it rebuilds the graph from disk and confirms no edge and no header field still names the old ID. The operation is exhaustive by construction, so this should always pass — it runs anyway, because "should always" is the reasoning that put a live bug in the corpus, and a write operation that cannot check its own result is asking to be trusted.

## Connections

`object.graph-writer` is exercised by `scene.node-renamed`. It depends on `object.universe-graph` and is governed by `rule.schema-conformance` — a renamed ID must be one Pass 1 would accept.
