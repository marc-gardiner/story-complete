# Licensing

Copyright © 2026 Marc Gardiner. All rights reserved except as granted below.

This repository is **dual-licensed**. Which license applies depends on which part of the repository you are using. This split is not an accident of history — it is the licensing expression of the product strategy: *the schema is the adoption channel; the engine is the moat.*

---

## What is governed by what

| Path | License | Why |
|---|---|---|
| `nsm/*.py` — the validation engine | **PolyForm Internal Use 1.0.0** (`LICENSE`) | The engine is the product. Any organisation may run it internally; nobody may offer it to third parties. |
| `tools/*.py` — serializer, context export, visualizers, MCP server | **PolyForm Internal Use 1.0.0** (`LICENSE`) | Same. These are engine surfaces. |
| `nsm/meta.*.yaml` — schema, taxonomy, connection types, gates | **Apache-2.0** (`LICENSE-APACHE`) | The schema tells authors what to write. It must be freely usable, quotable, and implementable, or it cannot become a standard. |
| `templates/` | **Apache-2.0** (`LICENSE-APACHE`) | Authoring instructions are useless if they cannot be copied into the repos that need them. |
| `docs/` | **Apache-2.0** (`LICENSE-APACHE`) | Same. |
| `universes/` | **Apache-2.0** (`LICENSE-APACHE`) | The reference universes are documentation — worked examples of the schema. |

Source files carry an `SPDX-License-Identifier` header stating which license governs them. Where a file has no header, the table above governs.

## What this means in practice

**You want to author universes and validate them inside your company.** That is permitted. Install the engine, run it in your CI, validate as much as you like. This is the "internal business operations" use PolyForm explicitly grants. You do not need a separate agreement, and you do not owe anything.

**You want to implement the schema in your own tool.** That is permitted, and encouraged. The schema and the meta files are Apache-2.0. Read them, quote them, build against them.

**You want to offer Story Complete validation to third parties** — as a hosted service, a paid product, an embedded feature of something you sell, or a consulting deliverable that hands the engine to a client. That is **not** permitted by these terms. It requires a separate commercial license: marc.andrew.gardiner@gmail.com.

**You want to modify the engine for your own internal use.** PolyForm permits that. It does not permit distributing the result.

## Why PolyForm Internal Use, and not open source

The engine is source-available, not open source, and the distinction is deliberate.

An OSI-approved permissive license (MIT, Apache) would allow anyone to take the validator and stand up a competing hosted service. The hosted service *is* the commercial plan. Licensing the engine permissively would be giving away the only thing that is scarce.

A copyleft license (AGPL) would technically prevent that, but it does so by imposing obligations on the *user* — which is exactly the wrong friction. A company evaluating whether to run the merge gate in their CI should not have to route the decision through their legal department. PolyForm Internal Use asks nothing of an internal user and forbids only the one thing that matters: reselling it.

So: use it internally, freely, without asking. Sell it, and we talk.

## Universes belong to the people who author them

This deserves stating explicitly, because the licenses above do not say it and the question will come up.

The reference universes in `universes/` are Apache-2.0 because they are documentation. **Universes you author are yours.** A universe is a description of *your* product — your characters, your scenes, your requirements. Nothing in this license claims any interest in the content you model, whether you author it by hand, with Claude, or via the `/new-universe` skill. The engine validates your content; it does not acquire it.

The boundary is architectural as well as legal: the engine installs *into* your spec repository as a pinned dependency (see [VERSIONING.md](VERSIONING.md)). It is not vendored into your codebase, and your universes are not vendored into it.

## Contributions

The engine does not currently accept external contributions. This is not hostility — it is a consequence of retaining the right to license the engine commercially, which requires clear provenance on every line. A contribution with unclear ownership inside a commercially-licensed engine is a defect that surfaces years later, in diligence, when it is expensive.

If you have found a bug or want a capability, open an issue. If a contribution path becomes worthwhile, it will come with a contributor licence agreement, and that CLA will be the mechanism — not an informal understanding.

## Warranty

There is none. Both licenses disclaim it, and they mean it. This software validates specifications; it does not guarantee that a specification which passes validation describes a product worth building.
