# How to Add New Puzzles

Quick guide for expanding the puzzle suite.

---

## Quick Start

### 1. Choose a Category

Add to existing category or create new one in `spatial_puzzle_eval/puzzles/base.py`:

```python
class PuzzleCategory(Enum):
    # ... existing ...
    MY_NEW_CATEGORY = "my_new_category"
```

### 2. Write Generator Function

In `spatial_puzzle_eval/puzzles/categories.py`:

```python
def gen_my_puzzle(config: dict) -> Tuple[GameState, dict]:
    """Generate puzzle description."""
    # Extract config
    width = config.get("width", 20)
    height = config.get("height", 20)
    x = config.get("x", 5)
    y = config.get("y", 5)

    # Create entities
    entities = [
        Entity(name="transport-belt", x=x, y=y, direction=Direction.EAST),
    ]

    state = GameState(width=width, height=height, entities=entities)

    # Return state + full config
    full_config = {
        **config,
        "x": x,
        "y": y,
        "expected_answer": "something",
    }

    return state, full_config
```

### 3. Create Validator

```python
def create_my_puzzle_validator(state: GameState, config: dict) -> Callable[[GameState], bool]:
    """Validate that puzzle is solved."""
    target_x = config["x"]
    target_y = config["y"]

    def validator(final_state: GameState) -> bool:
        # Check if puzzle is solved
        for entity in final_state.entities:
            if entity.name == "stone-furnace":
                if entity.x == target_x and entity.y == target_y:
                    return True
        return False

    return validator
```

### 4. Register Template

Add to `ALL_PUZZLE_TEMPLATES` list:

```python
PuzzleTemplate(
    category=PuzzleCategory.MY_NEW_CATEGORY,
    difficulty=PuzzleDifficulty.EASY,
    task_template="Place a stone-furnace at ({x}, {y})",
    generate_state=gen_my_puzzle,
    generate_validator=create_my_puzzle_validator,
    validator_description="Furnace placed at correct position",
    config_schema={
        "x": {"type": "int", "min": 0, "max": 19},
        "y": {"type": "int", "min": 0, "max": 19},
    },
),
```

### 5. Test Your Puzzle

```bash
cd spatial-puzzle-eval

# View puzzle
python -m spatial_puzzle_eval.cli view --puzzle-id my_puzzle_000 --show-formats

# Test with LLM
python -m spatial_puzzle_eval.cli run \
  --model zai-glm-5 \
  --puzzle-id my_puzzle_000 \
  --representations ascii_symbol \
  --verbose
```

---

## Puzzle Ideas

### Missing Critical Puzzles

#### Intermediate Products
```python
# Iron plate smelting
gen_smelting_iron_basic():
    """Place furnace on iron ore patch to produce iron plates."""

# Gear wheel crafting
gen_crafting_gear():
    """Place assembler with gear recipe, connect to iron plate source."""

# Circuit chain
gen_chain_circuit():
    """Build copper → cable → circuit chain."""
```

#### Fluid Systems
```python
# Water pumping
gen_fluid_water_source():
    """Place offshore pump on water to generate water flow."""

# Steam power
gen_power_steam_chain():
    """Connect offshore pump → boiler → steam engine."""
```

#### Recipe Understanding
```python
# Recipe ingredients
gen_recipe_what_needed():
    """What ingredients does [item] need?"""

# Missing ingredient
gen_recipe_missing():
    """Production stopped, identify missing ingredient."""
```

---

## Validation Tips

### Check Placement
```python
def validator(final_state: GameState) -> bool:
    # Check entity exists at position
    for entity in final_state.entities:
        if entity.name == "stone-furnace":
            if entity.x == target_x and entity.y == target_y:
                return True
    return False
```

### Check Chain
```python
def validator(final_state: GameState) -> bool:
    # Check drill → belt → furnace chain exists
    drill = find_entity(final_state, "burner-mining-drill")
    belt = find_entity(final_state, "transport-belt")
    furnace = find_entity(final_state, "stone-furnace")

    # Check positions make sense
    return (drill and belt and furnace and
            adjacent(drill, belt) and adjacent(belt, furnace))
```

### Check Power
```python
def validator(final_state: GameState) -> bool:
    # Check assembler is powered
    assembler = find_entity(final_state, "assembling-machine-1")
    pole = find_entity(final_state, "small-electric-pole")

    if not assembler or not pole:
        return False

    # Check distance (pole supply radius = 2)
    distance = chebyshev_distance(assembler, pole)
    return distance <= 2
```

---

## Common Pitfalls

1. **Forgot to add to ALL_PUZZLE_TEMPLATES**
   - Template won't be registered
   - Puzzle won't appear in eval

2. **Wrong config field names**
   - task_template uses {x} but config has {"pos_x": ...}
   - Will crash on puzzle creation

3. **Validator too strict**
   - Accepts only one exact solution
   - Rejects valid alternatives

4. **Validator too loose**
   - Accepts wrong answers
   - Gives false positives

5. **Unsolvable puzzle**
   - Impossible to solve in max_iterations
   - Validator checks for impossible state

---

## Testing Checklist

- [ ] Puzzle generates without errors
- [ ] Task description is clear
- [ ] Validator accepts correct solution
- [ ] Validator rejects wrong solution
- [ ] Can solve with GLM-5 (or at least reasonable attempt)
- [ ] Difficulty label is accurate
- [ ] All config variations work

---

## Examples

### Simple Placement Puzzle
```python
# Place a belt at a specific position
def gen_place_belt(config):
    x, y = config.get("x", 5), config.get("y", 5)
    entities = []
    state = GameState(width=20, height=20, entities=entities)
    return state, {"x": x, "y": y}

# Validator: Check belt exists at (x,y)
def validate(state, config):
    for e in state.entities:
        if e.name == "transport-belt" and e.x == config["x"] and e.y == config["y"]:
            return True
    return False
```

### Chain Puzzle
```python
# Build drill → furnace chain
def gen_drill_furnace_chain(config):
    entities = [
        Entity(name="iron-ore", x=5, y=5, width=2, height=2),
    ]
    state = GameState(width=20, height=20, entities=entities)
    return state, {}

# Validator: Check drill on ore, furnace nearby, belt between
def validate(state, config):
    drill = find(state, "burner-mining-drill")
    furnace = find(state, "stone-furnace")
    belt = find(state, "transport-belt")
    return drill and furnace and belt and connected(drill, belt, furnace)
```

---

## Resources

- `spatial_puzzle_eval/puzzles/categories.py` - Existing puzzles (52 examples)
- `spatial_puzzle_eval/puzzles/base.py` - Puzzle classes
- `docs/PUZZLE_EXPANSION_PLAN.md` - Full expansion plan
- `ROADMAP.md` - Phase 7: AI-assisted puzzle generation
