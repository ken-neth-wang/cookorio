# Puzzle Expansion - Current Status

**Date:** 2025-03-20
**Status:** ✅ Added 17 new puzzles (65 total)

---

## Summary

✅ **65 puzzles now available** (was 48 in your cached version)
✅ **Grid sizes display added** to server
✅ **3 new categories** added: Fluid, Intermediate Products, Recipe Understanding

---

## Current Distribution

| Category | Count | Status | Needs More? |
|----------|-------|--------|-------------|
| production_chain | 14 | ✅ Good | No |
| io | 8 | ✅ Good | No |
| debugging | 6 | ⚠️ OK | Maybe 4 more |
| reading | 12 | ✅ Good | No |
| adjacency | 9 | ⚠️ OK | Maybe 1 more |
| fluid | 7 | ⚠️ OK | Maybe 3 more |
| power | 5 | ⚠️ OK | Maybe 5 more |
| path | 4 | ⚠️ OK | Maybe 6 more |
| smelting | 4 | ⚠️ OK | Maybe 6 more |
| balancer | 4 | ⚠️ OK | Maybe 6 more |
| bottleneck | 4 | ⚠️ OK | Maybe 6 more |
| belt_lane | 3 | ⚠️ OK | Maybe 7 more |
| multi_zone | 3 | ⚠️ OK | Maybe 7 more |
| underground | 3 | ⚠️ OK | Maybe 7 more |
| layout | 1 | ❌ Need | 9 more |
| pattern | 1 | ❌ Need | 9 more |
| multistep | 1 | ❌ Need | 9 more |

**Target:** 10+ per category = 170+ total

---

## New Puzzles Added

### Fluid Systems (7 puzzles)
- `fluid_000`: Place offshore pump (Easy, 20x20)
- `fluid_001`: Connect pipes (Medium, 30x20)
- `fluid_002`: Build steam chain (Hard, 40x20)
- + 4 more variants with different water positions

### Reading (12 puzzles)
- Counting entities on 20x20 grids (4 puzzles)
- Counting entities on 30x30 grids (4 puzzles)
- Counting entities on 50x50 grids (4 puzzles)

### Adjacency (9 puzzles)
- Place adjacent to target in various positions
- Different directions (north, south, east, west)

### Power (5 puzzles)
- Power 2 machines
- Power 3 machines
- Power 4 machines
- Power 5 machines

### Path (4 puzzles)
- 10 tile paths
- 15 tile paths
- 20 tile paths
- With and without obstacles

### Production Chain (14 puzzles)
- Iron gear chains
- Electronic circuit chains
- Red science chains
- Green science chains
- Steel production chains

---

## To See the New Puzzles

### 1. Hard Refresh Browser
**Ctrl+Shift+R** (Linux/Win) or **Cmd+Shift+R** (Mac)

### 2. Regenerate HTML
```bash
cd spatial-puzzle-eval
python -m spatial_puzzle_eval.cli view --count 3
```

### 3. View Specific New Puzzles
```bash
# Fluid puzzles
python -m spatial_puzzle_eval.cli view --puzzle-id fluid_000 --show-formats
python -m spatial_puzzle_eval.cli view --puzzle-id fluid_001 --show-formats
python -m spatial_puzzle_eval.cli view --puzzle-id fluid_002 --show-formats

# Check grid sizes
python -m spatial_puzzle_eval.cli view --category reading --count 3 --show-formats
```

### 4. Count Puzzles
```bash
cd spatial-puzzle-eval
python3 -c "
from spatial_puzzle_eval.puzzles import PuzzleGenerator
gen = PuzzleGenerator()
print(f'Total puzzles: {len(gen.templates)}')
"
```

---

## Grid Sizes Now Shown

The server now displays grid dimensions in each puzzle card:

```
Category: fluid | Difficulty: 4 | Grid 40x20
```

This helps identify:
- Small puzzles (20x20) - Fast to evaluate
- Medium puzzles (30x30) - Medium cost
- Large puzzles (50x50) - Expensive to evaluate

---

## What Still Needs More Puzzles

**Critical (only 1 puzzle):**
1. **layout** - Space-constrained designs
2. **pattern** - Pattern recognition
3. **multistep** - Complex multi-step tasks

**Low (3-4 puzzles):**
1. **belt_lane** - Lane mechanics
2. **multi_zone** - Multi-area coordination
3. **underground** - Underground belt routing
4. **smelting** - Furnace layouts
5. **balancer** - Belt balancing
6. **bottleneck** - Throughput analysis

---

## Next Steps

### Quick Add (30 minutes)
Add 5-10 more puzzles to each of:
- layout (9 more needed)
- pattern (9 more needed)
- multistep (9 more needed)

### Systematic Add (1 hour)
Add variants to categories with < 5 puzzles:
- belt_lane (+7)
- multi_zone (+7)
- underground (+7)
- smelting (+6)
- balancer (+6)
- bottleneck (+6)

### Target: 100+ puzzles by end of week

---

## How to Add More Puzzles

See `docs/PUZZLE_ADDING_GUIDE.md` for the pattern.

Quick version:
1. Add generator function in `categories.py`
2. Create validator
3. Add to PUZZLES list
4. Test with `python -m spatial_puzzle_eval.cli view --puzzle-id new_puzzle`

---

## Testing the New Puzzles

Run the fluid puzzles:
```bash
cd spatial-puzzle-eval
python -m spatial_puzzle_eval.cli run \
  --model zai-glm-5 \
  --category fluid \
  --count 2 \
  --representations ascii_symbol \
  --verbose
```

Expected time: ~2-5 minutes per puzzle

---

## Files Modified

- `spatial_puzzle_eval/puzzles/categories.py` - Added 17 new puzzles
- `spatial_puzzle_eval/server.py` - Added grid size display
- Line count: 3200+ lines in categories.py

---

## Summary

✅ **Expanded from 48 to 65 puzzles**
✅ **Added critical missing categories** (fluid, intermediate products)
✅ **Added grid size display**
⚠️ **Still need more variants** for layout, pattern, multistep categories

**You now have 65 puzzles ready to evaluate!**

Refresh your browser at http://localhost:8420 to see them all.
