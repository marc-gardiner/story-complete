# ADR 0006 — The ratification canonicalization is permanent

**Status:** permanent · **Enforced by:** BR-S19 (BR-CT6 pending) · **Shipped:** v0.5.0 (schema v1.12) · **Code:** `nsm/_canonical.py`

## Decision

`ratified: { by, on, sha }` records a human approval on a node. The `sha` is
sha256 over a canonical form fixed permanently: the JSON header parsed and
re-serialized deterministically (keys sorted recursively, 2-space indent,
non-ASCII unescaped) with **`ratified` and `status` excluded**, joined to the
body normalized only for CRLF→LF, per-line trailing whitespace, and trailing
newlines. No Unicode normalization — the bytes the human read are the bytes the
hash covers. Translated from Chronium's proven `node-hash.mjs`, with one
divergence: text before the header fence is hashed too (the engine's parser
accepts a preamble; ignoring it would let an edit land in front of a signed
header without rotting the signature).

`ratified` is **orthogonal to `status`**. An unsigned node is a fact, not a
defect; the only thing that blocks is a signature whose hash no longer matches
the node it sits on. "Nothing merges unless signed" is consuming-repo CI policy,
not an engine rule (the same split BR-T4 makes for telemetry coverage).

## Why

Changing the canonicalization later breaks every signature ever written, with a
failure that gives no hint why — so it is a design decision, not a detail of the
check. Excluding `status` keeps approval orthogonal to authoring completeness
(and keeps Chronium's campaign, where the status flip *is* the act of signing,
from self-invalidating). One implementation is shared by the signer
(`nsm-ratify`) and the checker (Pass 1), so record and check cannot drift.

## One correction, recorded (2026-07-22)

"Trailing newlines collapsed to exactly one" was implemented as a substitution
collapsing *one-or-more* to one — so a body with **none** had nothing to match
and stayed unterminated. `hash(body)` differed from `hash(body + "\n")`, while
`hash(body + "\n")` and `hash(body + "\n\n")` were already equal. A node signed
without a final newline reported BR-S19 stale the moment any end-of-file-fixer
hook, editor-on-save, or `git` normalisation added one: a signature invalidated
by a change that alters no content, which is precisely the distinction this
mechanism exists to make.

**The stated form did not change; the implementation now matches it.** That is
the only kind of change this ADR permits, and it is recorded here rather than
applied quietly, because "fixed permanently" is worth nothing if corrections
happen off the record. It was verified first, not argued: 952 hashable nodes in
this repo and every `.md` in Chronium were canonicalized both ways — **zero
hash changes, zero signatures affected**. The one-line fix is
`body.rstrip("\n") + "\n"`.

The window for this closes as soon as any repo signs a node whose file lacks a
final newline. Chronium's `tools/lib/node-hash.mjs:53` carries the identical
substitution and needs the same one-line change to stay byte-compatible with
this implementation; it has four such files today and none of them is signed.

## Second correction, recorded (2026-10-03)

The body was hashed as `text before the header fence` + `text after it`, the two
regions concatenated with nothing between them. The boundary was therefore not in
the hash: a line moved from above the header to below it produced the **identical**
`content_hash`, so a signed node's visible content could be rearranged across its own
fence and BR-S19 / BR-S21 reported the signature still valid. The module's own
rationale for hashing the preamble at all is that "an edit [must not] land in front of
a signed header without rotting the signature" — relocating content across the fence
is that edit (BUG-A14).

**The stated form did not change; the code now honours it.** A node with no preamble
— the fence at byte 0, which is every signed node in this repo and every node Chronium's
`tools/lib/node-hash.mjs` can hash, since it anchors the fence at byte 0 — hashes
**exactly as before**. Only a node with text before its fence moves: that text is now
hashed under a `PREAMBLE <length>` marker, length-prefixed so no body text can imitate
the boundary.

Verified first, not argued: across every `.md` in this repo with a parseable header
(1,053), **16 hashes change and 1,037 do not**. The 16 are the 11 documents that open
with prose before an example fence (not nodes, never signed) and 5 `story-complete`
rule nodes that begin with a byte-order mark (unsigned). **Zero signatures are
affected**, and `tests/test_canonical.py` pins the no-preamble hash so it cannot move
by accident. Chronium's corpus is not readable from here; because its hasher cannot
produce a preamble, no Chronium node it signed can have one, so its signatures are
unaffected too. Re-enabling ratification (BR-S19, disabled 2026-09-24) no longer has
this defect as a precondition.

## Third correction, recorded (2026-11-03)

The stated rule is "trailing whitespace stripped per line". The code stripped it with
`[ 	]+
`, which only sees a line that *ends in a newline*, and normalised the final
newline afterwards. So a body whose last line was `text   ` with no newline kept its
spaces; add the newline (an editor on save, an end-of-file fixer, git) and they were
stripped, and the hash changed. That is BUG-14's false-stale -- a signature invalidated
by a change that alters no content -- surviving in one corner (BUG-D10). Trailing
whitespace is now stripped from every line, the last one included, in both regions.

**The stated form did not change; the code now honours it.** Verified first: across
every `.md` in this repo with a parseable header (1,731), **0 hashes change**, so zero
signatures and zero `sealed` eval_results are affected. `tests/test_bughunt_repro_2026_11_03.py`
pins the corrected case.

## Known limit

The hash is a convention, not cryptography — an agent told to sign nodes will
sign them. It catches content edited after approval, the real and recurring
failure; git authorship remains the audit trail for who was involved.

## One fingerprint, two consumers

BR-CT6 (Continuity staleness) is the same primitive at outcome-block scope:
`outcome_block_hash` covers `expected_outcomes` + `world_change` +
`pass_threshold`, read from the header and key-sorted by the same
`_stable_json` the node hash uses. Defined beside `content_hash` so no
eval-writer invents a second scheme. **Not yet load-bearing** — it becomes as
permanent as the node hash the moment the first `eval_result` embeds one,
never after.

**Re-pointed 2026-07-18, before the eval-writer, and never again.** The scope
was originally `world_change` + `pass_threshold` + the `## Expected Outcomes`
*prose section*, written when prose was the only place outcomes existed. Schema
v1.13 moved the machine-readable outcomes into the `expected_outcomes[]` header
array, and that array — not the prose — is what Layer 3 matches against. A
fingerprint that hashes the human mirror while the checker reads the contract is
a fingerprint pointed at the wrong object; it would report stale on a typo fix
and silent on an outcome whose `assertion_expression` changed underneath it.

**Prose is out of the hash on purpose.** The two are meant to mirror each other,
and where they drift the header is authoritative for conformance. Hashing the
prose too would mean every cosmetic edit — a reworded bullet, a fixed typo —
invalidates every conformance claim on that scene. A staleness signal that fires
on cosmetic edits is one authors learn to ignore, which is the erosion BR-G14
names. The cost is real and accepted: on a prose-only scene, editing the
outcomes prose no longer invalidates the eval. Such a scene has no stable
outcome IDs, so Layer 3 cannot run on it and its conformance state is already
*unknown* — there is no claim there to invalidate.

**The whole `expected_outcomes[]` array is hashed, not a chosen subset.** The
scope freezes permanently, and the two errors are not symmetric: hashing too
much causes a false *stale* (an unnecessary re-run), hashing too little causes a
false *valid* (a conformance claim that is silently wrong about the current
spec). Under permanence, prefer the conservative error — and prefer a rule that
can be stated in one sentence, because a rule nobody can restate is one that
gets re-derived differently later.
