# Engine Versioning and Release Policy

The engine is a Python package. Spec repositories install it from a pinned git tag. This document is the contract between an engine release and the repositories that depend on it.

---

## Why pinning is mandatory

The validator's behaviour is tied to the schema version. If an author's machine runs one engine version and CI runs another, a node can validate clean locally and fail at the merge gate — and there is no way to tell which run is telling the truth. A pinned tag means the local hook, the pre-commit hook, and the CI runner execute byte-identical logic.

Spec repos pin. CI installs the same pin. There is no floating install anywhere in the pipeline.

```
pip install "story-complete @ git+https://github.com/marc-gardiner/story-complete@v0.1.0"
```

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
7. Tag: `git tag v<version> && git push --tags`.

Consuming repos pin to the tag, never to `main`.
