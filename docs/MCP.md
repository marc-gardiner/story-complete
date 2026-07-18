# Story Complete — Local MCP Server

`tools/mcp_server.py` wraps the Story Complete validation and serialization
tools as MCP tools for use with Claude Code, Cursor, or any MCP client.

No authentication. No hosted component. Runs against your local universe files.

---

## Prerequisites

```bash
pip install -r requirements.txt
```

---

## Start the server

```bash
python tools/mcp_server.py
```

The server runs over stdio (the MCP default). Claude Code and Cursor manage the
process lifecycle — you do not need to keep a terminal open.

---

## Claude Code configuration

Add this to your project's `.claude/settings.json` (or the global
`~/.claude/settings.json`):

```json
{
  "mcpServers": {
    "story-complete": {
      "command": "python",
      "args": ["tools/mcp_server.py"],
      "cwd": "/absolute/path/to/story-complete"
    }
  }
}
```

Replace `/absolute/path/to/story-complete` with the actual path on your machine.

After saving, restart Claude Code (or run `/mcp` to reload servers). The tools
appear as `story-complete:validate_universe`, `story-complete:serialize_universe`,
etc.

---

## Cursor configuration

Open Cursor → Settings → MCP → Add server:

```json
{
  "name": "story-complete",
  "command": "python tools/mcp_server.py",
  "cwd": "/absolute/path/to/story-complete"
}
```

---

## Available tools

| Tool | Description |
|---|---|
| `list_universes` | List all universe names in the local repository |
| `validate_universe` | Run Pass 1–4 validation; returns JSON with per-pass results and issues |
| `serialize_universe` | Serialize the universe graph to JSON; supports slice modes |
| `export_context` | Export the authoring context package (character states, world state, graph gaps) |
| `get_schema` | Return a meta file from `nsm/` (schema, connection types, reasoning modules) |

### `validate_universe`

```
universe    — universe name (e.g. "career-compass")
as_of       — optional milestone name to filter nodes
perspective — optional tag for scoped overlay filtering
```

Returns JSON:
```json
{
  "universe": "career-compass",
  "overall": "pass",
  "pass_1": "pass",
  "pass_2": "pass",
  "pass_3": "warn",
  "pass_4": "pass",
  "issues": [
    { "node_id": "scene.foo", "pass": 3, "field": "preconditions",
      "severity": "warn", "reason": "..." }
  ]
}
```

### `serialize_universe`

```
universe   — universe name
slice_mode — optional: architecture | ui | gherkin | stakeholder
compact    — optional boolean, default false
```

Returns the full graph JSON (or slice) as a string.

### `export_context`

```
universe — universe name
fmt      — "md" (default) or "json"
```

Returns the authoring context package — suitable for injecting as LLM context.

### `get_schema`

```
schema_file — filename within nsm/ (default: meta.schema.yaml)
              e.g. meta.connection-types.yaml, meta.reasoning-modules.yaml
```

Only `meta.*` files may be requested.

---

## What this does not do

The local server wraps Pass 1–3 deterministic validation, serialization, and
context export. It does not:

- Call an LLM or consume tokens server-side
- Require an API key
- Store universe content remotely

Pass 4 (universe fixture assertions) is included in `validate_universe`. Continuity
validators (`test-continuity`, `architecture-continuity`, `experience-continuity`) are
planned for the hosted API tier (Phase 4).
