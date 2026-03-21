# Factorio Spatial Reasoning Progression Framework

**Goal:** Design puzzles that scaffold from trivial placement to rocket launch complexity

---

## The Big Picture: Factorio Tech Tree

```
RED SCIENCE (Automation basics)
├── Mining drill → Belt → Furnace
├── Basic inserters
├── Simple assemblers
└── Steam power basics

GREEN SCIENCE (Intermediate automation)
├── Electronic circuits (multi-input)
├── Advanced inserters
├── Long belt lines
└── Oil processing basics

MILITARY SCIENCE (Defense)
├── Wall layouts
├── Turret coverage
└── Ammo production chains

BLUE SCIENCE (Advanced processing)
├── Oil refining (fluids!)
├── Sulfur processing
├── Plastic production
└── Advanced circuits

PRODUCTION SCIENCE (Efficiency)
├── Rail networks
├── Train stations
├── Modules
└── Beacons

UTILITY SCIENCE (High-tech)
├── Robot networks
├── Nuclear power
├── Satellite production
└── Rocket components

SPACE SCIENCE (Endgame)
├── Rocket silo placement
├── Launch automation
└── Space science processing
```

---

## Spatial Reasoning Skill Tree

### Tier 1: Single Entity Placement (Trivial)
**Concepts:** Understanding coordinates, basic placement
**Entities:** Belts, chests, poles

**Puzzle types:**
- Place belt at (5, 5)
- Place 3 belts in a row
- Place pole to power machine

**Board size:** 10x10
**Entity count:** 1-5
**Difficulty:** 1

---

### Tier 2: Simple Chains (Easy)
**Concepts:** Input → Output connections
**Entities:** Drills, furnaces, belts, inserters

**Puzzle types:**
- Drill → Belt → Chest
- Place inserter to move items
- Connect drill output to furnace

**Board size:** 15x15 to 20x20
**Entity count:** 3-10
**Difficulty:** 2

---

### Tier 3: Multi-Machine Production (Medium)
**Concepts:** Production chains with multiple steps
**Entities:** Assemblers, multiple input types

**Puzzle types:**
- Iron plate → Gear wheel chain
- Copper plate → Cable → Circuit chain
- Smelt 3 ores simultaneously
- Balance 2 drill outputs into 1 belt

**Board size:** 25x25 to 30x30
**Entity count:** 10-20
**Difficulty:** 3

---

### Tier 4: Science Pack Automation (Hard)
**Concepts:** Complete automation chains
**Entities:** Complex multi-input assemblers

**Puzzle types:**
- Red science from ore to pack
- Green science automation
- Dual science production (red + green)
- Add power to existing setup

**Board size:** 40x40 to 50x50
**Entity count:** 20-40
**Difficulty:** 4

---

### Tier 5: Fluid Processing (Expert)
**Concepts:** Pipes, fluids, multi-step chemistry
**Entities:** Pumps, pipes, refineries, chemical plants

**Puzzle types:**
- Water → Steam power chain
- Oil refining: Crude → Petroleum/Sulfur/Lubricant
- Sulfuric acid production
- Plastic from petroleum + coal

**Board size:** 50x50 to 60x60
**Entity count:** 30-50
**Difficulty:** 4-5

---

### Tier 6: Rail Networks (Expert)
**Concepts:** Long-distance transport, train logic
**Entities:** Rails, signals, train stops, cargo wagons

**Puzzle types:**
- Build 2-track main line
- Design train station with loading/unloading
- Signal placement for intersections
- Create rail loop with multiple stations

**Board size:** 100x100
**Entity count:** 50-100
**Difficulty:** 5

---

### Tier 7: Robot Networks (Expert)
**Concepts:** Logistic networks, coverage areas
**Entities:** Roboports, logistic chests, construction bots

**Puzzle types:**
- Design roboport coverage for area
- Setup requester/provider network
- Automated construction zone
- Bot-based mall layout

**Board size:** 60x60 to 80x80
**Entity count:** 40-80
**Difficulty:** 5

---

### Tier 8: Nuclear Power (Expert)
**Concepts:** Heat pipes, turbines, uranium processing
**Entities:** Reactors, heat exchangers, turbines, centrifuges

**Puzzle types:**
- 2-reactor nuclear setup
- Heat pipe routing
- Uranium processing chain
- Steam buffer design

**Board size:** 80x80
**Entity count:** 60-100
**Difficulty:** 5

---

### Tier 9: Rocket Production (Master)
**Concepts:** Extreme complexity, all systems integrated
**Entities:** Rocket silo, all component production

**Puzzle types:**
- Build satellite from scratch
- Rocket part automation chain
- Complete space science setup
- Launch automation system

**Board size:** 200x200
**Entity count:** 200-500
**Difficulty:** 5

---

## Progression Design Principles

### 1. **Scaffold Complexity**
Each tier introduces ONE new concept:
- Tier 1: Placement
- Tier 2: Connection
- Tier 3: Multi-step
- Tier 4: Complete chains
- Tier 5: Fluids (new mechanic)
- Tier 6: Rails (new scale)
- Tier 7: Bots (new mechanic)
- Tier 8: Nuclear (new mechanic)
- Tier 9: Integration (all together)

### 2. **Increase Board Size Progressively**
- Tier 1-2: 10x10 to 20x20 (learn basics)
- Tier 3-4: 30x30 to 50x50 (production chains)
- Tier 5-6: 60x60 to 100x100 (fluids, rails)
- Tier 7-8: 80x80 to 100x100 (complex systems)
- Tier 9: 200x200 (full factory)

### 3. **Density Scaling**
- Tier 1-2: Sparse (easy to see patterns)
- Tier 3-4: Medium density (need planning)
- Tier 5-6: Dense (complex routing)
- Tier 7-9: Very dense (all space used)

### 4. **Prerequisite Checking**
Before Tier N+1, must demonstrate competence in Tier N:
- Can solve 80% of tier puzzles
- Can solve hard puzzles in tier
- Can debug broken tier puzzles

---

## What We're Missing for Full Progression

### Critical Gaps

#### Tier 5: Fluid Processing (0 puzzles!)
**Need:**
- Oil refinery placement
- Pipe network routing
- Multi-fluid management
- Chemical plant chains

#### Tier 6: Rails (0 puzzles!)
**Need:**
- Rail placement and signals
- Train station design
- Loading/unloading systems
- Multi-track intersections

#### Tier 7: Bots (0 puzzles!)
**Need:**
- Roboport coverage optimization
- Logistic network design
- Construction automation

#### Tier 8: Nuclear (0 puzzles!)
**Need:**
- Reactor placement
- Heat pipe routing
- Steam turbine chains

#### Tier 9: Rocket (0 puzzles!)
**Need:**
- Satellite component production
- Rocket part automation
- Space science processing

---

## Proposed Puzzle Set

### Minimum for Testing (50 puzzles)
- Tier 1: 5 puzzles (placement basics)
- Tier 2: 5 puzzles (simple chains)
- Tier 3: 10 puzzles (multi-machine)
- Tier 4: 10 puzzles (science packs)
- Tier 5: 10 puzzles (fluids)
- Tier 6: 5 puzzles (rails)
- Tier 7: 3 puzzles (bots)
- Tier 8: 2 puzzles (nuclear)

### Full Progression (100+ puzzles)
- Each tier: 10-15 puzzles
- Mix of building, debugging, optimizing
- Multiple board sizes per tier
- Difficulty ramping within tiers

---

## Immediate Priorities

### 1. Fill Tier 1-4 Gaps (we have partial coverage)
Add puzzles for:
- Multi-machine balancing (Tier 3)
- Complete science automation (Tier 4)
- Debugging complex chains (Tier 4)

### 2. Add Tier 5: Fluids (CRITICAL MISSING)
Create puzzles for:
- Pipe routing (30x30)
- Oil refining (50x50)
- Chemical processing (60x60)

### 3. Add Tier 6: Rails (CRITICAL MISSING)
Create puzzles for:
- Rail placement (100x50)
- Station design (80x60)
- Signal logic (100x100)

### 4. Later: Tiers 7-9
Add bots, nuclear, rocket as we validate earlier tiers work

---

## Success Metrics

**Tier Completion Criteria:**
- Tier 1: 100% success rate expected
- Tier 2: 95% success rate
- Tier 3: 85% success rate
- Tier 4: 70% success rate
- Tier 5: 60% success rate (fluids are hard)
- Tier 6: 50% success rate (rails are very hard)
- Tier 7-9: 40% or less (expert level)

**Model Evaluation:**
- Run model through all tiers
- Identify which tier it plateaus at
- That's the spatial reasoning limit

---

## Next Steps

1. **Design Tier 5 fluid puzzles** (10 puzzles)
2. **Design Tier 3-4 multi-machine puzzles** (10 more)
3. **Add density to existing puzzles** (bigger boards, more entities)
4. **Create tier validation tests** (prerequisite checking)
5. **Design Tier 6 rail puzzles** (5 puzzles)

**This gives us 75 puzzles with proper progression to mid-game complexity.**

Want me to start with Tier 5 fluids or Tier 3-4 multi-machine chains?
