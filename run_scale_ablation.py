#!/usr/bin/env python3
"""Run scale ablation test - compare performance across grid sizes."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from spatial_puzzle_eval.formatters import GameState, Entity, Direction
from spatial_puzzle_eval.puzzles.base import Puzzle, PuzzleCategory, PuzzleDifficulty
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
        entity_count = int(size * size * 0.01)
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
    
    return Puzzle(
        id=f"scale_ablation_{condition}_{size}x{size}",
        category=PuzzleCategory.READING,
        difficulty=PuzzleDifficulty.EASY,
        task=task,
        initial_state=state,
        validator=lambda s: True,
        validator_description="Test puzzle",
    )


def run_ablation(model: str, representation: str):
    """Run scale ablation test."""
    from spatial_puzzle_eval.runner import run_puzzle
    from spatial_puzzle_eval.formatters import ALL_FORMATTERS
    import asyncio
    
    conditions = [
        ("same_task", [20, 40, 60]),
        ("sparse", [20, 40, 60, 100]),
    ]
    
    results = []
    
    for condition, sizes in conditions:
        for size in sizes:
            puzzle = create_ablation_puzzle(size, condition)
            
            print(f"\n{'='*70}")
            print(f"Testing: {condition} at {size}×{size}")
            print(f"Task: {puzzle.task}")
            print(f"Grid: {puzzle.initial_state.width}×{puzzle.initial_state.height}, Entities: {len(puzzle.initial_state.entities)}")
            print(f"{'='*70}")
            
            # Format
            formatter = ALL_FORMATTERS[representation]
            formatted = formatter(puzzle.initial_state)
            print(f"\nFormatted (first 500 chars):\n{formatted[:500]}...")
            
            results.append({
                "condition": condition,
                "size": size,
                "entity_count": len(puzzle.initial_state.entities),
                "density": len(puzzle.initial_state.entities) / (size * size),
            })
    
    # Save results
    with open('.spatial_eval/scale_ablation_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n\n{'='*70}")
    print("SCALE ABLATION SUMMARY")
    print(f"{'='*70}")
    print(f"\n{'Condition':<20} {'Size':<10} {'Entities':<10} {'Density':<10}")
    print("-" * 50)
    for r in results:
        print(f"{r['condition']:<20} {r['size']}×{r['size']:<7} {r['entity_count']:<10} {r['density']:<10.4f}")
    
    print(f"\nResults saved to: .spatial_eval/scale_ablation_results.json")
    print(f"\nTo run with LLM:")
    print(f"  python -m spatial_puzzle_eval.cli run --model {model} --puzzle-id scale_ablation_* --representations {representation}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="zai-glm-5")
    parser.add_argument("--representation", default="ascii_symbol")
    args = parser.parse_args()
    
    run_ablation(args.model, args.representation)
