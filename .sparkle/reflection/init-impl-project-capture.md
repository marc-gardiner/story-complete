# Capture: init-impl-project

**Written by**: /sparkle:verify, 2026-11-13
**Verify**: entry-point — PASS, report `.sparkle/e2e/e2e-init-impl-project.md`

## Numbers
- Phases built: 1; gates approved: 1/1
- Verifier: 125/125 tests passing, summed over phases
- Mutation: 29/35 killed; 6 survivor(s)
- Adversarial tests kept: 9
- Rule violations fixed in-loop: 0
- Guard & Recovery Log: no entries (the commit guard passed every phase first try)
- Fix loops: 2 iteration log(s), 2 with a fix applied
- Models: claude-opus-5-5, claude-sonnet-5-5, claude-haiku-5-5
- Tokens used: 61025921 (uncached input 779, cache read 58931002, cache write 1705759, output 388381)
- Peak context: 367091
- Scout estimate: 150000 (peak context 2.45x the estimate)
- Scout measured: 132208
- Tokens source: sessions 6a38e257-9b41-4ed3-b1db-6867898bf48a (this session: 6a38e257-9b41-4ed3-b1db-6867898bf48a); not found: none. Counts the sessions in this clone that dispatched an agent for this task, plus this session up to now. Another clone's sessions are not counted, and a session that also worked on another task counts in full here.

## Questions

### Sparkle Corrections
None — the Guard & Recovery Log has no entries; the commit guard passed the phase first try.

### Extractable Learnings
- **[data-validation]** (tools/): Accept a user-given universe or folder name only when it equals the name of a direct child of the root (`name in {p.name for p in root.iterdir() if p.is_dir()}`); never by joining it onto the root and calling `is_dir()`, which lets `""`, `"."`, `"a/.."` and, on Windows, a trailing space or dot through. [iter-log tdd-init-impl-project-phase-1-iter-1] [iter-log tdd-init-impl-project-phase-1-iter-2]

- **[conventions]** (pull requests): A PR title uses this project's commit conventions and vocabulary: Conventional Commits `type(scope): summary`, with `type` from the project's list (feat, fix, docs, test, refactor, risk, chore), `scope` and subject pattern taken from what the project already uses (CLAUDE.md § Git Commit Conventions and `git log --format=%s` on main, not only PR titles: a new tool is `feat(tools): add <tool> — <what it does>`), and the summary in the domain's canonical terms (`nsm/meta.domain-vocabulary.yaml`); never a coined scope or a workflow's own label. [Marc's review of PR #198 and #199, 2026-11-13]

### Technical Debt & Future Work
- **An OSError after the up-front checks is not caught** — a read-only or full output disk prints a Python traceback and can leave `story-spec/` with one new file and one stale one, so an implementation session reads a mixed export without knowing it. [standards run 4, Major, fault-tolerance]
- **`CLAUDE.md` presence is checked with `exists()`, not `is_file()`** — a folder named `CLAUDE.md` in the project counts as "exists, left unchanged", so the project gets no template and the message says it is fine. [mutant tools/init_impl_project.py:79]
