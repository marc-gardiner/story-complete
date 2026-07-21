# Cowork Authoring Surface — Implementation Plan

**Date:** 2026-07-21
**Scope:** Priority 6 / Goal #17 — packaging Story Complete as a Claude plugin so a product
manager can author and validate a universe from Cowork, and deciding the validation tier
that surface runs against.
**Spec:** `universes/story-complete/` — `object.obsidian-plugin` (to deprecate),
`object.cowork-authoring-surface` (to author), `scene.spec-validated-in-obsidian`.
**Promotes:** BR-G18 (new — GAP until its fixture exists).
**Depends on:** `tools/mcp_server.py` (Phase 3, complete), `templates/cowork-project-instructions.md`,
`docs/VERSIONING.md` (the plugin version tracks the engine release).

---

## 0. What is verified, and what is still a question

Everything in this section was checked against Anthropic's own documentation on
2026-07-21, not inferred. The prior plan (ROADMAP Goal #10, 2026-07-10) was written
against assumptions that no longer hold, and two of them were load-bearing.

### 0.1 Verified — which plugin components survive Cowork

| Component | Path in plugin | Cowork |
|---|---|---|
| Skills | `skills/<name>/SKILL.md` | ✅ |
| Slash commands | `commands/` | ✅ |
| MCP servers | `.mcp.json` | ✅ — passed to the CLI via `--mcp-config` |
| Hooks | `hooks/hooks.json` | ❌ **silently skipped** |

Manifest: `.claude-plugin/plugin.json`. Marketplace repo: `marketplace.json`. Both are
checkable with `claude plugin validate`, which is what CI should call.

**The hook exclusion is a mechanism, not a mystery.** The Cowork VM spawns the Claude CLI
with `--setting-sources user`. Plugin hooks are discovered during settings resolution at
*plugin* scope, so that flag drops them before discovery. No error is logged
(`anthropics/claude-code#27398`, closed as duplicate; `#63360` and `#47993` track the
general case).

**This is BR-G12 arriving from outside the engine.** A team that shipped a validation hook
in its plugin would believe every Cowork edit was checked, and none would be — a green run
that validated nothing, which the catalogue already calls worse than a red one. So:

> **No hook ships in this plugin on the assumption that it enforces.** The PR gate is the
> enforcement tier for Cowork-authored changes. If a hook ever ships, it ships with a
> positive check that it actually fired.

### 0.2 Verified — the two session modes are different products

| | Local session | Remote session |
|---|---|---|
| Agent loop | On device | Anthropic infrastructure |
| Connected folder | Direct read/write | Files stay on device, **processed on Anthropic's servers** when accessed |
| Local MCP (`claude_desktop_config.json`) | Supported | **Does not run** |
| Sandbox network | Org egress settings | **None by default** |

Consequences: a plugin-bundled `.mcp.json` is the portable route (it works in both modes,
where a hand-registered local MCP server does not); an org admin can disable local MCP
fleet-wide via `isLocalDevMcpEnabled`; and plugin support in Cowork is **beta with plugins
saved locally per machine**, so a pilot may distribute per person rather than by admin push.

### 0.3 Still a question — and not ours to answer

Which session mode the pilot team uses, and whether `isLocalDevMcpEnabled` is on. That
decides between Options A/B/C in Goal #17. It is a question for the pilot org, and the
pilot is itself gated on the prior-inventions exclusion. **Nothing in this plan waits on
it** — every item below is true in all three branches. Supabase and Fly.io stay
unprovisioned until it is answered.

---

## 1. Prerequisite — the MCP server has no entry point

`.mcp.json` declares a command. Today the only way to start the server is
`python /absolute/path/to/tools/mcp_server.py`, and an absolute path is machine-specific —
unusable in a plugin distributed to other people.

`pyproject.toml` ships four console entry points (`nsm-validate`, `nsm-context`,
`nsm-serialize`, `nsm-ratify`). The MCP server is not among them, and
`tools/mcp_server.py` has **no `main()`** — its startup logic lives in an
`if __name__ == "__main__":` block.

**Work:** extract that block into `main()` and add the fifth entry point,
`nsm-mcp = "tools.mcp_server:main"`. `tests/test_packaging.py` already asserts that every
entry point named in `pyproject.toml` resolves, so it will fail until the function exists —
the test is the gate, no new one is needed.

`.mcp.json` then reads:

```json
{ "mcpServers": { "story-complete": { "command": "nsm-mcp" } } }
```

Per `docs/VERSIONING.md` this is a MINOR release: a fifth console entry point, additive,
no existing behaviour changed.

---

## 2. The plugin

```
plugin/
├── .claude-plugin/
│   └── plugin.json                      ← name, version (tracks the engine release)
├── skills/
│   └── story-complete-authoring/
│       └── SKILL.md                     ← generated; see § 3
└── .mcp.json                            ← nsm-mcp
```

No `hooks/` directory. Its absence is the decision in § 0.1, and it is worth a comment in
the manifest so the next reader does not "fix" it.

The skill body is the existing `templates/cowork-project-instructions.md` — that content is
already right, already PM-facing, already prose-first. What changes is delivery: installed
once and present in every project, rather than pasted into each project's instructions by
someone who has to remember it exists.

---

## 3. BR-G18 — the skill and the template must not drift

Two copies of the PM authoring instructions is the same defect BR-G10 catches for the
generated authoring guide: a stale copy tells an author something false with authority.

The template cannot simply be deleted in favour of the skill. Cowork plugin support is
beta and per-machine (§ 0.2), so the paste path stays available for anyone who cannot
install a plugin yet. Two copies are therefore *required for now* — which is precisely the
condition a drift rule exists for.

**Work:** `tools/build_plugin.py` assembles `plugin/` from its sources — the template body
becomes `SKILL.md` with frontmatter prepended and the "paste this into project
instructions" preamble dropped (it is false once the thing is a plugin), and the manifest
version is read from the engine version rather than hand-typed. `--check` regenerates and
diffs, exactly as `nsm_context.py guide --check` does.

**BR-G18:** *the built plugin must be current with its sources.* Fixture
`tests/test_plugin_build.py`. Catalogue it in `docs/BUSINESS-RULES.md` Category "Governance"
as GAP until that test lands — BR-G17 is the highest ID in use, so BR-G18 is next and free.

**BR-G18 is expected to retire.** When org-wide plugin distribution ships, the template's
reason to exist goes away, the second copy goes with it, and a rule guarding a duplication
that no longer exists should be removed rather than maintained.

---

## 4. Self-model — the Obsidian node is the Cowork node

`universes/story-complete/objects/object.obsidian-plugin.md` is `status: active` and
declares four outcomes for a capability the roadmap retired ("users have authoring tools;
building another one is the wrong bet"). Its scene, `scene.spec-validated-in-obsidian`, is
live in the graph and appears in the Continuity plan's uncovered list. The self-model is
asserting an active capability that was killed — the drift the required sequence exists to
catch, found in the self-model rather than in code, for the second time this month.

This is not a coincidence to work around. The Obsidian plugin was specced as *the surface
that closes the gap between authoring and validation for a non-terminal user*. That role is
real and still unfilled; only the vehicle changed. So:

**Work:**
1. `object.obsidian-plugin` → `status: deprecated` (the schema's `status` enum is
   `[stub, draft, active, deprecated]` — there is no `retired`).
2. Author `object.cowork-authoring-surface`, carrying forward the two outcomes that
   survive the change of vehicle (`validation-displayed`, `template-inserted` in their
   Cowork form) and dropping the two that were Obsidian-specific (`graph-rendered`,
   `ai-assist-invoked`).
3. Decide the fate of `scene.spec-validated-in-obsidian` — rewrite against the new object,
   or deprecate alongside. **Verify what Pass 3 does with an active scene pointing at a
   deprecated object before choosing**; the behaviour is not currently known to this plan
   and should not be guessed.
4. `python nsm/validate.py --universe story-complete` before and after, per CLAUDE.md.

---

## 5. Option B viability test — an afternoon that deletes a branch

Can a **remote** Cowork session install the engine wheel with no network by default? The
2026-07-10 plan assumed yes and made "prototype sandbox-local first" the recommended path.
If the answer is no, Option B is gone and the option space collapses to A (local sessions)
and C (hosted).

This is cheap and it is worth doing before any connector work: one remote session, one
`pip install` of the published wheel, record the result. A negative result is as valuable
as a positive one — it removes a third of the decision space at no cost.

---

## 6. PM write-back — currently undefined

A PM authoring into a connected folder produces file changes. Nothing states how those
become a branch and a PR. `templates/cowork-project-instructions.md` never mentions version
control, and the repo's own workflow forbids committing to main.

This is distinct from the `eval_result` bot write-back in Goal #15 (that is CI committing
machine output; this is a human committing authored intent). Options to work through when
this step is reached: a slash command in the plugin (`/story-complete:propose`) wrapping
branch-commit-push-PR; the GitHub connector; or the PM working in a clone that an engineer
opens the PR from. Not decided here — flagged so it is not discovered at the workshop.

---

## 7. Open decisions

1. **Licensing boundary.** The plugin bundles the MCP server, which is *engine* — PolyForm
   Internal Use, not Apache-2.0. Distributing the plugin distributes the engine, so the
   marketplace repo inherits the engine's terms and cannot be a public marketplace without
   a licence decision. `docs/LICENSING.md` needs a line saying so. **This must be settled
   before the plugin is published anywhere, not after.**
2. **Where the marketplace lives.** This repo as its own marketplace (simplest, one plugin)
   versus a separate published repo (cleaner licence boundary, per Goal #10's note on the
   Action's distribution repo). Bears on decision 1.
3. **Findings translation.** The skill instructs the model to render validator output in
   plain language — persuasion again, in the one place a PM actually reads. Candidate: a
   `--format pm` rendering by deterministic template, the same shape `--format agent`
   already has. Decide whether that earns a flag or whether the instruction is honest
   enough here.

---

## 8. Sequence

Each step follows the docs-first ordering: BUSINESS-RULES → self-model → schema → fixture → code.

| # | Work | Promotes | Notes |
|---|---|---|---|
| 1 | ~~`nsm-mcp` entry point + `main()`~~ **SHIPPED** (PR #154) | — | § 1; nothing can be packaged until a command exists |
| 2 | ~~BR-G18 catalogued as GAP~~ **SHIPPED** (PR #155) | — | § 3; the rule exists before the code |
| 3 | ~~Self-model: deprecate Obsidian, author `object.cowork-authoring-surface`~~ **SHIPPED** (PR #156) | — | § 4; the capability is specced before it is built |
| 4 | ~~`tools/build_plugin.py` + `--check`~~ **SHIPPED** (PR #157) | — | § 3; the plugin is built, never hand-maintained |
| 5 | ~~`tests/test_plugin_build.py`~~ **SHIPPED** (PR #158) | **BR-G18 → ACTIVE** | § 3; fixture before the rule counts |
| 6 | ~~Plugin validated with `claude plugin validate` in CI~~ **SHIPPED** (PR #159) | — | § 2 |
| 7 | Option B viability test | — | § 5; independent of 1–6, can run any time |
| 8 | Option A prototyped in a real Cowork session | — | § 2; the first honest end-to-end |
| 9 | Licence + marketplace decision | — | § 7; **blocks publication, not development** |
| 10 | PM write-back | — | § 6; needs 8 to know what the PM actually experiences |

**Steps 1–6 shipped 2026-07-21** — the buildable core, which depended on nothing external.
Step 7 is a fact-find that can run any time. Steps 8 and 10 need a live Cowork session;
step 9 needs a decision.

Step 3 landed differently from how it was written here, in one way worth recording: the
plan said "decide the fate of `scene.spec-validated-in-obsidian`" and expected the answer to
be a judgement call. It was decided by the engine instead — `every_object_has_scene` blocks
and does not skip deprecated nodes, so the scene *had* to stay for the deprecated object to
remain legal. The plan also anticipated typed preconditions on the new scenes; those cannot
cross a story boundary, so both scenes use the prose form via the story's
`entry_conditions`. Both limits are logged in ROADMAP Goal #17.

---

## 9. Tests

- `tests/test_packaging.py` — already asserts every declared entry point resolves; covers step 1 with no new test
- `tests/test_plugin_build.py` — BR-G18: regenerate the plugin, diff against the committed copy
- `python nsm/validate.py --universe story-complete` — before and after step 3
- `python nsm/validate.py --test` — the full fixture corpus, per the Pre-PR Gate
- `python -m pytest tests/ -q` — carries the drift checks (BR-G10, BR-G11, BR-G12, and now BR-G18)
