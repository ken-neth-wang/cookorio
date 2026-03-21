# Spatial Eval Learnings

Accumulated findings from running spatial representation evaluations.
Updated after each significant eval run.

---

## Run History

| Run | Date | Model | Pass Rate | Key Finding |
|-----|------|-------|-----------|-------------|
| 1 | TBD | - | - | Baseline pending |

---

## Representation Findings

### What We're Testing

Different ways to represent 2D entity layouts to LLMs:
- Can the model count entities correctly?
- Can it find positions?
- Can it place new entities without collisions?
- Can it trace belt paths?

### Hypotheses to Test

1. **ASCII maps** are intuitive but token-expensive
2. **Entity lists** are compact but require spatial mental rotation
3. **Bounding boxes** help with collision detection
4. **Hybrid** (list + local context) may be best balance
5. **Chunked** representations may help with large maps

---

## Entity Types & Properties

### Size Reference

| Entity | Size | Notes |
|--------|------|-------|
| transport-belt | 1×1 | Has direction |
| inserter | 1×1 | Pickup/drop tiles based on facing |
| chest | 1×1 | No direction |
| burner-mining-drill | 2×2 | Output position based on facing |
| stone-furnace | 2×2 | Input WEST, output EAST |
| assembling-machine | 3×3 | Needs power |
| small-electric-pole | 1×1 | Supply radius 2, wire reach 9 |

### Direction Matters

- Drills output in facing direction
- Inserters pick up behind, drop ahead
- Belts move items in facing direction
- Underground belts: entrance→exit must match direction

---

## Common Failure Modes

(Space for documenting patterns from eval runs)

### Pattern 1: Coordinate Confusion
- Model uses center vs top-left for 2×2 entities
- Half-coordinates (5.5) vs integer (5)

### Pattern 2: Direction Confusion  
- NORTH/SOUTH inverted
- Inserters: pickup vs drop tile mixed up

### Pattern 3: Collision Blindness
- Placing on occupied tiles
- Not accounting for entity width/height

### Pattern 4: Belt Path Tracing
- Losing the path at corners
- Not following direction changes

---

## Per-Category Notes

### Reading Puzzles
- Counting: usually easy
- Position finding: easy with any representation
- Nearest patch: requires distance calculation

### I/O Puzzles
- Drill output position: tricky, depends on facing
- Furnace sides: input WEST, output EAST (simplified)
- Inserter pickup/drop: most common confusion point

### Underground Belt Puzzles
- Max distance: 4 tiles between entrance and exit
- Common error: placing exit too far

### Power Puzzles
- Small pole: radius 2, wire reach 9
- Coverage calculation: Chebyshev distance

---

## Token Efficiency

Rough estimates for a 20×20 map with 15 entities:

| Format | Tokens | Notes |
|--------|--------|-------|
| list | ~200 | Compact |
| bounding_box | ~350 | More coords |
| row_based | ~500 | Grid rows |
| ascii_symbol | ~800 | Visual but expensive |
| hybrid | ~400 | Balance |

---

## Next Steps

1. Run baseline eval with multiple models
2. Identify worst-performing puzzle categories
3. Test representation variants
4. Add harder puzzle types (production chains)
5. Integrate with real Factorio execution
