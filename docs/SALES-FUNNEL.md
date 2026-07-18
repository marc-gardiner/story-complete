# Story Complete — Sales Funnel

Acquisition, activation, conversion, and retention model for Story Complete.  
Derived from [ROADMAP.md](ROADMAP.md) and [PRINCIPLES.md](PRINCIPLES.md).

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
        E2["🔄 Validation in CI\nGitHub Action added to repo\n(primary distribution channel)"]
        E3["👥 Team authoring\nMultiple contributors, shared schema"]
        E4["📤 Serialized export\nuniverse.json consumed by AI agents"]
    end

    subgraph CONVERSION["④ CONVERSION — the Continuity moment"]
        C1["🚦 Implementation ships\nCode written against the spec"]
        C2["❓ Does it match the spec?\nWant conformance evidence"]
        C3["🔑 Get API key\nHosted validation + Continuity"]
        C4["📋 continuity report\ntest + architecture + experience validated"]
    end

    subgraph RETENTION["⑤ RETENTION — flywheel"]
        R1["📊 eval_result nodes\nImmutable run records written back to universe"]
        R2["🔁 Spec–impl loop\nEach sprint: update spec → validate → Continuity"]
        R3["🏢 Portal + team expansion\nAPI key mgmt, usage dashboard, more universes"]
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

The gate between free and paid is precisely defined by one rule: **any server-side token consumption is a paid feature.**

| Tier | Auth | What you get | Who pays the compute? |
|---|---|---|---|
| **Local / Open Source** | None | Pass 1–3 validation, serialization, context export — runs against local files | You (your machine) |
| **Hosted API (free quota)** | API key | Same via REST API or MCP against hosted universe content | Story Complete (validator only — near zero per call) |
| **Hosted API (paid)** | API key + paid tier | Pass 4 reasoning modules + Continuity conformance reports | Story Complete (Anthropic API cost, passed through subscription) |

**Conversion trigger**: The moment the user wants a continuity report — conformance evidence that their implementation matches their spec — they cross the gate. There is no node limit, universe limit, or validation-call limit on the free tier. The only gate is which operations consume server-side LLM compute.

---

## Channel Strategy

```mermaid
graph LR
    subgraph FREE["Free channels — self-serve, no sales motion"]
        MCP["MCP Server\n(open source)\nLocal dev: validate, serialize,\nexport_context, get_schema"]
        CLI["CLI / validate.py\nLocal dev + git hooks\nNo signup required"]
        GHA["GitHub Action\n★ Primary distribution channel ★\nAuthors add one workflow file;\nAPI key stored as GitHub secret;\nvalidation runs server-side on every PR"]
    end

    subgraph PAID["Paid (API key required)"]
        CONT["continuity reports\ntest + architecture + experience\nconformance — callable via\nMCP, REST API, or GitHub Action"]
        PORTAL["Universe Portal\nAdmin dashboard:\nAPI key mgmt · usage · history\ncontinuity report browser"]
    end

    MCP -->|"Continuity moment"| CONT
    CLI -->|"team CI need → GitHub Action"| GHA
    GHA -->|"Continuity moment"| CONT
    CONT --> PORTAL
```

**Why the GitHub Action is the primary channel**: authors reference `uses: marc-gardiner/story-complete-action@v1` in one workflow file. Their universe files are sent to the hosted MCP server per call (stateless). Validation logic never runs on their machine. This is the adoption surface — not an Obsidian plugin, not a web app.

---

## Activation Metrics (leading indicators)

| Stage | Signal | Target |
|---|---|---|
| **Discovery → Install** | MCP server installs / week | — |
| **Install → First validation** | First `validate_universe` call | < 10 min from install |
| **First validation → 10 nodes** | Universe size at D+7 | > 10 nodes = retained |
| **10 nodes → GitHub Action added** | Action appears in repo `.github/workflows/` | High-intent signal |
| **Action → API key issued** | First hosted API call | Conversion (free tier) |
| **API key → Continuity request** | First `continuity_*` MCP tool call | Conversion (paid tier) |
| **Continuity → second run** | Second eval_result in 30 days | Retained paying customer |

---

## Positioning

> **Story Complete is a spec linter, not a spec editor.**

The authoring surface is the tool the user already has (Claude Desktop, Cursor, VS Code, plain markdown). Story Complete is the validation and integrity layer underneath it — never an authoring tool. This means:

- No migration cost (keep your editor)
- No new format to learn (Markdown + JSON front-matter = readable anywhere)
- No lock-in risk (universe files are plain text, schema is open source)
- Instant team adoption (PRs are the on-ramp — the GitHub Action is the delivery mechanism)
