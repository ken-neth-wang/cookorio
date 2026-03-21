# Factorio Spatial Reasoning Project — Roadmap

**Last Updated:** 2025-03-20

This document tracks the full project plan from lightweight simulation to full Factorio agent integration.

---

## Project Goal

Build a diagnostic framework for spatial reasoning in LLM agents, using Factorio as the testbed. 

**Core Questions:**
1. Which spatial representations help LLMs reason about 2D placement tasks?
2. Does tool abstraction (spatial helpers) beat raw representations?
3. Do lightweight simulation results transfer to real Factorio execution?
4. What are the failure modes and complexity boundaries?

**Outcome:** A validated methodology for sim2real agent development + academic contribution (CoRL/ICML workshop).

---

## Progress Summary

| Phase | Description | Status | Completion |
|-------|-------------|--------|------------|
| 1 | Lightweight mechanics engine | 🔲 Not Started | 0/5 |
| 2 | Plug in existing puzzle suite | ✅ Complete | 100% |
| 3 | Three representation formatters | 🔲 Not Started | 0/5 |
| 4 | Eval harness | 🟡 Nearly Done | 90% |
| 5 | Core experiment | 🟡 In Progress | 10% |
| 6 | Tool-abstraction condition | 🔲 Not Started | 0/4 |
| 7 | Use coding agents to scale puzzles | 🔲 Not Started | 0/5 |
| 8 | Bring in FLE (real Factorio) | 🔲 Not Started | 0/6 |
| 9 | Structured interfaces | 🔲 Not Started | 0/5 |
| 10 | Long-horizon planning support | 🔲 Not Started | 0/5 |
| 11 | Write it up | 🔲 Not Started | 0/5 |

---

## Phase 1: Lightweight mechanics engine (the "sim")

**Goal:** Build a pure Python Factorio mechanics validator — no server, no Docker

**Status:** 🔲 Not Started

### Tasks

- [ ] Implement belt mechanics: direction = flow direction
- [ ] Implement inserter mechanics: pick up behind, drop in front
- [ ] Implement drill mechanics (2×2): drop at offset position based on facing
- [ ] Implement furnace mechanics (2×2): fuel + ore → plate
- [ ] Build grid-based state: dict of `(x, y) → entity` with facing, type, etc.
- [ ] Create validator that checks correctness from coordinates alone (geometry, not simulation)
- [ ] Manually solve ~5 puzzles by hand to confirm validator works

### Notes

- No physics simulation, just geometry validation
- Should run in milliseconds, no external dependencies
- This is the foundation for rapid iteration

---

## Phase 2: Plug in existing puzzle suite

**Goal:** Adapt existing 180 puzzles to work with lightweight engine

**Status:** 🔲 Not Started

### Tasks

- [ ] Port `puzzle_generator.py` (already built, 180 puzzles in `puzzles.json`) to work with lightweight engine instead of FLE
- [ ] Filter to difficulty 1-2 subset only (90 puzzles)
- [ ] Ensure each puzzle outputs: starting state dict, prompt string, validator function
- [ ] Add milestone tracking per puzzle (drill placed ✓ → furnace placed ✓ → fuel ✓ → production ✓)
- [ ] Validate all 90 puzzles load correctly

### Notes

- Starting with easy puzzles limits variables
- Milestone tracking enables granular failure analysis

---

## Phase 3: Three representation formatters

**Goal:** Create formatters that convert state dict → text for LLM

**Status:** 🔲 Not Started

### Tasks

- [ ] Implement Entity List formatter — flat coordinate list (baseline, closest to FLE default)
- [ ] Implement ASCII Grid formatter — symbol grid with legend
- [ ] Implement Bounding Box formatter — name + coordinate ranges
- [ ] Ensure all three take the same state dict, output a string
- [ ] Print all three for same state, eyeball that they're equivalent
- [ ] Unit tests: verify formatters preserve all necessary information

### Notes

- Entity List is the control condition
- ASCII Grid is most intuitive but token-expensive
- Bounding Box is a middle ground

---

## Phase 4: Eval harness

**Goal:** Build infrastructure to run puzzles through LLM and log results

**Status:** ✅ Complete

### Tasks

- [x] Implement `llm_fn()` in `eval_harness.py` (API call to Claude Sonnet)
  - Actually using ZAI GLM-5 via Coding Plan
  - Fixed endpoint: `https://api.z.ai/api/coding/paas/v4`
  - Handles GLM-5's `reasoning_content` field
- [x] Build main loop: load puzzle → format in chosen representation → LLM call → parse action → validate
- [ ] Add WandB logging: representation, puzzle category, pass/fail, milestones, tokens, raw output
  - Currently using JSON logging (works, but not WandB)
- [x] Create error taxonomy: directional, positional, logical, syntax
- [x] Smoke test: ~10 puzzles × 3 representations × 1 run
  - Tested with 3 puzzles, 100% success so far
- [x] Verify all logging works end-to-end

### Notes

- Keep it simple: synchronous calls, no parallelism yet
- WandB is for experiment tracking, not just metrics

---

## Phase 5: Core experiment

**Goal:** Run the main ablation study and analyze results

**Status:** 🔲 Not Started

### Tasks

- [ ] Run: 90 easy puzzles × 3 representations × 5 runs = 1,350 runs
- [ ] Aggregate results: which representation wins overall?
- [ ] Per-category analysis: which rep wins per puzzle category?
- [ ] Categorize failures: directional, positional, logical, syntax
- [ ] Look for interaction effects (ASCII helps belts but hurts inserters? etc.)
- [ ] Document findings in `docs/learnings/core_experiment_results.md`

### Notes

- Should be fast (seconds per puzzle)
- 5 runs controls for LLM stochasticity
- This is the main result for the paper

---

## Phase 6: Tool-abstraction condition

**Goal:** Test if spatial helper tools beat raw representations

**Status:** 🔲 Not Started

### Tasks

- [ ] Build spatial helper tools: `place_adjacent()`, `connect_with_belts()`, `get_neighbors()`
- [ ] Create 4th condition: entity list + spatial tools (the PokéAgent hypothesis)
- [ ] Run same 90 puzzles × 5 runs with tool condition
- [ ] Compare tools vs. raw representations
- [ ] If tools win → bottleneck is abstraction, not format

### Notes

- This tests whether the issue is representation or reasoning abstraction
- Inspired by PokéAgent's tool-use approach

---

## Phase 7: Use coding agents to scale puzzle generation

**Goal:** Generate adversarial puzzles that stress failure modes

**Status:** 🔲 Not Started

### Tasks

- [x] Give a coding agent (Claude Code / similar) the puzzle generator + mechanics engine
  - Actually: manually added 13 critical puzzles first
  - Added intermediate products, fluid systems, recipe understanding
- [ ] Task it with generating adversarial variations that stress the failure modes found in Phase 5
- [ ] Auto-validate: agent generates puzzle → solves deterministically → confirms solvable
- [ ] Scale up: hundreds of variations per category, find the difficulty curve
  - Started: expanded from 52 to 65 puzzles
- [ ] Identify where success rate drops — that's the complexity boundary of the lightweight sim

### Notes

- This is meta: using AI to generate AI benchmarks
- Goal is to map the frontier of what the sim can validate

---

## Phase 8: Bring in FLE (the "real")

**Goal:** Validate lightweight results in actual Factorio

**Status:** 🔲 Not Started

### Tasks

- [ ] Install FLE, get cluster running
- [ ] Port a curated subset of puzzles (~30-50 spanning the difficulty range) into FLE format
- [ ] Run the ablation in real Factorio:
  - [ ] FLE default representation (baseline)
  - [ ] Best representation from Phase 5
  - [ ] Best representation + spatial tools from Phase 6
- [ ] Confirm lightweight results hold in the full game
- [ ] Use FLE for harder puzzles the lightweight engine can't validate (throughput-dependent, timing-dependent)
- [ ] Compare against FLE leaderboard baselines

### Notes

- This is the sim2real transfer validation
- FLE is heavy infrastructure, save for later phases

---

## Phase 9: Structured interfaces (chip design insights)

**Goal:** Better state representation inspired by chip design tools

**Status:** 🔲 Not Started

### Tasks

- [ ] Build factory graph (nodes = entities, edges = belt/pipe connections) instead of coordinate dumps
- [ ] Add spatial query tools: `get_neighbors()`, `get_path()`, `get_bottleneck()`
- [ ] Create typed entity state objects: `{entity: "assembler_3", input_starved: true}`
- [ ] Implement invariant checker after every action
- [ ] Build causal action log: action → state delta

### Notes

- Chip design tools handle massive complexity with structured representations
- This is about enabling long-horizon reasoning

---

## Phase 10: Long-horizon planning support

**Goal:** Support multi-step, multi-milestone tasks

**Status:** 🔲 Not Started

### Tasks

- [ ] Build pre-task dependency graph (agent plans before acting)
- [ ] Add state checkpoints at milestones
- [ ] Create structured diff: current state vs. last checkpoint
- [ ] Implement persistent markdown log surviving context resets
- [ ] Build phase decomposition: placement → connection → verification as separate loops

### Notes

- This is for tasks like "build iron smelting array" (20+ actions)
- Context management becomes critical at this scale

---

## Phase 11: Write it up

**Goal:** Publish findings and contribute to community

**Status:** 🔲 Not Started

### Tasks

- [ ] Clean GitHub repo with clear README
- [ ] Frame as "diagnostic framework for spatial reasoning in LLM agents"
- [ ] Document key contributions:
  - [ ] Spatial sub-skill taxonomy
  - [ ] Representation comparison methodology
  - [ ] Failure mode analysis
  - [ ] Sim2real validation methodology
- [ ] Target venues:
  - [ ] CoRL workshop
  - [ ] ICML agents workshop
  - [ ] FLE community track
- [ ] Post in FLE Discord + relevant communities

### Notes

- This is the academic output
- Also contributes back to FLE community

---

## Dependencies

```
Phase 1 (Sim) ──┐
                ├──> Phase 4 (Eval harness)
Phase 2 (Puzzles)──┘           │
                                ├──> Phase 5 (Core experiment)
Phase 3 (Formatters)───────────┘           │
                                           ├──> Phase 7 (Scale puzzles)
Phase 6 (Tools)────────────────────────────┘
                                           
Phase 5 ──> Phase 8 (FLE integration)
         │
Phase 6 ─┘

Phase 8 ──> Phase 9 (Structured interfaces)
         │
         └──> Phase 10 (Long-horizon)

All previous ──> Phase 11 (Write up)
```

---

## Current Priorities

**Immediate (This Week):**
- [ ] Start Phase 1: Implement basic mechanics engine
- [ ] Set up project structure for `sim/` module

**Short-term (Next 2 Weeks):**
- [ ] Complete Phase 1-2: Sim engine + puzzle loading
- [ ] Begin Phase 3: Formatters

**Medium-term (Next Month):**
- [ ] Complete Phase 4-5: Eval harness + core experiment
- [ ] Analyze results and document findings

---

## Key Files

| File | Purpose |
|------|---------|
| `ROADMAP.md` | This file - master plan and progress tracking |
| `AGENTS.md` | Agent instructions + links to this roadmap |
| `spatial-puzzle-eval/` | Current spatial eval implementation (Step 0) |
| `sim/` | (Planned) Lightweight mechanics engine |
| `eval_harness.py` | (Planned) Main evaluation runner |
| `docs/learnings/` | Experiment results and analysis |

---

## Success Metrics

**Phase 1-6 (Lightweight):**
- [ ] 90 puzzles validated in lightweight sim
- [ ] Clear winner among representations (Entity List / ASCII / Bounding Box)
- [ ] Failure mode taxonomy documented

**Phase 7-8 (Sim2Real):**
- [ ] 30+ puzzles validated in real Factorio
- [ ] Lightweight results transfer to real game (within 10% margin)
- [ ] FLE leaderboard competitive performance

**Phase 9-10 (Advanced):**
- [ ] Structured representation enables longer tasks (20+ action sequences)
- [ ] Milestone-based planning reduces context burden

**Phase 11 (Publication):**
- [ ] Paper accepted at workshop
- [ ] Open-source release with documentation
- [ ] Community adoption (FLE Discord, GitHub stars)

---

## References

- **PokéAgent**: Tool-use for spatial reasoning
- **FLE**: Factorio Learning Environment
- **Chip design**: Structured representations for complex systems
- **Sim2real**: Simulation-to-reality transfer in robotics/RL
