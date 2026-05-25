# Story Complete — Architecture

## System Diagram

```mermaid
flowchart TD
    subgraph AUTH["Authoring Surface"]
        AUTHOR(["Spec Author"])
        OBS["Obsidian Plugin\n― Phase 2 ―"]
        LLMAUTH["LLM Authoring Layer\n― Phase 4 ―"]
    end

    subgraph UNIVERSE["Universe — markdown source of truth"]
        MD[("characters · locations\nobjects · scenes\nstories · rules\nconditions · eval_results")]
        SCHEMA["nsm/meta.*\nschema · connection types\ngenre profiles · reasoning modules"]
    end

    subgraph PLATFORM["Platform Core — nsm/ + tools/"]
        VAL["validate.py\n──────────────\nPass 1 — Schema conformance\nPass 2 — Reference resolution\nPass 3 — Semantic graph\nPass 4 — Fixture assertions"]
        SER["serialize.py\n──────────────\nFull graph JSON\nSlices: architecture · ui\ngherkin · stakeholder · openspec"]
        CTX["nsm_context.py\n──────────────\nCharacter state continuity\nSatisfiable world state\nGraph gap analysis · Schema ref"]
    end

    subgraph MCP["MCP Server — tools/mcp_server.py"]
        MCPT["validate_universe\nserialize_universe\nexport_context\nget_schema · list_universes"]
    end

    subgraph AGENTS["Agents & CI"]
        CC["Claude Code"]
        CUR["Cursor"]
        CI["GitHub Actions\nCI/CD"]
    end

    subgraph HARNESS["AI Harness — generates implementation artifacts"]
        direction LR
        TS["Test Suite"]
        ARCHM["Architecture\nManifest"]
        UIM["UI Design\nManifest"]
    end

    subgraph MARIONETTE["Marionette — validates artifacts against spec"]
        TSV["Test Suite\nValidator"]
        ARCHV["Architecture\nValidator"]
        UIV["UI Design\nValidator"]
        ER[("eval_result.*\nimmutable run records\nwritten back to universe")]
    end

    AUTHOR -->|"writes node files"| MD
    OBS -. "guided authoring" .-> AUTHOR
    LLMAUTH -. "node scaffolding\n(delegation prompt)" .-> MD

    MD --> VAL
    SCHEMA --> VAL
    VAL -->|"passing"| SER
    VAL -->|"passing"| CTX

    SER -->|"universe.json"| HARNESS

    CC -->|"MCP tool calls"| MCPT
    CUR -->|"MCP tool calls"| MCPT
    CI -->|"runs directly"| VAL
    MCPT -->|"wraps"| VAL
    MCPT -->|"wraps"| SER
    MCPT -->|"wraps"| CTX

    SER -->|"universe.json\n(spec graph)"| TSV
    SER -->|"universe.json\n(spec graph)"| ARCHV
    SER -->|"universe.json\n(spec graph)"| UIV
    TS -->|"implementation artifact"| TSV
    ARCHM -->|"implementation artifact"| ARCHV
    UIM -->|"implementation artifact"| UIV
    TSV --> ER
    ARCHV --> ER
    UIV --> ER
    ER -->|"feedback loop"| MD
```

---

## Layers

| Layer | What it is | Files |
|---|---|---|
| **Universe** | Markdown node files — the source of truth | `universes/{name}/**/*.md` |
| **Schema** | Node type definitions, connection types, genre profiles | `nsm/meta.*.yaml` |
| **Validate** | Deterministic Pass 1–4 integrity checker | `nsm/validate.py` + `nsm/_*.py` |
| **Serialize** | Graph → JSON exporter; supports slice modes | `tools/serialize.py` |
| **Context export** | Authoring context package for LLM injection | `tools/nsm_context.py` |
| **MCP Server** | Exposes platform tools to AI agents via stdio | `tools/mcp_server.py` |
| **Marionette** | Validates implementation artifacts against the spec | `tools/{test,architecture,ui}-validator.py` _(planned)_ |

---

## Determinism boundary

Every operation inside the Platform Core is deterministic — no LLM calls, no network,
no randomness. The only LLM-touching path is Pass 4 reasoning modules, which are
explicitly registered in `nsm/meta.reasoning-modules.yaml` and invoked through a
controlled interface.

Marionette validators are also deterministic for Layers 1–3 of each arm. Layer 4
(semantic alignment checks) uses a delegation prompt pattern: the validator constructs
the prompt, the calling agent executes it locally at its own cost. The server never
consumes tokens.

---

## Marionette and the self-model

`universes/story-complete/` specifies Story Complete's own implementation using the
same NSM schema as every other universe. This creates a closed loop:

1. The story-complete universe declares what each tool does, what it exposes, and what
   the expected outcomes are — the same way Career Compass declares its job-matching
   feature.
2. The AI harness generates implementation artifacts for Story Complete (test suites
   from `scene.pass1-passed`, architecture manifests from `object.nsm-validator`,
   UI manifests from the Obsidian plugin scenes).
3. Marionette runs against those artifacts using the story-complete universe as the
   spec graph.
4. `eval_result.*` nodes are written back into `universes/story-complete/`.

Story Complete is the first and highest-priority Marionette target precisely because
its spec already exists and is maintained. Implementing Marionette means it can
immediately be turned inward.
