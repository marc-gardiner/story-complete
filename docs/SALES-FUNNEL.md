# Story Complete — Sales Funnel

Acquisition, activation, conversion, and retention model for Story Complete.  
Derived from [VISION.md](VISION.md) and [PRINCIPLES.md](PRINCIPLES.md).

---

## Funnel Overview

```mermaid
flowchart TD
    subgraph DISCOVERY["① DISCOVERY — organic & self-selecting"]
        D1["🔍 GitHub search\nStory Complete repo / NSM schema"]
        D2["📝 Blog / HN / technical writing\n'Narrative specs that lint'"]
        D3["🤝 Word of mouth\nEarly adopter evangelist"]
        D4["🛒 MCP marketplace\nClaude Desktop / Cursor plugin listings"]
    end

    subgraph ACTIVATION["② ACTIVATION — free, zero-friction"]
        A1["📦 Install MCP server\nnpx story-complete / one-click Claude Desktop"]
        A2["✍️ First node authored\ncharacter + scene in existing editor"]
        A3["✅ First validation pass\nPass 1–3 green in < 50 ms"]
        A4["🔗 First graph connection\nfollows_from wires two scenes"]
    end

    subgraph ENGAGEMENT["③ ENGAGEMENT — compounding value"]
        E1["📐 Universe grows\n10+ nodes, graph emerges"]
        E2["🔄 Validation in CI\nGitHub Action on every PR"]
        E3["👥 Team authoring\nMultiple contributors, shared schema"]
        E4["📤 Serialized export\nuniverse.json consumed by AI agents"]
    end

    subgraph CONVERSION["④ CONVERSION — the Marionette moment"]
        C1["🚦 Implementation ships\nCode written against the spec"]
        C2["❓ Does it match the spec?\nWant conformance evidence"]
        C3["💳 Upgrade to paid tier\nHosted SaaS / GitHub Action Pro"]
        C4["📋 Marionette report\nTest suite + architecture + UI validated"]
    end

    subgraph RETENTION["⑤ RETENTION — flywheel"]
        R1["📊 eval_result nodes\nImmutable run records written back to universe"]
        R2["🔁 Spec–impl loop\nEach sprint: update spec → validate → Marionette"]
        R3["🏢 Team seat expansion\nPM, QA, Design all read the spec graph"]
        R4["🌐 Multi-universe\nNew product lines added to same account"]
    end

    D1 & D2 & D3 & D4 --> A1
    A1 --> A2 --> A3 --> A4
    A4 --> E1
    E1 --> E2
    E1 --> E3
    E1 --> E4
    E2 & E3 & E4 --> C1
    C1 --> C2 --> C3 --> C4
    C4 --> R1 --> R2
    R2 --> R3 --> R4
    R4 -.->|"new universe → new funnel"| A2

    style DISCOVERY fill:#f0f9ff,stroke:#0369a1,color:#0c4a6e
    style ACTIVATION fill:#f0fdf4,stroke:#15803d,color:#14532d
    style ENGAGEMENT fill:#fefce8,stroke:#a16207,color:#713f12
    style CONVERSION fill:#fff7ed,stroke:#c2410c,color:#7c2d12
    style RETENTION fill:#fdf4ff,stroke:#7e22ce,color:#4a044e
```

---

## Freemium Gate

The gate between free and paid is precisely defined:

| Tier | What you get | Who pays the compute? |
|---|---|---|
| **Free (MCP + CLI)** | Pass 1–3 validation, serialization, context export | You (your Claude subscription) |
| **Free (SaaS chat)** | Pass 1–3 with conversational authoring UI | Story Complete (server cost only: validator, near-zero) |
| **Paid (SaaS Pro)** | Pass 4 reasoning modules + Marionette reports | Story Complete (Anthropic API cost passed through subscription) |
| **Paid (GitHub Action Pro)** | CI validation + Marionette on every PR | Story Complete (hosted runner + API) |

**Conversion trigger**: The moment the user wants to verify their implementation against their spec — a Marionette report — they cross the gate. There is no artificial limit on free-tier nodes or universes; the limit is which operations consume hosted compute.

---

## Channel Strategy

```mermaid
graph LR
    subgraph FREE["Free channels — self-serve, no sales motion"]
        MCP["MCP Server\n(open source)\nDeveloper-led adoption"]
        CLI["CLI / validate.py\nCI integration\nNo signup required"]
        OBS["Obsidian Plugin\n(Phase 5)\nKnowledge-worker adoption"]
    end

    subgraph PAID["Paid surfaces — hosted compute boundary"]
        SAAS["Hosted SaaS chat\nConversational authoring\nPass 4 + Marionette"]
        GHA["GitHub Action\nPR gate + Marionette\nEnterprise CI"]
        PORTAL["Universe Portal\nTeam management\nConcurrent editing via Supabase"]
    end

    MCP -->|"Marionette moment"| SAAS
    CLI -->|"Team CI need"| GHA
    OBS -->|"Pro features"| SAAS
    SAAS --> PORTAL
    GHA --> PORTAL
```

---

## Activation Metrics (leading indicators)

| Stage | Signal | Target |
|---|---|---|
| **Discovery → Install** | MCP server installs / week | — |
| **Install → First validation** | First `validate_universe` call | < 10 min from install |
| **First validation → 10 nodes** | Universe size at D+7 | > 10 nodes = retained |
| **10 nodes → CI integration** | GitHub Action added | High-intent signal |
| **CI → Marionette request** | First paid API call | Conversion |
| **Marionette → second run** | Second eval_result in 30 days | Retained paying customer |

---

## Positioning

> **Story Complete is a spec linter, not a spec editor.**

The authoring surface is the tool the user already has (Claude Desktop, Cursor, VS Code, Obsidian). Story Complete is the validation and integrity layer that sits underneath it. This means:

- No migration cost (keep your editor)
- No new format to learn (Markdown + JSON front-matter = readable anywhere)
- No lock-in risk (universe files are plain text, schema is open source)
- Instant team adoption (PRs are the on-ramp — the GitHub Action is the delivery mechanism)
