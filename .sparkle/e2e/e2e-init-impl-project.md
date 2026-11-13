# E2E Report: init-impl-project — one command starts an implementation project

**Journey**: n/a
**Run Date**: 2026-11-13T20:45:00Z
**Run ID**: ep-20261113
**Mode**: entry-point
**Task**: init-impl-project
**Feature**: init-impl-project
**Sections Run**: n/a
**Environment**: `python tools/init_impl_project.py --universe <name> --output <dir>` from the worktree root (the task's own invocation, documented in docs/SETUP.md; not recorded in profile.md ### Run)
**Accessibility target**: n/a
**E2E Agent Version**: 24.0.0
**Result**: PASS

**Counts**: Blocker=0  Major=0  Minor=1
**Criteria exercised**: 8 of 14 (not run: 0)
**Confidence Distribution**: high=0  medium=0  low=1

**Artifacts**: none (entry-point mode)

---

## Summary

The real command was run for the 8 acceptance criteria a user can see from outside: `--help` and the two missing-flag cases, a fresh project, an existing `CLAUDE.md`, a re-run over a stale export, an output folder with unrelated files, an unknown universe (new and existing empty output, plus the two fixed names `""` and `"three-pigs "`), and an unresolvable universe root. All matched their Then. The six left out (AC-VERIFY-2 to 7) are reviewer reads of docs and the diff, or the suite runs, which ran before this step: full suite 949/949 pytest, 133/133 fixtures, all universes exit 0, `guide --check` and `build_plugin.py --check` current. One Minor, low confidence: the engine's root-error message shows its em dash as `�` when stderr is redirected to a file on Windows. Latency: `latency: skipped — latency is off in quality.md`.

---

## Findings

### Blocker (0)

### Major (0)

### Minor (1)

#### E2E-MIN-01 — Root-error message shows a garbled em dash when stderr is redirected on Windows
- **Severity**: Minor
- **Confidence**: low
- **Section**: errors
- **Step(s)**: `cd <tmp repo with .story-complete.toml universes_root = "does-not-exist">; python <worktree>/tools/init_impl_project.py --universe three-pigs --output <tmp>/err2 2> err2.stderr` → exit 2
- **Persona**: spec author
- **Class**: functional
- **What happened**: stderr read `Error: ...\.story-complete.toml: universes_root 'does-not-exist' does not exist (...). Refusing to fall back to a default � a run that validates nothing must not report success.`
- **Expected**: AC-ERROR-2: exit 2, stderr starts `Error: ` and names `universes_root`, no traceback, no output folder. All of that holds.
- **Observed**: the message text is the engine's (`UniverseRootError`); its em dash is written in the Windows locale encoding when stderr is a file, so it reads as `�`. A console shows it correctly. Could be the setup (Git Bash redirect) rather than the tool, hence low confidence.
- **Repro**:
  1. Make a folder with `.story-complete.toml` holding `universes_root = "does-not-exist"`.
  2. From it, run the tool with stderr redirected to a file and open the file as UTF-8.
- **Evidence**: exit=2; `grep -c Traceback` = 0; output folder absent.
- **Suggested fix**: none needed in this task; the message comes from `nsm/_root.py`. An ASCII hyphen there would avoid it.

---

## Journey Coverage

### Section: entry-point
- [✓] AC-ENTRY-1: `--help` exit 0, names `--universe` and `--output`; `--output <tmp>/e1` alone → exit 2 with argparse usage, `e1` not created; `--universe three-pigs` alone → exit 2 with usage — PASS
- [✓] AC-HAPPY-1: `--universe three-pigs --output <tmp>/impl` → exit 0; stdout `three-pigs: context exported -> …\story-spec\context.md (5.7 KB)`, `three-pigs: 17 nodes, 91 edges -> …\story-spec\universe.json (166.2 KB) [JSON valid]`, `CLAUDE.md written -> …\CLAUDE.md`, in that order; both files non-empty; `cmp templates/CLAUDE.md <tmp>/impl/CLAUDE.md` identical — PASS
- [✓] AC-HAPPY-2: `<tmp>/impl2/CLAUDE.md` = `# my project` → exit 0; `CLAUDE.md exists, left unchanged`; content and mtime unchanged; both story-spec files written — PASS
- [✓] AC-HAPPY-3: both story-spec files overwritten with `STALE-SENTINEL`, re-run → exit 0; sentinel count 0 in both; `context.md` starts `# NSM Authoring Context — three-pigs`; `universe.json` parses; `CLAUDE.md exists, left unchanged` — PASS
- [✓] AC-HAPPY-4 (SHOULD): `<tmp>/impl3/src/app.py` present → exit 0; md5 unchanged; only `CLAUDE.md`, `story-spec/context.md`, `story-spec/universe.json` added — PASS
- [✓] AC-ERROR-1: `--universe no-such-universe` → exit 1, `Error: universe directory not found: …\universes\no-such-universe`, new output not created; existing empty output stays empty. Also `--universe ""` → exit 1, not created; `--universe "three-pigs "` → exit 1, not created — PASS
- [✓] AC-ERROR-2: cwd in a repo whose `.story-complete.toml` declares `universes_root = "does-not-exist"` → exit 2; stderr starts `Error: ` and names `universes_root`; no `Traceback`; output folder absent — PASS (Minor E2E-MIN-01 on the message's dash)
- [✓] AC-VERIFY-1: node `id` set of `story-spec/universe.json` equals the engine CLI's own `python tools/serialize.py --universe three-pigs` output (17 nodes); 91 edges; 5 of 5 scenes carry `expected_outcomes` in `sections`; `context.md` has `## 1. Character State Continuity`, `## 2. Satisfiable World State`, `## 3. Graph Gaps`, `## 4. Schema Quick Reference` — PASS

Left out (not visible from outside a run): AC-VERIFY-2, 3, 4 (doc content a reviewer reads), AC-VERIFY-5 (self-model nodes; validated by the full suite), AC-VERIFY-6 (the suite runs, done above), AC-VERIFY-7 (the diff).

---

## UX Pattern Conformance

n/a (entry-point mode)

---

## Core Web Vitals

n/a (entry-point mode)

---

## Next Action

E2E PASS.

Recommended next step:
```
/sparkle:close init-impl-project
```
