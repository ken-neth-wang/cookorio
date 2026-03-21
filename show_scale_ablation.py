#!/usr/bin/env python3
"""Show scale ablation puzzles - for inspection."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from spatial_puzzle_eval.formatters import GameState, Entity, Direction
import json

def create_ablation_puzzle(size: int, condition: str):
    """Create a scale ablation puzzle."""
    
    if condition == "same_task":
        # Empty grid, place 5 belts
        entities = []
        task = f"Place 5 transport-belts in a row from (5,5) to (10,5). Grid: {size}×{size}"
    elif condition == "constant_density":
        # 1% density
        import random
        random.seed(42)
        entity_count = max(1, int(size * size * 0.01))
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
    elif condition == "sparse":
        # Always 5 entities
        entities = [
            Entity(name="transport-belt", x=5, y=5, direction=Direction.EAST),
            Entity(name="transport-belt", x=6, y=5, direction=Direction.EAST),
            Entity(name="transport-belt", x=7, y=5, direction=Direction.EAST),
            Entity(name="transport-belt", x=8, y=5, direction=Direction.EAST),
            Entity(name="transport-belt", x=9, y=5, direction=Direction.EAST),
        ]
        task = f"How many transport-belts are on the map? Answer with just the number."
    
    state = GameState(width=size, height=size, entities=entities)
    return state, task


def show_puzzle(state, task, formatter_name="ascii_symbol"):
    """Show a puzzle."""
    from spatial_puzzle_eval.formatters import ALL_FORMATTERS
    
    formatter = ALL_FORMATTERS[formatter_name]
    formatted = formatter(state)
    
    print(f"\nTask: {task}")
    print(f"Grid: {state.width}×{state.height}, Entities: {len(state.entities)}")
    print(f"\n{formatted}")


if __name__ == "__main__":
    print("="*80)
    print("SCALE ABLATION PUZZLE SET")
    print("="*80)
    
    conditions = [
        ("same_task", [20, 40, 60, 100]),
        ("sparse", [20, 40, 60, 100]),
        ("constant_density", [20, 40, 60, 100]),
    ]
    
    results = []
    
    for condition, sizes in conditions:
        print(f"\n{'='*80}")
        print(f"CONDITION: {condition.upper()}")
        print(f"{'='*80}")
        
        for size in sizes:
            state, task = create_ablation_puzzle(size, condition)
            
            density = len(state.entities) / (size * size)
            
            print(f"\n{'─'*80}")
            print(f"Size: {size}×{size} | Entities: {len(state.entities)} | Density: {density:.4f}")
            print(f"{'─'*80}")
            
            # Show only first 2 sizes to avoid overwhelming output
            if size <= 40:
                show_puzzle(state, task, "ascii_symbol")
            else:
                print(f"\nTask: {task}")
                print(f"(Skipping ASCII for large grid - would be {size}×{size} = {size*size} tiles)")
            
            results.append({
                "condition": condition,
                "size": size,
                "entity_count": len(state.entities),
                "density": density,
            })
    
    # Summary table
    print(f"\n{'='*80}")
    print("SCALE ABLATION SUMMARY")
    print(f"{'='*80}")
    print(f"\n{'Condition':<20} {'Size':<12} {'Entities':<10} {'Density':<12}")
    print("-" * 54)
    
    current_cond = None
    for r in results:
        if r['condition'] != current_cond:
            if current_cond:
                print()
            current_cond = r['condition']
        print(f"{r['condition']:<20} {r['size']}×{r['size']:<8} {r['entity_count']:<10} {r['density']:<12.6f}")
    
    print(f"\n{'='*80}")
    print("HOW TO RUN THESE ABLATIONS")
    print(f"{'='*80}")
    print("""
# Run a single condition:
python -m spatial_puzzle_eval.cli view --category reading --count 5

# The key comparisons:
# 1. SAME_TASK: 20×20 vs 40×40 vs 60×60 vs 100×100 (same 5-belt placement)
# 2. SPARSE: 20×20 vs 40×40 vs 60×60 vs 100×100 (same 5 entities)  
# 3. CONSTANT_DENSITY: 20×20 (4 entities) vs 40×40 (16 entities) vs 60×60 (36 entities)

# Expected results:
# - If performance drops with SIZE → model gets lost in coordinate space
# - If performance drops with ENTITY COUNT → model can't track many entities
# - If performance stays flat → scale doesn't matter (good!)
    """)
    
    # Save to JSON
    with open('.spatial_eval/scale_ablation_design.json', 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nSaved design to: .spatial_eval/scale_ablation_design.json")
