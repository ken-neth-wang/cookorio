# Graph-Based Puzzle Validator — Design Doc

**Status:** Proposed
**Date:** 2026-03-20
**Purpose:** Replace shallow entity-count validators with a static connectivity graph that answers "would this factory actually work?"

---

## Problem

The current puzzle validators in `spatial-puzzle-eval` check superficial properties — entity existence, counts, positions. They don't validate whether entities are actually connected in a way that would produce items. An agent could place 2 drills, 2 furnaces, and 5 belts in random locations and "pass" the production chain validator.

We need a validator that answers: **"Is there a valid item flow path from source to sink?"**

---

## Core Idea

Model a Factorio layout as a **directed graph** where:
- **Nodes** = entities + belt segments
- **Edges** = item flow connections (belt-to-belt, inserter transfers, underground teleports)

Validation = **graph reachability query**: "Can iron ore reach the furnace? Can plates reach the assembler?"

No tick simulation, no throughput math, no physics. Pure static analysis — like a compiler checking that all the pipes connect.

---

## Entity Spatial Rules

Every entity has deterministic input/output positions based on its `(x, y, direction, type)`.

### Belt (1x1)
- **Input:** tile behind it (opposite of facing direction)
- **Output:** tile in front of it (facing direction)
- **Lanes:** each belt has a **left lane** and **right lane** (relative to travel direction)
  - Straight: left→left, right→right
  - Turn: lanes remap based on turn direction (lookup table)
- A chain of connected belts forms a **belt segment**

### Inserter (1x1)
- **Pickup:** 1 tile behind it (opposite of facing direction)
- **Drop:** 1 tile in front of it (facing direction)
- Bridges between any two entities/belt segments
- Each inserter = one directed edge in the graph
- Long-handed inserter: pickup/drop 2 tiles instead of 1

### Mining Drill (2x2)
- **Input:** none (produces from ore patch beneath it)
- **Output:** 1 tile in front of it (facing direction), offset from center
  - East: output at (x+2, y)
  - South: output at (x, y+2)
  - West: output at (x-1, y)
  - North: output at (x, y-1)
- Produces item type matching the ore patch it sits on
- *Note: exact output offsets need verification against Factorio wiki*

### Furnace (2x2)
- **No inherent I/O direction** — relies entirely on inserters
- Occupies tiles: (x, y), (x+1, y), (x, y+1), (x+1, y+1)
- Takes: ore + fuel → produces: plates (recipe lookup)

### Assembling Machine (3x3)
- **No inherent I/O direction** — relies entirely on inserters
- Occupies 3x3 tile footprint
- Takes: ingredients per recipe → produces: output item

### Underground Belt (1x1 each, paired)
- **Entrance:** takes items from behind (like a belt), sends them underground
- **Exit:** items emerge, continue in facing direction
- Pairing rule: scan forward from entrance up to `max_distance`, first exit on same axis + same direction = pair
- Greedy nearest-match (if multiple exits, pairs with closest)
- **Both lanes preserved** through the tunnel
- Max distances: transport = 4, fast = 6, express = 8

### Splitter (2x1)
- Splits one belt line into two (or merges two into one)
- Lane mapping: left→left, right→right (with optional filter)
- Occupies 2 tiles perpendicular to belt direction

### Pipe (1x1) — future
- Fluid flow, bidirectional connections to adjacent pipes
- Not needed for initial implementation (no fluid puzzles in Tier 1-2)

---

## Lane Mechanics

Each belt tile carries **two lanes** (left and right, relative to belt travel direction). This matters whenever two different item types share a belt.

### Why Lanes from the Start

Lanes come up constantly in real Factorio builds (smelting arrays, buses, any multi-item setup). Retrofitting is harder than baking in. The cost is ~50-80 extra lines and each belt segment becoming a pair of logical edges.

### Lane Rules

| Scenario | Left Lane | Right Lane |
|----------|-----------|------------|
| Straight belt | Passes through | Passes through |
| Sideload (belt entering from side) | — | Items go to **far lane** from incoming direction |
| Splitter | Left→left | Right→right |
| Underground | Preserved | Preserved |
| Left turn | Outer→left, inner→right (lookup) | — |
| Right turn | (lookup) | — |

*Turn lane remapping needs a lookup table — 4 entries (one per turn direction). Verify against Factorio wiki.*

### When Lanes Matter for Correctness

Lanes affect validation correctness when:
- Two different item types are on the same belt
- Sideloading is used to separate/merge item types
- A puzzle requires specific items to reach specific machines

When only one item type is on a belt, lane tracking is redundant but harmless.

---

## Graph Construction Algorithm

### Step 1: Build Occupancy Grid

```
grid: dict[(x, y)] → Entity
```

Walk all entities, mark every tile they occupy. Check for collisions (two entities on same tile = invalid layout).

### Step 2: Group Belts into Segments

- Find all belt tiles
- Flood fill / chain-follow to group connected belts into segments
- A **segment** is a maximal chain where each belt's output tile is the next belt's position
- Each segment has:
  - `tiles: set[(x, y)]` — all tiles in the segment
  - `start: (x, y)` — first tile (no belt feeding into it)
  - `end: (x, y)` — last tile (feeds into non-belt or nothing)
  - `left_lane: LaneSegment`
  - `right_lane: LaneSegment`
- Handle branches: when a belt feeds into a belt that already has input (merge), split into separate segments sharing a junction node

### Step 3: Pair Underground Belts

For each underground belt entrance:
1. Scan forward in facing direction
2. Up to `max_distance` tiles
3. First exit with same direction = pair
4. Create a teleport edge connecting the two segments (preserving lanes)
5. Unpaired entrances/exits = dead ends (validation warning)

### Step 4: Resolve Inserters

For each inserter:
1. Compute pickup tile: 1 behind (or 2 for long-handed)
2. Compute drop tile: 1 in front (or 2 for long-handed)
3. Look up what entity/segment occupies each tile
4. Create directed edge: `pickup_entity → drop_entity`

### Step 5: Resolve Direct Belt-to-Entity Connections

For belt segment endpoints that feed directly into an entity (drill output onto belt, belt end at a chest, etc.):
- Check if segment end tile is adjacent to / overlaps with an entity
- Create edge accordingly

### Step 6: Assemble Full Graph

Nodes: all entities + belt segments (with lane pairs)
Edges: inserter transfers + belt-to-belt + underground teleports + direct connections
Edge labels: item type (if known from source, e.g., drill on copper ore → copper-ore)

### Step 7: Validate

For each puzzle goal:
- Express as a reachability query: "Is there a path from [source] to [sink] carrying [item type]?"
- Run BFS/DFS on the graph
- Check that recipe requirements are satisfiable (e.g., furnace node has incoming edges for both ore AND fuel)

---

## Validation of the Validator

How do we know the engine itself is correct? Four strategies, in priority order.

### Strategy 1: Unit Tests Against Factorio Rules (Do First)

Hand-craft 30+ small test cases (3x3 to 8x8 grids) with known correct answers.

**Entity rule tests:**
- Belt facing east at (3,3): output tile is (4,3) ✓
- Belt facing east at (3,3): does NOT output to (2,3) ✓
- Inserter facing north at (5,5): picks up from (5,6), drops at (5,4) ✓
- Same inserter rotated 180°: picks up from (5,4), drops at (5,6) ✓
- Mining drill facing east at (2,2): output at (4,2) ✓
- Furnace at (3,3) has no directional I/O ✓

**Connection tests:**
- Belt chain east (3,3)→(4,3)→(5,3): forms one segment ✓
- Belt at (3,3) east, belt at (4,3) north: two segments (direction break) ✓
- Inserter between drill output and furnace: creates valid edge ✓
- Inserter facing wrong way: no valid edge ✓

**Lane tests:**
- Sideload from north onto eastbound belt: items on far (south) lane ✓
- Straight belt: lanes preserved ✓
- Underground: lanes preserved through tunnel ✓

**Underground tests:**
- Entrance east at (2,5), exit east at (5,5), gap=2: valid pair ✓
- Same but gap=6 with transport belt (max=4): fails to pair ✓
- Two entrances, one exit: nearest entrance pairs, other is dead end ✓

**Negative tests (should detect broken layouts):**
- Inserter with no entity at pickup tile: no edge created
- Belt pointing into wall/nothing: dead end
- Overlapping entities: flagged as collision
- Underground belt with no matching exit: flagged as unpaired

### Strategy 2: Community Blueprint Integration Tests (Do Second)

Factorio blueprint strings encode complete layouts. Decode well-known working blueprints and verify the graph says they work.

**Process:**
1. Grab 5-10 blueprints from common community sources:
   - Standard 4-belt smelting array
   - Simple science pack automation
   - Basic ore-to-plate line
   - Underground belt bypass
   - Splitter balancer
2. Decode blueprint string → entity list (Factorio uses base64-encoded, zlib-compressed JSON)
3. Run through graph builder
4. Assert: graph shows valid paths from all sources to all sinks

**Mutation testing:**
- Take a working blueprint
- Delete one inserter → graph should show a broken path
- Rotate one belt 180° → path should disconnect
- Move a drill off the ore patch → source should produce nothing

This gives high confidence because these are real builds verified by the community.

### Strategy 3: Property-Based / Fuzz Testing (Do Third)

Generate random layouts and check invariants that must always hold, regardless of layout.

**Invariants:**
- An inserter with no entity at its pickup tile MUST NOT create a valid edge
- A belt facing east MUST NOT connect to a tile to its west
- Underground pairs MUST be on the same axis
- Underground pairs MUST be within max distance
- No two entities can occupy the same tile
- Every edge in the graph MUST trace back to a spatial rule (no phantom connections)
- The occupancy grid entity count MUST equal sum of all entity footprint tiles
- A completely empty grid MUST produce an empty graph

**Approach:**
- Use a fuzzer (e.g., Hypothesis for Python) to generate random placements
- Assert invariants hold for every generated layout
- Any invariant violation = bug in the engine

### Strategy 4: Validate Against Real Factorio / FLE (Do with Phase 8)

The gold standard. Build the same layout in both the graph engine and in a running Factorio instance.

**Process:**
1. Curate 30-50 layouts spanning each mechanic
2. For each layout:
   - Run through graph engine → "should work" / "should not work"
   - Build in Factorio (or FLE) → observe actual item flow
3. Compare: does the graph engine agree with reality?
4. Any disagreement = bug in the engine (or a mechanic we didn't model)

**This is exactly Phase 8 of the roadmap** — sim2real validation. The graph engine validation is a natural byproduct.

**What to watch for:**
- Edge cases in drill output positioning
- Turn lane remapping (most common source of sim/real divergence)
- Splitter priority/filter mechanics
- Inserter stack size effects (shouldn't matter for connectivity, but worth checking)

---

## Scope & Phasing

### Phase 1 (build now)
- Entities: belt, inserter, mining drill, furnace
- Features: occupancy grid, belt segments (with lanes), inserter edges, graph reachability
- Validation: unit tests + 2-3 community blueprints
- Skip: pipes, fluids, splitters, assemblers, circuits

### Phase 1.5 (add when puzzles need them)
- Entities: assembling machine, underground belt, splitter
- Features: underground pairing, splitter edges
- Validation: more community blueprints

### Later (Phase 8+)
- Entities: pipes, pumps, boilers, steam engines
- Features: fluid flow graph, throughput estimation
- Validation: real Factorio comparison

---

## Open Questions

1. **Exact drill output offsets** — need to verify against wiki for all 4 directions
2. **Turn lane remapping table** — need to verify the exact left/right swap rules
3. **Splitter priority mechanics** — do we need to model input/output priority for correctness?
4. **Long-handed inserter** — is it always exactly 2 tiles, or does it vary?
5. **Blueprint string format** — need to confirm decoding approach (base64 → zlib → JSON)
6. **How to handle the existing puzzle format** — the current `GameState` / `Entity` classes in `spatial-puzzle-eval` need to feed into this graph builder. Adapter or rewrite?

---

## Success Criteria

The graph validator is correct when:
- [ ] All unit tests pass (30+ cases covering each entity rule)
- [ ] 5+ community blueprints validate correctly (and break correctly when mutated)
- [ ] Property-based tests find no invariant violations over 10,000 random layouts
- [ ] (Phase 8) Agreement with real Factorio on 30+ curated layouts

The graph validator is *useful* when:
- [ ] It catches layouts that the current count-based validators miss (false passes)
- [ ] It accepts valid layouts that have different structure than the "expected" solution
- [ ] It runs in <100ms per puzzle (no simulation overhead)
