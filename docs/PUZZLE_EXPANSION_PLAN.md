# Puzzle Coverage & Expansion Plan

**Date:** 2025-03-20
**Current Status:** 52 puzzles across 16 categories
**Goal:** Expand to cover full Factorio progression through Green Science

---

## Current Coverage

### 📊 Puzzle Categories

| Category | Count | Description | Coverage |
|----------|-------|-------------|----------|
| **io** | 8 | Drill/furnace/inserter mechanics | ✅ Good |
| **production_chain** | 5 | Multi-step production | ✅ Good |
| **balancer** | 4 | Belt balancing | ✅ Good |
| **bottleneck** | 4 | Throughput analysis | ✅ Good |
| **debugging** | 5 | Find/fix problems | ✅ Good |
| **reading** | 4 | Extract info from state | ✅ Good |
| **smelting** | 3 | Furnace layouts | ⚠️ Limited |
| **underground** | 3 | Underground belt routing | ⚠️ Limited |
| **power** | 3 | Pole coverage/wire reach | ⚠️ Limited |
| **multi_zone** | 3 | Multi-area coordination | ⚠️ Limited |
| **belt_lane** | 3 | Inserter lane logic | ⚠️ Limited |
| **adjacency** | 2 | Place adjacent entities | ⚠️ Limited |
| **path** | 2 | Belt path routing | ⚠️ Limited |
| **layout** | 1 | Space-constrained design | ❌ Minimal |
| **multistep** | 1 | Complex multi-step tasks | ❌ Minimal |
| **pattern** | 1 | Pattern recognition | ❌ Minimal |

**Total:** 52 puzzles

---

## Entity Coverage (Green Science Progression)

### ✅ Currently Covered (9 entities)

| Entity | Used In Puzzles | Factorio Purpose |
|--------|-----------------|------------------|
| `burner-mining-drill` | io, production_chain | Mine ore/coal |
| `stone-furnace` | io, smelting, production_chain | Smelt plates |
| `transport-belt` | Almost all categories | Move items |
| `inserter` | io, belt_lane, debugging | Insert items |
| `iron-chest` | adjacency, storage | Store items |
| `small-electric-pole` | power | Distribute power |
| `underground-belt` | underground | Belt underground |
| `assembling-machine-1` | production_chain | Craft items |
| `pipe` | (limited) | Transport fluids |

### ❌ Missing from Puzzles (12 entities)

| Entity | Factorio Purpose | Priority | Why Needed |
|--------|------------------|----------|------------|
| `iron-plate` | Smelt from iron ore | 🔴 HIGH | Basic material, intermediate product |
| `copper-plate` | Smelt from copper ore | 🔴 HIGH | Basic material, intermediate product |
| `gear-wheel` | Craft from iron plate | 🔴 HIGH | Common intermediate, green science |
| `copper-cable` | Craft from copper plate | 🔴 HIGH | Common intermediate, circuits |
| `electronic-circuit` | Craft from plate + cable | 🔴 HIGH | Essential intermediate, green science |
| `boiler` | Generate steam | 🟡 MEDIUM | Steam power (alternative to solar) |
| `steam-engine` | Generate power | 🟡 MEDIUM | Steam power chain |
| `offshore-pump` | Pump water | 🟡 MEDIUM | Fluid source |
| `stone-brick` | Smelt from stone | 🟢 LOW | Construction material |
| `firearm-magazine` | Craft ammo | 🟢 LOW | Military science (later) |
| `pistol` | Basic weapon | 🟢 LOW | Military (not spatial) |
| `light-armor` | Basic armor | 🟢 LOW | Military (not spatial) |

**Coverage:** 9/21 entities (43%)

---

## Gaps in Puzzle Categories

### 🔴 Critical Gaps

#### 1. **Intermediate Products** (0 puzzles)
Currently no puzzles about:
- Crafting intermediate products (plates, gears, cables, circuits)
- Understanding recipe chains
- Managing material flow through assemblers

**Why Critical:** This is the core of Factorio! You can't build anything without plates, gears, and circuits.

**Suggested Puzzles:**
```
- iron_plate_production: "Place furnace to smelt iron ore into plates"
- gear_wheel_chain: "Connect iron plate source → assembler → gear output"
- circuit_chain: "Build iron + copper → cables → circuits chain"
- ratio_puzzle: "How many gear assemblers to keep up with 1 iron plate furnace?"
```

#### 2. **Fluid Systems** (0 puzzles)
Currently no puzzles about:
- Water pumping and piping
- Oil processing
- Fluid routing

**Why Important:** Steam power, oil processing, and cooling are major systems.

**Suggested Puzzles:**
```
- steam_power_chain: "Build offshore pump → boiler → steam engine chain"
- pipe_routing: "Connect water source to boiler with pipes"
- fluid_storage: "Place storage tank to hold processed oil"
```

#### 3. **Recipe Understanding** (0 puzzles)
No puzzles about:
- What recipes exist
- What ingredients are needed
- What assemblers can craft what

**Suggested Puzzles:**
```
- recipe_ingredients: "What ingredients does electronic circuit need?"
- assembler_recipe: "Place assembler with correct recipe for gear wheel"
- missing_ingredient: "Circuit production stopped, what's missing?"
```

### 🟡 Important Gaps

#### 4. **Science Pack Production** (Limited)
Only 1 green science puzzle, no red science puzzle.

**Current:** `chain_copper_iron_science` (red science), `chain_green_science` (green science)

**Missing:**
- Dedicated red science production line puzzle
- Science pack automation layouts
- Science pack ratio puzzles

#### 5. **Power Systems** (Limited - 3 puzzles)
Only basic pole placement. Missing:
- Steam power chain
- Power consumption calculation
- Power priority (steam vs solar)

#### 6. **Multi-Zone Coordination** (Limited - 3 puzzles)
Need more complex scenarios:
- Mining + smelting + production in separate zones
- Main bus design
- Train loading/unloading

### 🟢 Nice-to-Have Gaps

#### 7. **Layout Optimization** (Minimal - 1 puzzle)
More space-constrained puzzles would be good.

#### 8. **Pattern Recognition** (Minimal - 1 puzzle)
Could have more pattern-based puzzles.

#### 9. **Debugging Complex Systems** (Limited - 5 puzzles)
Could expand to more complex failure modes.

---

## Recommended Puzzle Expansion

### Phase 1: Fill Critical Gaps (Target: +30 puzzles)

#### Intermediate Products (+15 puzzles)
```python
# Basic smelting
gen_smelting_iron_plate_from_ore()
gen_smelting_copper_plate_from_ore()
gen_smelting_steel_from_iron()

# Basic crafting
gen_crafting_gear_from_iron()
gen_crafting_cable_from_copper()
gen_crafting_circuit_basic()

# Chain puzzles
gen_chain_iron_to_gear_intermediate()
gen_chain_copper_to_cable_to_circuit()
gen_chain_full_red_science()
```

#### Fluid Systems (+10 puzzles)
```python
# Water systems
gen_fluid_water_pump_place()
gen_fluid_pipe_connect_pump_to_boiler()
gen_fluid_boiler_steam_output()

# Steam power
gen_power_steam_chain_basic()
gen_power_steam_chain_multiple_engines()
gen_power_water_supply_rate()

# Oil (if going beyond green science)
gen_fluid_oil_refinery_basic()
gen_fluid_petrochem_routing()
```

#### Recipe Understanding (+5 puzzles)
```python
gen_recipe_read_ingredients()
gen_recipe_missing_ingredient_identify()
gen_recipe_assembler_placement_with_recipe()
gen_recipe_crafting_speed_match()
gen_recipe_productivity_bonus()
```

### Phase 2: Expand Existing Categories (+20 puzzles)

#### Production Chain (+5 puzzles)
- Full automation chains
- Ratio puzzles
- Bottleneck identification in chains

#### Smelting (+5 puzzles)
- Steel smelting (5 iron plates)
- Smelting column designs
- Smelting with beacons (advanced)

#### Power (+5 puzzles)
- Steam power optimization
- Solar panel arrays
- Nuclear power (if going beyond green)

#### Multi-Zone (+5 puzzles)
- Main bus with 4+ lanes
- Train station designs
- Mall (general production area) layouts

### Phase 3: Advanced Topics (+20 puzzles)

#### Circuit Network (+10 puzzles)
- Basic wire connections
- Conditions and logic
- Latch circuits
- Memory cells

#### Advanced Logistics (+5 puzzles)
- Bot networks
- Train scheduling
- Belt compression

#### Optimization (+5 puzzles)
- Beacon placement
- Module effects
- Maximum throughput designs

---

## Expansion Strategy

### Option A: Manual Puzzle Writing
**Pros:**
- Full control over puzzle design
- Can target specific failure modes
- High quality

**Cons:**
- Time consuming
- Limited variety
- Hard to scale

**Recommendation:** Use for critical puzzles (intermediate products, fluids)

### Option B: Procedural Generation Templates
**Pros:**
- Fast to generate many variants
- Configurable difficulty
- Easy to scale

**Cons:**
- May lack nuance
- Can generate unsolvable puzzles
- Less targeted

**Recommendation:** Use for variants and scaling

### Option C: AI-Assisted Generation (Phase 7 from ROADMAP)
**Pros:**
- Can generate adversarial cases
- Learns from failure modes
- Scales well

**Cons:**
- Needs validation pipeline
- May generate nonsensical puzzles
- Requires meta-reasoning

**Recommendation:** Use after Phase 5 to stress-test discovered weaknesses

---

## Immediate Next Steps

### Quick Wins (This Week)

1. **Add intermediate product puzzles**
   - Iron plate smelting
   - Copper plate smelting
   - Gear wheel crafting
   - Cable crafting
   - Circuit crafting

2. **Add steam power chain**
   - Offshore pump → pipe → boiler → steam engine
   - This is the alternative to solar power

3. **Expand production_chain category**
   - Add red science automation
   - Add more complex chains
   - Add ratio puzzles

### Medium-Term (Next 2 Weeks)

1. **Create puzzle templates for each missing entity**
   - Use existing generator pattern
   - Add to categories.py
   - Test with a few instances

2. **Add difficulty scaling**
   - TRIVIAL: Single entity placement
   - EASY: 2-3 entity chain
   - MEDIUM: 5-10 entity chain with routing
   - HARD: Multi-zone coordination
   - EXPERT: Optimization with constraints

3. **Validate puzzle solvability**
   - Run each puzzle through GLM-5
   - Check if it can be solved
   - Flag unsolvable puzzles

### Long-Term (Next Month)

1. **Scale to 200+ puzzles**
   - 10+ per category
   - Difficulty distribution
   - Coverage of all green science entities

2. **Implement Phase 7 from ROADMAP**
   - Use coding agent to generate adversarial puzzles
   - Target discovered failure modes
   - Auto-validate solvability

3. **Prepare for FLE integration**
   - Port puzzles to FLE format
   - Test in real Factorio
   - Validate sim2real transfer

---

## Puzzle Template Pattern

Here's the pattern used in `categories.py`:

```python
def gen_smelting_iron_plate(config: dict) -> Tuple[GameState, dict]:
    """Generate iron ore → iron plate puzzle."""
    # Extract config
    width = config.get("width", 20)
    height = config.get("height", 20)
    ore_x = config.get("ore_x", 5)
    ore_y = config.get("ore_y", 5)

    # Create entities
    entities = [
        Entity(name="iron-ore", x=ore_x, y=ore_y, width=2, height=2),
    ]

    state = GameState(width=width, height=height, entities=entities)

    # Return state + populated config
    full_config = {
        **config,
        "ore_position": (ore_x, ore_y),
        "expected_answer": "Place stone-furnace on ore, add fuel",
    }

    return state, full_config

# Register in ALL_PUZZLE_TEMPLATES
PuzzleTemplate(
    category=PuzzleCategory.SMELTING,
    difficulty=PuzzleDifficulty.EASY,
    task_template="Place a furnace to smelt iron ore at ({ore_x}, {ore_y}) into iron plates",
    generate_state=gen_smelting_iron_plate,
    generate_validator=...,
    validator_description="Furnace placed on ore patch, output accessible",
)
```

---

## Questions to Resolve

1. **Should we include items as entities?**
   - Currently puzzles only have buildings/resources
   - Intermediate products (iron-plate, gear-wheel) are items, not buildings
   - Need to decide representation

2. **How to represent recipes?**
   - Recipes aren't physical entities
   - Might need to add to prompt text instead
   - Or add "recipe" field to entities

3. **Fluids vs items?**
   - Fluids have different mechanics (pipes vs belts)
   - Current validator may not handle fluids
   - Need to extend mechanics engine

4. **Beyond green science?**
   - Oil processing (blue science)
   - Advanced circuits (blue/green)
   - Modules and beacons (later game)
   - How far to go?

---

## Success Metrics

### Phase 1 Completion (Target: 82 puzzles)
- [ ] All green science entities covered
- [ ] At least 5 intermediate product puzzles
- [ ] At least 5 fluid system puzzles
- [ ] All categories have 3+ puzzles

### Phase 2 Completion (Target: 102 puzzles)
- [ ] All categories have 5+ puzzles
- [ ] Difficulty distribution: 20% trivial, 30% easy, 30% medium, 15% hard, 5% expert
- [ ] All puzzles validated solvable

### Phase 3 Completion (Target: 200+ puzzles)
- [ ] 10+ puzzles per category
- [ ] Adversarial puzzles targeting failure modes
- [ ] Full green science coverage
- [ ] Basic blue science coverage

---

## Conclusion

**Current state:** Good foundation (52 puzzles) but gaps in critical areas (intermediate products, fluids, recipes)

**Priority:** Fill gaps in intermediate products and fluid systems first

**Strategy:** Manual creation for critical puzzles + procedural templates for scaling + AI generation for adversarial cases

**Timeline:**
- Week 1: Add 30 critical puzzles
- Week 2-3: Add 20 expansion puzzles
- Month 1: Scale to 200+ with AI assistance
