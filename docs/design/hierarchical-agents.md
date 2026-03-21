# Hierarchical Agent Architecture for Spatial Eval

**Status:** Design exploration (Step 1 of full Factorio agent)
**Date:** 2025-03-20
**Goal:** Evolve spatial eval into hierarchical agent system for full Factorio

---

## The Vision: Step 1 → Step 10

```
Step 1 (Now):     Spatial puzzles, mock environment, representation testing
Step 2-3:         Real Factorio execution via FLE, simple tasks
Step 4-5:         Multi-step production chains
Step 6-7:         Hierarchical control (planner + executor)
Step 8-10:        Full factory optimization, research planning
```

This doc outlines how the current spatial eval evolves into that future.

---

## Current Architecture (Step 1)

```
┌─────────────────────────────────────────────────────────────┐
│                   Single Agent, Mock Env                     │
│                                                              │
│   Puzzle ──▶ Formatter ──▶ LLM ──▶ Parser ──▶ Mock Env     │
│                                                              │
│   - One-shot or multi-turn                                   │
│   - Mock environment (no real game)                         │
│   - Tests representation quality                             │
└─────────────────────────────────────────────────────────────┘
```

**Limitations:**
- No real execution feedback
- No persistence between puzzles
- Single monolithic agent

---

## Future Architecture (Steps 6-7)

```
┌─────────────────────────────────────────────────────────────┐
│                   Hierarchical Agent System                  │
│                                                              │
│  ┌─────────────┐                                            │
│  │   Planner   │  "Build iron smelting array"              │
│  │  (High-level)│                                          │
│  └──────┬──────┘                                            │
│         │                                                    │
│         ▼ decomposes into subtasks                           │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐         │
│  │  Executor 1 │  │  Executor 2 │  │  Executor 3 │         │
│  │ (Drills)    │  │ (Belts)     │  │ (Furnaces)  │         │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘         │
│         │                │                │                 │
│         └────────────────┴────────────────┘                 │
│                          │                                   │
│                          ▼                                   │
│                   ┌─────────────┐                            │
│                   │   Factorio  │                            │
│                   │   (Real)    │                            │
│                   └─────────────┘                            │
└─────────────────────────────────────────────────────────────┘
```

**Benefits:**
- Planner doesn't need spatial details, just goals
- Executors specialize (drills, belts, power, etc.)
- Better error recovery (subtask granularity)
- Lazy-loaded information via MCP/REPL

---

## Evolution Path

### Phase 1: Spatial Representation (Current)

**Goal:** Find the best representation format

```python
# Test: Can LLM understand and act on spatial state?
puzzle = "Place drill on ore at (5,5)"
state = format_state(game_state, representation="hybrid")
response = llm.call(state)
actions = parse(response)
```

**Metrics:**
- Puzzle success rate per representation
- Token efficiency
- Error types (spatial vs syntax vs logic)

### Phase 2: Real Execution (FLE Integration)

**Goal:** Execute actions in real Factorio

```python
# Connect mock env to real FLE
from fle.env import FactorioInstance

instance = FactorioInstance(address="localhost", tcp_port=27000)
for action in actions:
    result = instance.execute(action)  # Real execution
    if not result.success:
        # Retry with error feedback
        pass
```

**Changes needed:**
- Replace MockEnvironment with FLE adapter
- Handle real game errors (fuel, power, etc.)
- Measure actual throughput, not just placement

### Phase 3: Multi-Step Tasks

**Goal:** Chains of dependent actions

```python
# Task: Build iron plate production
subtasks = [
    "Place 4 drills on iron ore",
    "Place furnaces to receive drill output", 
    "Connect with belts",
    "Add power",
    "Fuel everything",
]
```

**New challenges:**
- State persistence between subtasks
- Dependency ordering
- Partial failure recovery

### Phase 4: Hierarchical Control

**Goal:** Separate planning from execution

```python
# Planner agent (high-level)
plan = planner.call("Build iron plate production: 4 drills, 8 furnaces")
# Returns: [{"task": "drills", "area": (5,5)}, {"task": "belts"}, ...]

# Executor agents (low-level)
for subtask in plan:
    result = executor.call(subtask, current_state)
    current_state = update_state(result)
```

**Benefits:**
- Planner uses compact representation (just entity counts/types)
- Executors use detailed spatial representation
- Better context management

---

## Representation Strategy by Level

| Agent Level | Representation | Why |
|-------------|----------------|-----|
| Planner | Entity counts, zone summaries | Doesn't need positions |
| Area Executor | Bounding boxes, local grids | Mid-detail for placement |
| Tile Executor | Full ASCII/symbol grid | Precise positioning |

This is the key insight: **different agents need different representations**.

---

## MCP/REPL Integration (Future)

Instead of dumping all entity info upfront:

```
Agent: "What's near position (10,10)?"
System: [Returns 5×5 area around (10,10)]

Agent: "Get recipe for iron-plate"
System: [Returns recipe]

Agent: "Place drill facing SOUTH"
System: [Executes, returns result]
```

**Benefits:**
- ~2-3k tokens instead of ~30k
- Lazy-loaded information
- Immediate error feedback

---

## Key Learnings to Carry Forward

From spatial eval to full Factorio:

1. **Hybrid representations** likely best (list + local context)
2. **Direction handling** is tricky - needs explicit training/examples
3. **Collision detection** - bounding boxes help
4. **Multi-turn** better than one-shot for complex tasks
5. **Error recovery** needs structured feedback

---

## Open Questions

1. **Representation for planner**: Pure text or structured (JSON)?
2. **State updates**: Full re-render or incremental?
3. **Error taxonomy**: How to classify failures for learning?
4. **Curriculum**: What order to teach skills?

---

## Next Steps

1. Run baseline spatial eval with multiple models
2. Identify representation winner
3. Design FLE integration layer
4. Implement first real-execution task (simple drill→belt)
5. Add state persistence
