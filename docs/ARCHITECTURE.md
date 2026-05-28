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

    subgraph MARIONETTE[Marionette - validates artifacts against spec]
        TSV[Test Suite Validator]
        ARCHV[Architecture Validator]
        UIV[UI Design Validator]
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
| **Marionette** | Validates implementation artifacts against the spec | `tools/{test,architecture,ui}-validator.py` (planned) |

---

## Determinism boundary

Every operation inside the Platform Core is deterministic - no LLM calls, no network,
no randomness. The only LLM-touching path is Pass 4 reasoning modules, which are
explicitly registered in `nsm/meta.reasoning-modules.yaml` and invoked through a
controlled interface.

Marionette validators are also deterministic for Layers 1-3 of each arm. Layer 4
(semantic alignment checks) uses a delegation prompt pattern: the validator constructs
the prompt, the calling agent executes it locally at its own cost. The server never
consumes tokens.

---

## Marionette and the self-model

`universes/story-complete/` specifies Story Complete's own implementation using the
same NSM schema as every other universe. This creates a closed loop:

1. The story-complete universe declares what each tool does, what it exposes, and what
   the expected outcomes are.
2. The AI harness generates implementation artifacts for Story Complete (test suites
   from `scene.pass1-passed`, architecture manifests from `object.nsm-validator`,
   UI manifests from the Obsidian plugin scenes).
3. Marionette runs against those artifacts using the story-complete universe as the
   spec graph.
4. `eval_result.*` nodes are written back into `universes/story-complete/`.

Story Complete is the first and highest-priority Marionette target precisely because
its spec already exists and is maintained. Implementing Marionette means it can
immediately be turned inward.
