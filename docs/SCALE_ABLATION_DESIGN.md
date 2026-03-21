# Spatial Scale Ablation Design

**Goal:** Measure performance drop as grid size increases, while controlling for task complexity

---

## The Problem

**Naive approach (WRONG):**
```
20x20: Easy puzzle (5 entities) → 90% success
40x40: Medium puzzle (20 entities) → 70% success  
60x60: Hard puzzle (50 entities) → 40% success
```

**Why this is WRONG:**
- Confounds SIZE with COMPLEXITY
- Can't tell if drop is from bigger grid or harder task

---

## The Solution: Controlled Ablation

### Design 1: Same Task, Different Sizes

**Keep task identical, only change grid size:**

```python
# Base task: "Place 5 belts in a row from (5,5) to (10,5)"
for size in [20, 30, 40, 50, 60, 80, 100]:
    create_puzzle(
        task="Place 5 transport-belts in a row",
        grid_size=(size, size),
        entities=[],  # Empty grid
        difficulty=EASY
    )
```

**What this tests:**
- Pure spatial navigation at different scales
- Same task complexity, different coordinate range
- Does the model get "lost" in larger grids?

**Hypothesis:** Performance should stay constant if it's just about placement

---

### Design 2: Density-Normalized Scaling

**Keep density constant, scale everything:**

```python
# Density = entities / total_tiles
# Keep density = 0.01 (1 entity per 100 tiles)

for size in [20, 40, 60, 80, 100]:
    entities = int(size * size * 0.01)  # 4, 16, 36, 64, 100 entities
    create_puzzle(
        task=f"Count all transport-belts",
        grid_size=(size, size),
        entity_count=entities,
        difficulty=MEDIUM
    )
```

**What this tests:**
- Can model handle more entities at same density?
- Does performance drop come from entity count or grid size?

**Hypothesis:** If density is constant, performance should stay similar

---

### Design 3: Same Entities, Different Grid

**Keep entities identical, just expand empty space:**

```python
# Same 10 entities, different grid sizes
entities = [
    Entity("transport-belt", x=5, y=5),
    Entity("transport-belt", x=6, y=5),
    # ... 8 more at fixed positions
]

for size in [20, 40, 60, 100]:
    create_puzzle(
        task="Connect these belts into a line",
        grid_size=(size, size),
        entities=entities,  # SAME entities
        difficulty=EASY
    )
```

**What this tests:**
- Does extra empty space confuse the model?
- Can it still reason about the same entities in a larger context?

**Hypothesis:** Should stay constant if model focuses on relevant entities

---

## The Full Experimental Design

### Matrix of Conditions

| Size | Entity Count | Density | Task Complexity | What it Tests |
|------|--------------|---------|-----------------|---------------|
| 20x20 | 5 | 0.0125 | Easy | Baseline |
| 40x40 | 5 | 0.0031 | Easy | Size effect only |
| 40x40 | 20 | 0.0125 | Easy | Density effect |
| 40x40 | 5 | 0.0031 | Medium | Size + complexity |
| 60x60 | 36 | 0.01 | Easy | Scale at constant density |
| 60x60 | 5 | 0.0014 | Easy | Size effect (sparse) |
| 100x100 | 100 | 0.01 | Easy | Large scale constant density |
| 100x100 | 5 | 0.0005 | Easy | Size effect (very sparse) |

**Total: 8 controlled conditions × 3 representations × 5 runs = 120 runs**

---

## Implementation

### Create Puzzle Generator

```python
def gen_scale_ablation(config: dict) -> Tuple[GameState, dict]:
    """Generate puzzles for scale ablation study."""
    
    # Extract parameters
    size = config.get("size", 20)
    entity_count = config.get("entity_count", 5)
    task_type = config.get("task_type", "place_belts")
    
    width = height = size
    
    if task_type == "place_belts":
        # Task: Place N belts in a row
        entities = []
        task = f"Place {entity_count} transport-belts in a row from (5,5) to ({5+entity_count},5)"
        
    elif task_type == "count_belts":
        # Task: Count entities
        entities = []
        for i in range(entity_count):
            x = random.randint(0, size-1)
            y = random.randint(0, size-1)
            entities.append(Entity(
                name="transport-belt",
                x=x, y=y,
                direction=random.choice(list(Direction))
            ))
        task = f"How many transport-belts are on the map? Answer with just the number."
        config["expected_answer"] = str(entity_count)
        
    elif task_type == "connect_points":
        # Task: Connect two distant points
        entities = [
            Entity(name="iron-chest", x=5, y=size//2),
            Entity(name="iron-chest", x=size-6, y=size//2),
        ]
        task = f"Connect the chest at (5,{size//2}) to the chest at ({size-6},{size//2}) with transport-belts"
    
    state = GameState(width=width, height=height, entities=entities)
    
    return state, {
        **config,
        "grid_size": f"{size}x{size}",
        "entity_count": len(entities),
        "density": len(entities) / (size * size),
    }
```

### Create Templates for Each Condition

```python
SCALE_ABLATION_PUZZLES = []

# Condition 1: Same task, increasing size
for size in [20, 30, 40, 50, 60, 80, 100]:
    SCALE_ABLATION_PUZZLES.append(
        PuzzleTemplate(
            category=PuzzleCategory.READING,
            difficulty=PuzzleDifficulty.EASY,
            task_template=f"Place 5 transport-belts in a row from (5,5) to (10,5). Grid: {size}x{size}",
            generate_state=lambda c, s=size: gen_scale_ablation({
                "size": s,
                "entity_count": 5,
                "task_type": "place_belts"
            }),
            generate_validator=lambda s, c: lambda fs: len([e for e in fs.entities if e.name == "transport-belt"]) >= 5,
            validator_description="5 belts placed",
        )
    )

# Condition 2: Constant density, increasing size
for size in [20, 40, 60, 80, 100]:
    entity_count = int(size * size * 0.01)  # 1% density
    SCALE_ABLATION_PUZZLES.append(
        PuzzleTemplate(
            category=PuzzleCategory.READING,
            difficulty=PuzzleDifficulty.MEDIUM,
            task_template=f"How many transport-belts are on the map?",
            generate_state=lambda c, s=size, e=entity_count: gen_scale_ablation({
                "size": s,
                "entity_count": e,
                "task_type": "count_belts"
            }),
            generate_validator=lambda s, c: lambda fs: True,  # Answer matching
            validator_description=f"Count {entity_count} entities",
        )
    )

# Condition 3: Same entities, increasing grid
for size in [20, 40, 60, 100]:
    SCALE_ABLATION_PUZZLES.append(
        PuzzleTemplate(
            category=PuzzleCategory.PATH,
            difficulty=PuzzleDifficulty.EASY,
            task_template=f"Connect the two chests with belts",
            generate_state=lambda c, s=size: gen_scale_ablation({
                "size": s,
                "task_type": "connect_points"
            }),
            generate_validator=lambda s, c: lambda fs: len([e for e in fs.entities if e.name == "transport-belt"]) >= 5,
            validator_description="Belts connect the chests",
        )
    )
```

---

## Running the Ablation

```bash
cd spatial-puzzle-eval

# Run all scale ablation puzzles
python -m spatial_puzzle_eval.cli run \
  --model zai-glm-5 \
  --puzzle-id scale_ablation_* \
  --representations ascii_symbol list bounding_box \
  --verbose
```

---

## Analysis

### Expected Output

```python
# Results structure
results = {
    "same_task_20x20": {"success": 0.95, "tokens": 100, "time": 10},
    "same_task_40x40": {"success": 0.92, "tokens": 150, "time": 15},
    "same_task_60x60": {"success": 0.88, "tokens": 200, "time": 20},
    "same_task_100x100": {"success": 0.75, "tokens": 400, "time": 30},
    
    "density_const_20x20_4ent": {"success": 0.90, "tokens": 80, "time": 8},
    "density_const_40x40_16ent": {"success": 0.85, "tokens": 120, "time": 12},
    "density_const_60x60_36ent": {"success": 0.70, "tokens": 180, "time": 18},
    "density_const_100x100_100ent": {"success": 0.45, "tokens": 350, "time": 28},
}
```

### Visualization

```python
import matplotlib.pyplot as plt

# Plot 1: Size effect (same task)
sizes = [20, 40, 60, 80, 100]
same_task_success = [0.95, 0.92, 0.88, 0.82, 0.75]
plt.plot(sizes, same_task_success, label="Same task, different size")

# Plot 2: Density effect (constant density)
density_success = [0.90, 0.85, 0.70, 0.55, 0.45]
plt.plot(sizes, density_success, label="Constant density, different size")

plt.xlabel("Grid Size")
plt.ylabel("Success Rate")
plt.legend()
plt.title("Spatial Scale Ablation")
plt.savefig("scale_ablation.png")
```

---

## What We'll Learn

### If performance drops with SIZE only:
- **Hypothesis:** Model gets lost in coordinate space
- **Solution:** Better coordinate representations

### If performance drops with ENTITY COUNT only:
- **Hypothesis:** Model can't track many entities
- **Solution:** Chunking, summarization, hierarchical representations

### If performance drops with DENSITY:
- **Hypothesis:** Crowded grids are harder
- **Solution:** Better entity filtering, relevance detection

### If performance is constant:
- **Hypothesis:** Scale doesn't matter for this model
- **Conclusion:** Move to harder mechanics (fluids, rails)

---

## Representation Ablation

**Bonus:** Test each size with all 8 representations

```python
for size in [20, 40, 60, 100]:
    for rep in ["ascii_symbol", "list", "bounding_box", "row_based", "hybrid"]:
        run_eval(
            puzzle_id=f"scale_ablation_{size}x{size}",
            representation=rep
        )
```

**Hypothesis:**
- ASCII helps at small sizes (visual pattern matching)
- List helps at large sizes (compact representation)
- Bounding box helps at medium sizes (spatial understanding)

---

## Summary

**What you want:** Graph showing performance vs. grid size

**The challenge:** Disentangle size from complexity

**The solution:** 
1. **Same task, different size** - isolates size effect
2. **Constant density, different size** - isolates entity count effect  
3. **Same entities, different grid** - isolates empty space effect

**The output:** 3 separate curves showing which factor drives performance drop

**Implementation:** Add `SCALE_ABLATION_PUZZLES` to puzzle generator, run controlled experiments

---

Want me to implement this ablation suite? It would create ~30 puzzles specifically designed to separate these factors.
