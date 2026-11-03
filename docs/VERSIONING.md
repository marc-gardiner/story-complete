# Engine Versioning and Release Policy

The engine is a Python package. Spec repositories install it from a pinned git tag. This document is the contract between an engine release and the repositories that depend on it.

---

## Why pinning is mandatory

The validator's behaviour is tied to the schema version. If an author's machine runs one engine version and CI runs another, a node can validate clean locally and fail at the merge gate — and there is no way to tell which run is telling the truth. A pinned tag means the local hook, the pre-commit hook, and the CI runner execute byte-identical logic.

Spec repos pin. CI installs the same pin. There is no floating install anywhere in the pipeline.

```
pip install "story-complete @ git+https://github.com/marc-gardiner/story-complete@v0.2.0"
```

## Releases are wheels, not tags

Every release builds a wheel and attaches it to the GitHub Release (`.github/workflows/release.yml`). CI installs that artifact; the merge-gate action downloads it rather than installing from git.

Two reasons, and the second is the important one.

Installing from git makes pip clone and *build* the package on every run, and pip does not cache VCS builds. A wheel installs in place, with no build step.

More significantly: **a git tag is mutable.** If a tag is ever moved — by accident, or by a force-push during a release fix — every runner silently installs different validator logic under a name that promises it has not changed. That destroys the guarantee this entire policy exists to provide. A release asset is immutable: the release workflow uploads without `--clobber`, so a re-run against a moved tag fails rather than overwriting the wheel every pinned repo installs. The release workflow additionally refuses to publish when the tag and the `pyproject.toml` version disagree, because a wheel published under a tag it does not match is the same problem wearing a different hat.

Local development installs from a clone and does not need the wheel. It is CI, where nobody is watching, that needs the immutable artifact.

## Engine version — semver

`MAJOR.MINOR.PATCH`, where the thing being versioned is **validator behaviour as observed by a spec repo**, not the internal code structure.

| Bump | When | What it means for a spec repo |
|---|---|---|
| **MAJOR** | A previously-valid universe can now fail. A new blocking check; a check's severity raised to `block`; a required schema field added. | Upgrading may break your build. Read the changelog; budget remediation. |
| **MINOR** | New capability that cannot fail an existing universe. A new optional schema field; a new warning-severity check; a new tool or flag. | Safe to upgrade. New findings may appear at `warn` or `inform`. |
| **PATCH** | A fix with no intended behaviour change for a correct universe. A false positive removed; a crash fixed; a message reworded. | Always safe. Upgrade freely. |

The bar for MAJOR is deliberately about *observed outcome*, not intent. A check that "should always have fired" and now does is still a MAJOR — the spec repo's build goes from green to red, and that is what the version number exists to warn about.

## Schema compatibility

Every release states the schema version it enforces. The schema and the engine version move independently: a MINOR engine release can carry a schema MINOR (a new optional field), and a PATCH engine release carries no schema change at all.

| Release | Engine | Schema | Notes |
|---|---|---|---|
| v0.1.0 | 0.1.0 | 1.10 | First packaged release. `coverage_role`; INVEST V/T read it with legacy `scene_type` fallback. |
| v0.2.0 | 0.2.0 | 1.10 | MINOR. Configurable universe root (`universes_root` in `.story-complete.toml`) and `nsm-context root`. No schema change; no new finding on any existing universe. A repo that does not add the config file is unaffected. |
| v0.3.0 | 0.3.0 | 1.11 | **BREAKING.** BR-S17: every field that declares a controlled vocabulary is now enforced at Pass 1. `prominence`, `world_change[].outcome_type` and `story_type` were previously unchecked — a universe carrying an invented value validated clean. Those values now block. See the migration in `docs/CHANGELOG.md`; a repo can find its own violations by upgrading and reading the Pass 1 output. |
| v0.5.0 | 0.5.0 | 1.12 | MINOR. Ratification — the engine is the single signer. `ratified: { by, on, sha }` as an additive optional field on every node type; `nsm-ratify` / `--unsign` as the fourth console entrypoint; BR-S19 blocks on a stale signature (Pass 1); signature-coverage inform on opt-in. The canonicalization is fixed permanently in `nsm/_canonical.py` and shared with the future BR-CT6 consumer. A repo that signs nothing sees no new output of any kind. |
| v0.4.0 | 0.4.0 | 1.11 | **BREAKING.** BR-S18: a file the naming convention declares a node (`scene.`, `character.`, …) whose JSON header does not parse now blocks at Pass 1. It was previously dropped by the loader — a node with a trailing comma did not fail, it ceased to exist, and the universe reported clean. A repo with a malformed node file goes green → red on upgrade, and that is the finding, not a regression. No schema change. Also BR-G14 (an inform no longer colours the result: some WARN runs become PASS), BR-G15 (a fixture validates the universe it declares), BR-G16 (an unparseable meta file is fatal), and `--version` on `nsm-validate` and `nsm-context`. Upgrade and read the Pass 1 output; a repo whose node files all parse sees no new blocking finding. |

A spec repo pinned to an older engine keeps validating against that engine's schema. It does not silently acquire new checks. That is the point of the pin — but it also means an unattended pin decays: the repo stops receiving fixes and stops being checked against rules the rest of the org has adopted.

## Upgrade path

1. Read the changelog entries between your pinned tag and the target.
2. Bump the pin in one commit, on a branch, on its own.
3. Run `nsm-validate --universe <name>` locally before pushing. A MAJOR upgrade will surface new blocking findings here — that is the intended place to meet them, not in CI.
4. New findings are remediation work, not a reason to un-pin. Fix the graph, or record the decision in the story's `decision_log`.

## Release checklist

1. `python nsm/validate.py --test` — full fixture corpus green.
2. `python -m pytest tests/ -q` — unit suite green, including the packaging and guide-drift tests.
3. `python tools/nsm_context.py guide` — regenerate if the schema moved (BR-G10 fails CI otherwise).
4. Bump `version` in `pyproject.toml`.
5. Add the release row to the schema compatibility table above.
6. Add a `CHANGELOG.md` entry naming, explicitly, any check that is new or has had its severity raised — that is what tells a consuming team whether this is a MAJOR for them.
7. Tag: `git tag v<version> && git push --tags`. The release workflow then re-runs the corpus, verifies the tag matches `pyproject.toml`, builds the wheel, and publishes the release.
8. Bump `engine-version` in the spec repos that consume it — a deliberate, reviewable commit per repo. Run `nsm-validate` locally there first: a MAJOR upgrade surfaces its new blocking findings at that moment, which is where you want to meet them rather than in CI.

Consuming repos pin to a tag and install the wheel published under it. Never to `main`.
