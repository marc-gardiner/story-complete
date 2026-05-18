# CMS Persistence Layer Analysis

**Question**: If we want to build a "Universe Design" CMS with JSON as persistence, does JSON hold up?

**Answer**: Not as the sole persistence layer. But a **hybrid markdown + JSON architecture** is better than JSON alone.

---

## Why JSON Fails as CMS Persistence

### 1. Concurrent Write Problem

Single monolithic JSON file = **only one writer at a time**.

**Scenario**: Two editors open the universe, each edits a different node.
- Editor A: Updates `character.user` (adds a field)
- Editor B: Updates `scene.first-match` (updates description)
- One saves first, the other overwrites all changes

**Solutions that don't work with JSON**:
- Locking: Slow, blocks other editors
- Last-write-wins: Silent data loss (worst case)
- Operational transformation: Complex, designed for text (not structured JSON)
- CRDT: Overkill and still fragile for partial updates

### 2. Partial Update Problem

CMS = **constant small edits**, not "rewrite everything".

**Scenario**: Editor changes one field in one scene.
- Current flow: Load entire universe JSON (~1.2MB), change one field, save entire file
- Problem: Merge conflicts, transaction logs, change auditing all become nightmares
- Risk: Network failure mid-save = entire universe corrupted

**SQL/Git handle this**: Transactions, atomic writes, rollback. JSON on disk doesn't.

### 3. Transaction & Rollback Problem

CMS needs: "Save this, or undo if validation fails."

**With JSON file**:
- No atomic transactions across nodes
- Rollback = manage separate backup files (fragile)
- Change history = maintain parallel JSON snapshots (storage bloat)

### 4. Validation & Consistency Problem

Schema violations happen during editing. CMS must catch them.

**With JSON**:
- Save happens, then validation runs, then... what? Delete the file? Confusing UX.
- Can't guarantee "if it saved, it's valid" (database guarantee)

### 5. Audit & Version Control Problem

CMS editors want to see who changed what, when, why.

**With JSON**:
- No built-in change tracking
- Git history is noisy (entire file changed for one field)
- Blame/annotation per-field is impossible

---

## What a Universe Design CMS Needs

A proper CMS for narrative design requires:

| Requirement | Why | JSON Capability |
|---|---|---|
| **Concurrent editing** | Multiple teams work simultaneously | ✗ Single file = serialized |
| **Atomic per-node updates** | Save one character, not the whole universe | ✗ Must rewrite entire file |
| **Change tracking** | "Who changed this scene? When? Why?" | ✗ No audit trail in JSON |
| **Rollback** | Undo last change, or revert to point-in-time | ✗ Snapshots only |
| **Validation before save** | Prevent contradictions, broken refs | ✗ Happens post-save |
| **Soft deletes** | Undo capability for deleted nodes | ✗ Delete = gone |
| **Draft/publish workflow** | Preview before going live | ✗ No state separation |
| **Conflict resolution** | Two editors touch the same node | ✗ Last-write-wins only |
| **Access control** | Not all editors can edit all nodes | ✗ File-level only |

---

## Proposed Architecture: Markdown + JSON Hybrid

### The Insight
You already have the perfect CMS persistence layer: **markdown files with git backing**.

```
Editing Flow:
  User ─→ CMS UI ─→ Update Markdown File ─→ Validate ─→ Commit/Rollback
                           ↓
                      Git History
                      (audit trail)
                           ↓
                      serialize.py
                           ↓
                     Unified JSON
                    (AI consumption)
```

### 1. Markdown Remains Persistence

**Why**:
- Git handles concurrency, rollback, history, blame
- One file per node = atomic updates
- Markdown is human-readable (CMS UI can show it)
- Already works with version control

**CMS just**: Read markdown → parse JSON → validate → write markdown → commit.

### 2. JSON Becomes Derived

**Why**:
- Optimized read view for AI (not persistence)
- Generated after validation passes
- Can be cached, regenerated, discarded
- No write-through needed

**Workflow**:
1. Editor saves node via CMS
2. CMS writes markdown file
3. Validator runs (Pass 1-3)
4. If valid: run `serialize.py` to update universe JSON
5. If invalid: reject save, show errors to editor

### 3. Git is the Transaction Log

**Why**:
- Git commits are atomic
- Full history/blame per file
- Rollback is `git revert`
- Branching for workflows

**Example**:
```bash
# Editor creates branch for "new character arc"
git checkout -b feature/new-character-arc

# CMS operations become commits
git commit -m "feat(character): add character.new-protagonist"
git commit -m "fix(scene): update preconditions in scene.first-encounter"

# Review → merge
git merge feature/new-character-arc

# JSON regenerated post-merge
python tools/serialize.py
```

---

## CMS Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                      Universe Design CMS                     │
│  (Web UI for editing characters, scenes, stories, etc.)     │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ↓
        ┌─────────────────────────────────────┐
        │  Markdown File System (Persistence) │
        │                                     │
        │  universes/{name}/characters/      │
        │  universes/{name}/scenes/          │
        │  universes/{name}/stories/         │
        │  universes/{name}/objects/         │
        │  universes/{name}/locations/       │
        │  universes/{name}/rules/           │
        └─────────────────────────────────────┘
                    │       ↑
                    │       │
         write.md   │       │ read.md
                    │       │
                    ↓       │
        ┌─────────────────────────────────────┐
        │     NSM Validator (Pass 1-3)        │
        │                                     │
        │  - Schema validation                │
        │  - Reference resolution             │
        │  - Graph integrity                  │
        │  - Coverage rules                   │
        └─────────────────────────────────────┘
                    │
          if valid, pass
                    │
                    ↓
        ┌─────────────────────────────────────┐
        │    serialize.py (Generate JSON)     │
        │                                     │
        │  Reads all .md files                │
        │  Builds unified JSON                │
        │  Writes {universe}.json             │
        └─────────────────────────────────────┘
                    │
                    ↓
        ┌─────────────────────────────────────┐
        │   Unified JSON (Read-Optimized)     │
        │                                     │
        │  {universe}.json (1.2MB)            │
        │  Used by: AI, analysis tools        │
        │  Generated after each valid save    │
        └─────────────────────────────────────┘
                    │
                    ↓
           (Feed to Claude, etc.)
```

---

## How This Solves CMS Requirements

### Concurrent Editing ✓

Two editors, two nodes:

```
Editor A (branch feature/char-update):
  git checkout -b feature/char-update
  CMS UI: Edit character.user
  → Write character.user.md
  → Validate (Pass 1-3)
  → Commit "feat(character): add backstory fields"

Editor B (branch feature/scene-fix):
  git checkout -b feature/scene-fix
  CMS UI: Edit scene.first-match
  → Write scene.first-match.md
  → Validate (Pass 1-3)
  → Commit "fix(scene): clarify preconditions"

Both merge to main without conflicts (different files).
```

**Git handles it.**

### Atomic Updates ✓

Each node is one file.

```markdown
# Save character.user.md (one file, atomic)

CMS writes → markdown parser validates → git commit → success/fail at file level
```

No "partial universe corruptions."

### Change History & Blame ✓

```bash
git log --follow universes/career-compass/characters/character.user.md
git blame universes/career-compass/scenes/scene.first-match.md
```

**Git handles it.**

### Rollback ✓

```bash
# "Undo last change to this character"
git revert HEAD -- universes/career-compass/characters/character.user.md

# Or: "Show me this file as of 2 weeks ago"
git show 2.weeks.ago:universes/career-compass/characters/character.user.md
```

**Git handles it.**

### Validation Before Save ✓

```python
# CMS server-side logic
def save_node(node_id: str, new_content: dict) -> tuple[bool, str]:
    # Write markdown
    write_markdown_file(node_id, new_content)
    
    # Run validator
    issues = run_pass1_and_pass2(node_id)
    
    if issues:
        # Rollback the write
        git.restore(node_id)
        return False, "Schema violation: ..."
    
    # Run full graph validation
    all_issues = run_pass3()
    if any(i.severity == "block" for i in all_issues):
        git.restore(node_id)
        return False, "Graph broken: ..."
    
    # Valid! Commit and regenerate JSON
    git.commit(f"Update {node_id}")
    regenerate_universe_json()
    return True, "Saved"
```

### Draft/Publish Workflow ✓

Use git branches as draft state:

```
Main branch = published universe
  └─ feature/new-arc (draft)
       └─ feature/new-arc-character (draft PR)
            (All validation runs automatically on PR)
            (Merge to main = publish)
```

---

## JSON Role: Caching & Optimization

JSON becomes a **read-optimized cache**, not persistence:

```
                        ┌─────────────────────┐
                        │  Universe JSON      │
                        │  (Cached View)      │
                        │                     │
                        │  Regenerated:       │
                        │  - After each valid │
                        │    node save        │
                        │  - Before release   │
                        │  - On demand        │
                        └─────────────────────┘
                               ↑
                        Used by:
                        ├─ AI analysis tools
                        ├─ Claude (with caching)
                        ├─ Graph visualization
                        ├─ Reporting
                        └─ Third-party integrations
```

**Key properties**:
- Never written to directly (read-only view)
- Can be deleted/regenerated anytime
- Optimized for AI consumption, not editing
- Enables prompt caching (stable artifact)

---

## Implementation: CMS Server Pseudocode

```python
from fastapi import FastAPI, HTTPException
import json
from pathlib import Path
import subprocess

app = FastAPI()

@app.post("/api/nodes/{node_id}")
async def save_node(node_id: str, payload: dict):
    """Save a node to markdown, validate, regenerate JSON."""
    
    path = get_markdown_path(node_id)
    original_content = path.read_text() if path.exists() else None
    
    try:
        # Write markdown
        write_markdown(path, payload['header'], payload['prose'])
        
        # Validate
        issues = run_validator(node_id)
        if any(i.severity == "block" for i in issues):
            raise ValidationError(issues)
        
        # Commit
        subprocess.run(['git', 'add', str(path)])
        subprocess.run(['git', 'commit', '-m', f'Update {node_id}'])
        
        # Regenerate JSON
        regenerate_universe_json(node_id.split('.')[1])
        
        return {"status": "ok", "node_id": node_id}
        
    except ValidationError as e:
        # Rollback markdown
        if original_content:
            path.write_text(original_content)
        else:
            path.unlink()
        subprocess.run(['git', 'restore', str(path)])
        
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/nodes/{node_id}/history")
async def get_node_history(node_id: str):
    """Get git history for this node."""
    path = get_markdown_path(node_id)
    result = subprocess.run(
        ['git', 'log', '--oneline', str(path)],
        capture_output=True, text=True
    )
    return {"history": result.stdout.split('\n')}

@app.post("/api/nodes/{node_id}/revert")
async def revert_node(node_id: str, commit: str):
    """Revert to a specific commit."""
    path = get_markdown_path(node_id)
    subprocess.run(['git', 'revert', commit, '--', str(path)])
    regenerate_universe_json(node_id.split('.')[1])
    return {"status": "ok"}
```

---

## Benefits of Markdown + JSON Hybrid

### For Humans (CMS Users)
- ✓ Familiar git branching/merging (code-like workflow)
- ✓ Full undo/history available
- ✓ Can edit markdown directly if needed
- ✓ No lock-in to proprietary CMS
- ✓ Easy to backup/migrate (just git)

### For AI Systems
- ✓ Unified JSON view (easy to load and cache)
- ✓ Complete prose preserved (unlike truncated versions)
- ✓ Graph structure explicit (no inference needed)
- ✓ Stable artifact for prompt caching
- ✓ Semantic versioning (git tags = universe versions)

### For Operations
- ✓ No database dependency (just filesystem + git)
- ✓ Built-in audit trail (git history)
- ✓ Easy to scale (git is distributed)
- ✓ Rollback is git-native (instant)
- ✓ Disaster recovery is trivial (clone repo)

### For Integration
- ✓ CMS and CLI tools coexist (no exclusive lock)
- ✓ Validator works pre-commit
- ✓ Flexible branching (try ideas without merging)
- ✓ Open format (not locked to one tool)

---

## What JSON Should NOT Be

### ❌ Write-Through Cache

```python
# DON'T DO THIS:
def save_node(node):
    update_markdown()  # Write
    update_json()      # Write again (duplicated state)
    # Now you have two sources of truth
```

### ❌ Locking Mechanism

```python
# DON'T DO THIS:
def lock_universe_for_editing():
    lock_universe.json()
    # Serializes all editors (defeats the purpose)
```

### ❌ Transaction Coordinator

```python
# DON'T DO THIS:
def save_multiple_nodes(nodes):
    for node in nodes:
        update_json_universe()  # Partial writes
    # Corruption risk if network fails mid-loop
```

---

## Recommended Flow for CMS

### 1. User edits via UI
CMS loads markdown, parses JSON header, shows rich UI forms.

### 2. User saves
CMS validates input, writes markdown file.

### 3. Server validates
NSM validator runs (Pass 1-3). If invalid, rollback and show errors.

### 4. Git commit
If valid, `git add` + `git commit`.

### 5. Regenerate JSON
Run `serialize.py` to update universe.json (for AI consumption).

### 6. Broadcast updates
Optional: websocket event to other editors ("universe.json updated").

```
UI Save Button
      ↓
Validate input (client-side)
      ↓
POST /api/nodes/{id}
      ↓
Write markdown
      ↓
Run NSM validator
      ↓
If valid: git commit
      ↓
Run serialize.py
      ↓
Return 200 OK
      ↓
UI: "Saved"
      ↓
Broadcast to other clients: "Node updated"
```

---

## When You'd Need a Database

Add a database **only if**:

- You have 10,000+ nodes (markdown files still fine, but git operations slow)
- You need sub-millisecond response times (markdown I/O adds latency)
- You need complex queries ("all scenes where character X appears AND emotion = fear") without loading entire universe
- You have 100+ concurrent editors on same node (rare in narrative design)

**For now**: Markdown + Git + JSON is sufficient and far simpler.

---

## Final Answer

**Does JSON hold up as CMS persistence?**

No. But **markdown + git + JSON (derived)** is superior to JSON-only:

| Aspect | JSON Only | Markdown + Git + JSON |
|---|---|---|
| **Persistence** | Fragile | ✓ Git handles it |
| **Concurrency** | Single writer | ✓ Git branches |
| **Atomicity** | Whole file | ✓ Per-node files |
| **Rollback** | Snapshots | ✓ Git history |
| **Audit trail** | Manual | ✓ Git blame/log |
| **AI optimization** | Still needed | ✓ Derived JSON |
| **Complexity** | Medium | Low (Git does heavy lifting) |

**The architecture**: Markdown is the persistence layer (with git backing). JSON is the AI-optimized, read-only derived view. This is similar to how you have markdown → HTML visualization; now you'll have markdown → JSON for AI.

This gives you **all CMS benefits with minimal complexity** because you're leveraging git (which was built for exactly this problem).
