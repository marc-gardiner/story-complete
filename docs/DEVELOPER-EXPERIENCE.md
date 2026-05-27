# Story Complete — Developer Experience & Production Architecture

Two views of the system: the moment-to-moment developer loop, and the full production stack.

---

## 1 · Developer Experience — The Authoring Loop

The day-to-day workflow for a spec author using Story Complete.

```mermaid
sequenceDiagram
    actor Author as Spec Author
    participant Editor as Editor<br/>(Claude Code / Cursor / VS Code / Obsidian)
    participant MCP as MCP Server<br/>(mcp_server.py)
    participant VAL as Validator<br/>(validate.py Pass 1–3)
    participant P4 as Pass 4<br/>(LLM Reasoning Module)
    participant SER as Serializer<br/>(serialize.py)
    participant CTX as Context Export<br/>(nsm_context.py)
    participant Agent as AI Agent<br/>(Claude / Cursor / GitHub Action)

    Author->>Editor: Write node in Markdown<br/>JSON front-matter + prose
    Editor->>MCP: validate_universe(path)
    MCP->>VAL: run passes 1–3
    VAL-->>MCP: errors / warnings / INFORMs
    MCP-->>Editor: structured feedback

    alt Validation fails
        Editor-->>Author: Show errors inline
        Author->>Editor: Fix front-matter / prose
        Editor->>MCP: validate_universe(path)
    end

    Note over VAL: Pass 1: JSON schema conformance<br/>Pass 2: Reference resolution<br/>Pass 3: Graph integrity (preconditions,<br/>coverage, INVEST, SPIDR, narrative)

    opt Pass 4 requested
        MCP->>P4: reasoning module invocation<br/>(registered in meta.reasoning-modules.yaml)
        Note over P4: Bounded: fixed prompt template,<br/>temperature, max tokens.<br/>YOUR Claude runs it — not Story Complete's server.
        P4-->>MCP: structured reasoning result
        MCP-->>Editor: Pass 4 findings
    end

    Author->>Editor: Mark scenes active, connect stories
    Editor->>MCP: serialize_universe(path)
    MCP->>SER: build universe.json
    SER-->>MCP: {universe}.json (graph + prose + resolved variables)
    MCP-->>Agent: universe.json

    opt Context export for system prompt
        Editor->>MCP: export_context(path, --format cursor)
        MCP->>CTX: build authoring context
        CTX-->>MCP: flattened prompt-injectable format
        MCP-->>Agent: inject into system prompt
    end

    Agent->>Agent: Generate implementation<br/>artifacts from spec
```

---

## 2 · Validation Pass Detail

What each validation pass checks, in order.

```mermaid
flowchart LR
    IN["Universe\nMarkdown files"] --> P1

    subgraph P1["Pass 1 · Schema Conformance"]
        S1A["JSON front-matter valid?"]
        S1B["Required fields present?"]
        S1C["Field values in allowed set?"]
        S1A --> S1B --> S1C
    end

    subgraph P2["Pass 2 · Reference Resolution"]
        S2A["Every node ID referenced\nin connections[] exists?"]
        S2B["Character / location / object\nfields resolve to real nodes?"]
        S2C["Variable injection tokens\n{{scope.field}} resolvable?"]
        S2A --> S2B --> S2C
    end

    subgraph P3["Pass 3 · Semantic Graph"]
        direction TB
        S3A["Precondition satisfiability\n(every precondition.source\nproduced by an earlier scene)"]
        S3B["Circular dependency check\n(follows_from acyclic)"]
        S3C["Coverage\n(every object appears in a scene;\nevery rule referenced)"]
        S3D["INVEST gate\n(story quality criteria)"]
        S3E["SPIDR gate\n(scene decomposition)"]
        S3F["Narrative frameworks\n(Propp / Greimas / Genette)"]
        S3G["Universe fixture assertions\n(domain-specific rules)"]
        S3A & S3B & S3C & S3D & S3E & S3F & S3G
    end

    subgraph P4["Pass 4 · LLM Reasoning (on-demand)"]
        S4A["Emotional arc coherence"]
        S4B["Character consistency"]
        S4C["Contradiction resolution assist"]
        S4A & S4B & S4C
    end

    P1 -->|"PASS"| P2
    P1 -->|"FAIL → stop"| ERR["Errors returned\nto author"]
    P2 -->|"PASS"| P3
    P2 -->|"FAIL → stop"| ERR
    P3 -->|"PASS + INFORMs"| OUT["Validation report\n(errors / warnings / informs)"]
    P3 -->|"BLOCK"| ERR
    P4 -.->|"optional"| OUT

    style P1 fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    style P2 fill:#dcfce7,stroke:#16a34a,color:#14532d
    style P3 fill:#fef9c3,stroke:#ca8a04,color:#713f12
    style P4 fill:#fce7f3,stroke:#be185d,color:#831843
```

---

## 3 · Production Solution Architecture

The full stack, from authoring surface to Marionette validation, across free and paid tiers.

```mermaid
flowchart TD
    subgraph SURFACES["Authoring Surfaces"]
        direction LR
        CC["Claude Code\nCursor / VS Code\n(MCP client)"]
        OBS["Obsidian Plugin\n(Phase 5)"]
        CHAT["Hosted SaaS Chat\n(Phase 4+, paid)"]
    end

    subgraph PERSISTENCE["Persistence Layer"]
        GIT["Git repository\nMarkdown files\n(Phase 2–3: primary store)"]
        DB["Supabase Postgres\n(Phase 4+: concurrent team editing\n$0–125/month managed)"]
    end

    subgraph NSM_CORE["NSM Platform Core — deterministic, no LLM"]
        direction TB
        SCHEMA["Schema files\nnsm/meta.*.yaml\n(11 governance files)"]
        VAL2["validate.py\nPass 1–3 orchestrator"]
        P1["_pass1.py\nJSON schema"]
        P2["_pass2.py\nReference resolution"]
        P3["_pass3.py\nSemantic graph\n(graph / coverage /\nINVEST / SPIDR /\nnarrative / arc /\ntelemetry / universe-role)"]
        SCHEMA --> VAL2
        VAL2 --> P1 --> P2 --> P3
    end

    subgraph LLM_BOUND["LLM Reasoning — bounded, registered"]
        P4B["_pass4.py\nPass 4 orchestrator"]
        MODULES["meta.reasoning-modules.yaml\n(prompt template + temperature +\nmax tokens + eval_ref)"]
        P4B --> MODULES
        Note1["Delegation pattern:\nStory Complete constructs prompt;\nYOUR Claude runs it at your cost.\nServer never consumes tokens."]
    end

    subgraph MCP_LAYER["MCP Server (mcp_server.py)"]
        MCPTOOLS["Tools:\nvalidate_universe\nserialize_universe\nexport_context\nget_schema"]
    end

    subgraph EXPORT["Export & Serialization"]
        SER["serialize.py\n→ {universe}.json\n(complete graph + prose +\nresolved variables)"]
        CTX["nsm_context.py\n→ authoring context\n(format: cursor / copilot / generic)"]
        SLICES["_slices.py\nSlice modes:\narchitecture / ui / gherkin / stakeholder"]
        SER --> SLICES
    end

    subgraph HOSTING["Hosted Infrastructure (Phase 4+)"]
        FLY["Fly.io\nAPI server\nvalidation pipeline"]
        SUP["Supabase\nPostgres + Auth\nRow-level security"]
        GHA["GitHub Action\nCI gate on every PR\n(free: validate; paid: Marionette)"]
    end

    subgraph MARIONETTE["Marionette — validates implementation against spec (Phase 5, paid)"]
        direction LR
        TSV["Test Suite\nValidator\n(scene preconditions\n→ fixture inputs;\nexpected outcomes\n→ test assertions)"]
        ARCHV["Architecture\nValidator\n(objects → service boundaries;\nrules → code paths)"]
        UIV["UI Design\nValidator\n(scenes → UI state flows;\ncharacter emotions → UX)"]
        ER["eval_result nodes\n(immutable run records\nwritten back to universe)"]
        TSV & ARCHV & UIV --> ER
    end

    CC & OBS --> MCP_LAYER
    CHAT --> FLY
    GIT --> NSM_CORE
    DB --> NSM_CORE
    MCP_LAYER --> NSM_CORE
    MCP_LAYER --> EXPORT
    NSM_CORE --> LLM_BOUND
    NSM_CORE -->|"passing"| EXPORT
    EXPORT --> MARIONETTE
    FLY --> NSM_CORE
    GHA --> NSM_CORE
    MARIONETTE --> GIT
    MARIONETTE --> DB

    style SURFACES fill:#f0f9ff,stroke:#0369a1
    style PERSISTENCE fill:#f0fdf4,stroke:#15803d
    style NSM_CORE fill:#fffbeb,stroke:#d97706
    style LLM_BOUND fill:#fdf4ff,stroke:#9333ea
    style MCP_LAYER fill:#f0fdf4,stroke:#059669
    style EXPORT fill:#fff7ed,stroke:#ea580c
    style HOSTING fill:#fef2f2,stroke:#dc2626
    style MARIONETTE fill:#f5f3ff,stroke:#7c3aed
```

---

## 4 · Determinism Boundary (invariant)

```mermaid
flowchart LR
    subgraph DET["Deterministic zone — reproducible, <50 ms, no network"]
        direction TB
        V["validate.py"]
        S["serialize.py"]
        C["nsm_context.py"]
        M["mcp_server.py"]
        V & S & C & M
    end

    subgraph LLM["LLM zone — bounded, registered, on-demand only"]
        direction TB
        P4L["Pass 4 reasoning modules\n(meta.reasoning-modules.yaml)"]
        Note["• Fixed prompt template per module\n• Declared temperature + token budget\n• Caller's Claude instance runs it\n• Server never calls Anthropic API"]
        P4L --> Note
    end

    DET -->|"delegation prompt"| LLM
    LLM -->|"structured result"| DET

    style DET fill:#dcfce7,stroke:#15803d
    style LLM fill:#fce7f3,stroke:#be185d
```

**The rule**: any operation that could produce a different result on a second call with the same inputs is an LLM operation and must be registered in `meta.reasoning-modules.yaml` before it may be called. There are no exceptions.

---

## 5 · Self-Model Loop

Story Complete specifies itself using its own schema — the `universes/story-complete/` universe.

```mermaid
flowchart LR
    SPEC["universes/story-complete/\nSelf-model universe\n(37 nodes: what each tool\ndoes, what it produces,\nwhat the validator checks)"]

    IMPL["Story Complete\nimplementation\n(validate.py, serialize.py,\nmcp_server.py, etc.)"]

    MARIO["Marionette\nruns against story-complete\nuniverse as spec graph"]

    ER2["eval_result nodes\nwritten back to\nuniverse/story-complete/"]

    SPEC -->|"specifies"| IMPL
    IMPL -->|"produces artifacts"| MARIO
    MARIO -->|"validates"| IMPL
    MARIO -->|"writes"| ER2
    ER2 -->|"feeds back into"| SPEC

    style SPEC fill:#dbeafe,stroke:#2563eb
    style MARIO fill:#f5f3ff,stroke:#7c3aed
    style ER2 fill:#dcfce7,stroke:#15803d
```

Story Complete is the first and highest-priority Marionette target precisely because its spec already exists, is maintained, and is machine-checkable. Implementing Marionette means it can be immediately turned inward.
