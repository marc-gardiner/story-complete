# Investigation: Optimal Format for AI Consumption of Story Complete Universes

**Date**: May 18, 2026  
**Objective**: Determine the single best format for AI systems to interact with Story Complete narrative universes.

---

## Executive Summary

**Recommendation: Unified JSON Structure** (new tool: `tools/serialize.py`)

Create a **single, unified JSON representation per universe** that combines all nodes, explicit graph structure, and full prose in a machine-optimized format designed specifically for AI consumption. This should coexist with (not replace) the existing markdown sources.

This format:
- Preserves complete narrative information
- Makes graph topology explicit and queryable
- Enables efficient context window packing for Claude
- Supports prompt caching (structured data + prose)
- Streams efficiently for large universes
- Remains readable for debugging

---

## Current Format Analysis

### 1. Markdown Source Files (Current)

**What it is**: Each node is a `.md` file with JSON frontmatter + prose.

```markdown
```json
{
  "id": "scene.wolf-challenges-stick-house",
  "type": "scene",
  "primary_character": "character.second-pig",
  "...": "..."
}
```

# Scene: The Wolf Challenges the Stick House

The second challenge...
```

**Strengths**:
- ✓ Human-writable and human-readable
- ✓ Git-friendly (diffs are clean and understandable)
- ✓ Complete prose narrative preserved
- ✓ Structure is transparent
- ✓ Source of truth for narrative content

**Weaknesses for AI**:
- ✗ Requires parsing (JSON extraction + prose extraction)
- ✗ Graph structure is implicit, scattered across files
  - Connection data lives in multiple fields (`primary_character`, `location`, `connections.leads_to`, etc.)
  - Must reconstruct edges by reading every file
- ✗ Template variables (`{{scope.field}}`) require resolution
  - AI must either resolve them or leave them unresolved
  - Prose context-switching (metadata → prose with unresolved tokens)
- ✗ Relationships must be inferred from connection types
- ✗ No universe-wide snapshot for atomic access

**Data Loss Example**: To understand a scene, AI must:
1. Parse the scene's JSON header
2. Follow `primary_character`, `location`, `object` references to read those nodes
3. Follow `connections` references to understand the narrative flow
4. Resolve template variables in the prose by reading referenced nodes again
5. Build a mental model of the graph structure

This is 5+ file reads per scene.

---

### 2. HTML Visualization (Current: `tools/visualize.py`)

**What it is**: Interactive D3.js visualization with embedded JSON.

**How it works**:
1. Reads all markdown nodes
2. Parses and extracts structured data
3. Builds explicit edge list (great for visualization)
4. Compresses prose to first 300 characters
5. Adds X,Y layout coordinates
6. Embeds JSON in JavaScript and renders HTML

**Output JSON structure** (per node):
```json
{
  "id": "character.big-bad-wolf",
  "type": "character",
  "label": "The Wolf",
  "description": "is hungry and persistent. does not hate the pigs — ...",  // TRUNCATED
  "attrs": { /* full JSON header fields */ },
  "preconditions": [],
  "world_change": [],
  "character_state": null,
  "character_state_after": null,
  "emotional_arc": [],
  "x": 1260,    // VISUALIZATION NOISE
  "y": 270      // VISUALIZATION NOISE
}
```

**Strengths**:
- ✓ Excellent for human exploration and understanding
- ✓ Graph structure made explicit (edges array)
- ✓ All data in one document
- ✓ Interactive node selection and highlighting

**Weaknesses for AI**:
- ✗ Prose truncated to 300 characters (loses narrative depth)
- ✗ JSON embedded in JavaScript (not easily extractable)
- ✗ Layout coordinates (x, y) are visualization artifacts, not data
- ✗ Template variables already resolved in prose (but truncated)
- ✗ Requires parsing HTML/JavaScript to extract data
- ✗ Designed for visualization, not programmatic access
- ✗ Not designed for streaming or incremental consumption

**Why this doesn't work for AI**:
- Can't feed compressed 300-char descriptions to Claude; context is lost
- JavaScript embedding means JSON isn't a first-class export
- Layout data pollutes the dataset
- Can't easily extract full prose back out

---

## Format Comparison Matrix

| Property | Markdown | HTML Viz | **Unified JSON** |
|---|---|---|---|
| **Full prose preserved** | ✓ | ✗ (truncated) | ✓ |
| **Graph explicit** | ✗ (implicit) | ✓ | ✓ |
| **Human-readable** | ✓ | ✓ (interactive) | ✓ (jq-friendly) |
| **Machine-readable** | ⚠ (requires parsing) | ⚠ (in JS) | ✓ |
| **Atomic per-universe** | ✗ (multi-file) | ✗ (1 HTML) | ✓ (1 JSON) |
| **Streams efficiently** | ✗ | ✗ | ✓ (JSONL variant) |
| **Template vars resolved** | ✗ (tokens in prose) | ✗ (truncated) | ✓ (optional) |
| **Small enough for caching** | ✗ (multi-file) | ✗ (HTML bloat) | ✓ |
| **Supports prompt caching** | ⚠ (need custom prep) | ✗ | ✓ |
| **Git-friendly** | ✓ | ✗ | ⚠ (large JSON diffs) |

---

## Proposed Solution: Unified JSON Format

### 1. Structure Overview

A single JSON file per universe, containing:

```json
{
  "universe": {
    "id": "universe.three-pigs",
    "type": "universe",
    "version": "1.4",
    "schema_version": "1.4",
    "generated_at": "2026-05-18T12:00:00Z",
    "node_count": 17,
    "edge_count": 97
  },
  "nodes": [
    {
      "id": "character.big-bad-wolf",
      "type": "character",
      "path": "universes/three-pigs/characters/character.big-bad-wolf.md",
      "header": { /* complete JSON frontmatter */ },
      "prose": "is hungry and persistent. does not hate the pigs — is simply a predator...",
      "prose_html": "<p>is hungry and persistent...</p>",
      "sections": {
        "heading": "The Wolf",
        "paragraphs": [...]
      }
    },
    { /* ... more nodes ... */ }
  ],
  "edges": [
    {
      "source": "scene.wolf-challenges-straw-house",
      "target": "character.big-bad-wolf",
      "type": "primary_character",
      "metadata": { /* optional connection metadata */ }
    },
    { /* ... more edges ... */ }
  ],
  "metadata": {
    "schema": { /* reference to meta.schema.yaml */ },
    "connection_types": { /* reference to meta.connection-types.yaml */ },
    "emotion_vocabulary": { /* reference to meta.emotion-vocabulary.yaml */ },
    "timestamps": { /* generation info */ }
  }
}
```

### 2. Key Design Decisions

#### **A. Full Prose is First-Class**

Not truncated, not compressed. The prose is the narrative heart of the system.

**Why**: AI models understand context through narrative. Truncating to 300 chars loses critical emotional tone, setup details, and adversarial cases.

#### **B. Graph Structure is Explicit**

An `edges` array at the top level lists every connection. No inference needed.

**Why**: AI can immediately understand graph topology without file reads. Enables fast traversal, reachability analysis, and context gathering.

#### **C. Template Variables are Resolved (Optional)**

Fields like `{{primary_character.name}}` can be optionally resolved inline.

```json
{
  "id": "scene.wolf-challenges-stick-house",
  "prose": "The second pig has heard what happened...",
  "prose_resolved": "The second pig (character.second-pig) has heard that the Big Bad Wolf (character.big-bad-wolf) destroyed the straw house...",
  "template_map": {
    "{{primary_character.name}}": "character.second-pig",
    "{{secondary_characters.0.id}}": "character.big-bad-wolf"
  }
}
```

**Why**: AI can work with either raw tokens or resolved values depending on the task. Keeps both options available.

#### **D. Metadata is Attached**

Schema definitions, connection types, emotion vocabulary — all embedded for self-sufficiency.

**Why**: AI can validate and understand data without reaching out to external files.

#### **E. Sections are Parsed**

Prose is broken into structured sections (if they exist):

```json
{
  "prose": "full text...",
  "sections": {
    "Setup": "The second pig...",
    "Expected Outcomes": "...",
    "World Change": "..."
  }
}
```

**Why**: AI can focus on specific narrative sections for analysis. Enables fine-grained reasoning about scenes.

---

## Implementation: `tools/serialize.py`

New tool to generate unified JSON from markdown source:

```bash
python tools/serialize.py --universe three-pigs --output /tmp/three-pigs.json
python tools/serialize.py --universe career-compass --output /tmp/career-compass.json
python tools/serialize.py  # all universes
```

**Design**:
1. Reads all `.md` files in a universe (like `visualize.py` does)
2. Parses JSON headers and prose
3. Builds explicit edge list
4. Resolves template variables (optional: `--resolve`)
5. Parses prose into sections
6. Outputs single JSON file (or JSONL for streaming)

**Size estimate** (three-pigs universe):
- 17 nodes, avg 4KB each = ~68KB
- 97 edges, small = ~20KB
- **Total: ~90KB** (easily fits in prompt context)

**For larger universes** (career-compass: 200+ nodes):
- Single JSON: ~1.2MB (fine for caching)
- JSONL variant: Streamable per-node

---

## Use Cases: AI Consumption Patterns

### Pattern 1: Single-Universe Context
AI needs to understand a complete universe for analysis/validation.

**Current** (Markdown):
- Read 200+ files
- Reconstruct graph
- Resolve variables

**With Unified JSON**:
```python
import json
with open('career-compass.json') as f:
    universe = json.load(f)
# All nodes, edges, metadata instantly available
```

### Pattern 2: Scene Analysis
AI needs to reason about a specific scene in narrative context.

**Current** (HTML):
- Extract from JavaScript (lossy)
- Reconstruct relationships
- Work with 300-char description

**With Unified JSON**:
```json
{
  "id": "scene.first-match-encounter",
  "prose": "The user has completed their profile...",
  "sections": {
    "Setup": "...",
    "Expected Outcomes": "..."
  },
  "character": { /* full character object embedded */ },
  "location": { /* full location object embedded */ }
}
```

### Pattern 3: Prompt Caching with Claude
Use structured data for cache_control to optimize token usage.

**With Unified JSON** + `anthropic` SDK:
```python
universe_json = json.load(open('career-compass.json'))
client.messages.create(
  model="claude-opus-4-7",
  system=[
    {
      "type": "text",
      "text": "You are an NSM validator..."
    },
    {
      "type": "text",
      "text": json.dumps(universe_json),
      "cache_control": {"type": "ephemeral"}  # 50% savings on re-reads
    }
  ],
  messages=[...user query...]
)
```

---

## Comparison: What AI Sees

### Scenario: Analyze `scene.first-match-encounter`

**With Markdown (current)**:
1. Read scene file → parse JSON, extract 2KB prose with `{{}}` tokens
2. Read character file → parse, understand character context
3. Read location file → parse, understand setting
4. Read object file → parse, understand capability
5. Manual graph traversal to understand narrative flow
6. **Result**: Fragmented information, must manually wire context

**With HTML Viz (current)**:
1. Extract JSON from JavaScript
2. Get scene data with 300-char description
3. Get character/location/object from `attrs`
4. Understand relationships from edge list
5. **Result**: Graph structure understood, but prose is lossy

**With Unified JSON (proposed)**:
1. Load single JSON file
2. Scene object contains:
   - Full prose (resolved or templated, your choice)
   - Sections pre-parsed
   - Complete character/location/object objects inline
   - Preconditions with full narrative context
   - World change with explanations
3. **Result**: One structured read, complete context, AI-friendly

---

## Recommendations

### 1. **Create `tools/serialize.py`**
- Generates unified JSON per universe
- Options: `--resolve-templates`, `--format jsonl`, `--compact`
- Integrated into test suite (regenerate on validation pass)

### 2. **Update Validation Pipeline**
- After `python nsm/validate.py --test` passes, regenerate `.untracked/{universe}.json`
- Pre-commit hook could warn if universe JSON is stale

### 3. **Document for AI Consumers**
- Add `INTEGRATION.md` with examples
- Show how to load, query, and feed to Claude
- Include prompt caching patterns

### 4. **Do NOT Replace Markdown**
- Markdown remains the source of truth
- Markdown is human-editable
- JSON is derived/generated

### 5. **Keep `visualize.py` as-is**
- Still useful for human exploration
- Can optionally derive from unified JSON (faster rendering)
- No replacement needed

---

## File Format Details

### Full JSON Schema

```typescript
interface Universe {
  universe: {
    id: string;
    type: "universe";
    version: string;
    schema_version: string;
    generated_at: string;
    node_count: number;
    edge_count: number;
  };
  nodes: Node[];
  edges: Edge[];
  metadata: {
    schema: Record<string, any>;          // From meta.schema.yaml
    connection_types: Record<string, any>; // From meta.connection-types.yaml
    emotion_vocabulary: any;
    generated_from_version: string;
  };
}

interface Node {
  id: string;
  type: string;
  path: string;                           // Original .md file
  header: Record<string, any>;            // Full JSON frontmatter
  prose: string;                          // Full prose text
  prose_html?: string;                    // Optional markdown → HTML
  sections?: {
    [section: string]: string;            // Pre-parsed sections
  };
  metadata?: {
    word_count: number;
    generated_at: string;
  };
}

interface Edge {
  source: string;
  target: string;
  type: string;
  metadata?: Record<string, any>;
}
```

---

## JSONL Variant (Optional)

For streaming large universes:

```jsonl
{"type":"universe","id":"universe.career-compass","node_count":245,...}
{"type":"node","id":"character.user","path":"...","header":{...},"prose":"..."}
{"type":"node","id":"scene.first-match","path":"...","header":{...},"prose":"..."}
...
{"type":"edges","data":[...]}
{"type":"metadata","schema":{...}}
```

**Advantage**: Can stream nodes one at a time, load nodes on demand, compress better.

---

## Success Metrics

1. **AI can load universe context in <1 request**: All data available in single JSON file
2. **No template resolution needed**: AI can work with either resolved or raw tokens
3. **Graph analysis is fast**: Edge list enables O(1) lookups and traversal
4. **Prompt caching works**: JSON structure is cacheable with semantic units
5. **Debugging is easy**: JSON is readable and greppable
6. **Generation is fast**: serialize.py runs in <1 second for any universe

---

## Next Steps

1. **Implement `tools/serialize.py`** and test with all five universes
2. **Measure file sizes** to confirm they're practical for prompt injection
3. **Build test prompt** using unified JSON to validate AI can consume it
4. **Update CLAUDE.md** with format guidance
5. **Optionally**: Update `visualize.py` to derive from JSON (cleaner architecture)

---

## Conclusion

The **Unified JSON format is the clear winner** for AI consumption because it:

- Preserves complete narrative information (unlike HTML)
- Makes graph structure explicit (unlike Markdown)
- Fits in prompt context for reasonable-sized universes (unlike multi-file)
- Supports caching strategies (unlike raw Markdown)
- Remains debugging-friendly (unlike binary formats)
- Doesn't replace the markdown source (unlike a format migration)

This is a **new tool**, not a format change. Markdown stays as the source of truth; JSON is the compiled representation for AI consumption.
