# Story Complete - Architecture

## System Diagram

```mermaid
flowchart TD
    subgraph AUTH[Authoring Surface]
        AUTHOR[Spec Author]
        OBS[Obsidian Plugin - Phase 2]
        LLMAUTH[LLM Authoring Layer - Phase 4]
    end

    subgraph UNIVERSE[Universe - markdown source of truth]
        MD[(Node files)]
        SCHEMA[Schema files - nsm/meta]
    end

    subgraph PLATFORM[Platform Core]
        VAL[validate.py - Pass 1 through 4]
        SER[serialize.py - universe.json]
        CTX[nsm_context.py - context package]
    end

    subgraph MCP[MCP Server - mcp_server.py]
        MCPT[validate_universe, serialize_universe,\nexport_context, get_schema]
    end

    subgraph AGENTS[Agents and CI]
        CC[Claude Code]
        CUR[Cursor]
        CI[GitHub Actions]
    end

    subgraph HARNESS[AI Harness - generates artifacts]
        TS[Test Suite]
        ARCHM[Architecture Manifest]
        UIM[UI Design Manifest]
    end

    subgraph CONTINUITY[Continuity - validates artifacts against spec]
        TSV[Test Continuity]
        ARCHV[Architecture Continuity]
        UIV[Experience Continuity]
        ER[(eval_result nodes)]
    end

    AUTHOR -->|writes| MD
    OBS -.-> AUTHOR
    LLMAUTH -.-> MD
    MD --> VAL
    SCHEMA --> VAL
    VAL -->|passing| SER
    VAL -->|passing| CTX
    SER -->|universe.json| HARNESS
    CC -->|MCP calls| MCPT
    CUR -->|MCP calls| MCPT
    CI --> VAL
    MCPT --> VAL
    MCPT --> SER
    MCPT --> CTX
    SER --> TSV
    SER --> ARCHV
    SER --> UIV
    TS --> TSV
    ARCHM --> ARCHV
    UIM --> UIV
    TSV --> ER
    ARCHV --> ER
    UIV --> ER
    ER -->|feedback| MD
```

---

## Layers

| Layer | What it is | Files |
|---|---|---|
| **Universe** | Markdown node files - the source of truth | `universes/{name}/**/*.md` |
| **Schema** | Node type definitions, connection types, genre profiles | `nsm/meta.*.yaml` |
| **Validate** | Deterministic Pass 1-4 integrity checker | `nsm/validate.py` + `nsm/_*.py` |
| **Serialize** | Graph to JSON exporter; supports slice modes | `tools/serialize.py` |
| **Context export** | Authoring context package for LLM injection | `tools/nsm_context.py` |
| **MCP Server** | Exposes platform tools to AI agents via stdio | `tools/mcp_server.py` |
| **Radial visualizer** | Interactive HTML radial graph from serialized universe | `tools/visualize_radial.py` |
| **Mermaid graph** | Mermaid diagram export from serialized universe | `tools/mermaid_graph.py` |
| **Continuity** | Validates implementation artifacts against the spec | `tools/{test,architecture,experience}-continuity.py` (planned) |

---

## Determinism boundary

Every operation inside the Platform Core is deterministic - no LLM calls, no network,
no randomness. The only LLM-touching path is Pass 4 reasoning modules, which are
explicitly registered in `nsm/meta.reasoning-modules.yaml` and invoked through a
controlled interface.

Continuity validators are deterministic for Layers 0-3 of each arm. Layer 4
(semantic alignment checks) is the only LLM-touching layer, and it uses a delegation
prompt pattern: the validator constructs the prompt, the calling agent executes it
locally at its own cost. The server never consumes tokens.

**Design decision (2026-07-15):** an earlier draft of the pricing table described
Layer 3 as AI-assisted, contradicting this section. Resolved in favour of Layer 3
determinism: assertion matching is set arithmetic over stable outcome IDs (the
structured outcome format), not an LLM judgment. The deterministic boundary of
Continuity mirrors the validator's own — Passes 1-3 deterministic, Pass 4 reasoning.

---

## The continuity layer taxonomy

Each arm runs the same five-layer sequence, mirroring the validator's pass
architecture. The determinism boundary sits between Layer 3 and Layer 4.

| Layer | Check | Character | Failure severity |
|---|---|---|---|
| **0 — Extraction** | The manifest is derived from the implementation artifact by deterministic extraction (test collection, import graph, route table) — never accepted as an unverified self-description | Deterministic | block |
| **1 — Manifest conformance** | The manifest parses and conforms to its format spec | Deterministic | block |
| **2 — Reference resolution** | Every manifest entry maps to an existing node ID; every active scene has at least one covering entry | Deterministic | block |
| **3 — Assertion matching** | Every expected outcome maps to at least one assertion (by stable outcome ID) — every outcome is load-bearing, and there is no severity to exempt one (ADR 0008); adversarial cases and `rules_in_effect` NFR checks are covered; `pass_threshold` is respected | Deterministic | block |
| **4 — Semantic adequacy** | Does the covering test meaningfully exercise the outcome; tone and micro-copy alignment (UI arm) | Delegated LLM | warn — never block |

**Severity policy across the boundary:** deterministic findings (Layers 0-3) block;
semantic findings (Layer 4) warn. An LLM judgment never gates a merge. This is the
enforcement principle applied to Continuity itself — the same reason Pass 4 reasoning
cannot override Pass 1-3 structure.

**Observed over described:** Layer 0 exists because two of the three arms would
otherwise validate an AI-generated manifest — a self-report. The same harness that
can override the spine can write a flattering manifest, so a manifest that conforms
to the spec proves nothing about the code unless the manifest is mechanically derived
from the code. The Test Suite arm already has this property (eval results come from
actual test-runner output, not a description of the suite); Layer 0 generalizes it.
Extraction runs client-side, preserving the "Story Complete never sees their code"
boundary — only the extracted manifest is transmitted.

**Staleness is a conformance state:** every `eval_result.*` node records a content
hash of the scene's outcome block and declared `pass_threshold` at run time. A scene
whose latest eval_result hash no longer matches is *conformance unknown* — not
passing. This closes the loop deterministically: editing a spec invalidates its
conformance claim without any process discipline required.

**Closed-loop regeneration is a contract, not a feature:** every Layer 0-3 violation
is a machine-readable object (rule id, node id, outcome id, expected/actual) rendered
into the next instruction by a deterministic template. The instruction text is never
LLM-generated — precision is what makes models comply, and templates preserve it.

---

## Continuity and the self-model

`universes/story-complete/` specifies Story Complete's own implementation using the
same NSM schema as every other universe. This creates a closed loop:

1. The story-complete universe declares what each tool does, what it exposes, and what
   the expected outcomes are.
2. The AI harness generates implementation artifacts for Story Complete (test suites
   from `scene.pass1-passed`, architecture manifests from `object.nsm-validator`,
   UI manifests from the Obsidian plugin scenes).
3. Continuity runs against those artifacts using the story-complete universe as the
   spec graph.
4. `eval_result.*` nodes are written back into `universes/story-complete/`.

Story Complete is the first and highest-priority Continuity target precisely because
its spec already exists and is maintained. Implementing Continuity means it can
immediately be turned inward.
