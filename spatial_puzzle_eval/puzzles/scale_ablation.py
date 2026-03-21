"""Scale ablation puzzles - test grid size effect independently."""

from typing import Tuple
from ..formatters import GameState, Entity, Direction
from .base import PuzzleTemplate, PuzzleCategory, PuzzleDifficulty


def gen_scale_same_task(config: dict) -> Tuple[GameState, dict]:
    """Same task (place 5 belts), different grid sizes."""
    size = config.get("size", 20)
    
    # Empty grid, just need to place belts
    entities = []
    
    state = GameState(width=size, height=size, entities=entities)
    return state, {
        "size": size,
        "task": "place_5_belts",
        "expected_belts": 5
    }


def gen_scale_constant_density(config: dict) -> Tuple[GameState, dict]:
    """Keep density at 1%, scale both size and entities."""
    size = config.get("size", 20)
    entity_count = int(size * size * 0.01)  # 1% density
    
    entities = []
    import random
    random.seed(42)  # Reproducible
    
    for i in range(entity_count):
        x = random.randint(0, size - 1)
        y = random.randint(0, size - 1)
        entities.append(Entity(
            name="transport-belt",
            x=x, y=y,
            direction=random.choice(list(Direction))
        ))
    
    state = GameState(width=size, height=size, entities=entities)
    return state, {
        "size": size,
        "entity_count": entity_count,
        "density": 0.01
    }


def gen_scale_sparse(config: dict) -> Tuple[GameState, dict]:
    """Same 5 entities, different grid size."""
    size = config.get("size", 20)
    
    # Always same 5 entities at same positions
    entities = [
        Entity(name="transport-belt", x=5, y=5, direction=Direction.EAST),
        Entity(name="transport-belt", x=6, y=5, direction=Direction.EAST),
        Entity(name="transport-belt", x=7, y=5, direction=Direction.EAST),
        Entity(name="transport-belt", x=8, y=5, direction=Direction.EAST),
        Entity(name="transport-belt", x=9, y=5, direction=Direction.EAST),
    ]
    
    state = GameState(width=size, height=size, entities=entities)
    return state, {
        "size": size,
        "entity_count": 5,
        "density": 5 / (size * size)
    }


# Generate puzzles for each condition
SCALE_ABLATION_PUZZLES = []

# Condition 1: Same task, different size
for size in [20, 30, 40, 50, 60]:
    SCALE_ABLATION_PUZZLES.append(PuzzleTemplate(
        category=PuzzleCategory.PATH,
        difficulty=PuzzleDifficulty.EASY,
        task_template=f"Place 5 transport-belts in a row from (5,5) to (10,5). Grid size: {size}×{size}",
        generate_state=lambda c, s=size: gen_scale_same_task({"size": s}),
        generate_validator=lambda s, c: lambda fs: (
            len([e for e in fs.entities if e.name == "transport-belt"]) >= 5
        ),
        validator_description="5 belts placed",
    ))

# Condition 2: Constant density
for size in [20, 40, 60]:
    SCALE_ABLATION_PUZZLES.append(PuzzleTemplate(
        category=PuzzleCategory.READING,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template=f"How many transport-belts are on the map? Answer with just the number.",
        generate_state=lambda c, s=size: gen_scale_constant_density({"size": s}),
        generate_validator=lambda s, c: lambda fs: True,  # Answer matching
        validator_description="Count entities correctly",
    ))

# Condition 3: Sparse (same entities)
for size in [20, 40, 60, 100]:
    SCALE_ABLATION_PUZZLES.append(PuzzleTemplate(
        category=PuzzleCategory.READING,
        difficulty=PuzzleDifficulty.EASY,
        task_template=f"How many transport-belts are on the map? Answer with just the number.",
        generate_state=lambda c, s=size: gen_scale_sparse({"size": s}),
        generate_validator=lambda s, c: lambda fs: True,  # Answer matching (should be 5)
        validator_description="Count 5 entities",
    ))

print(f"Generated {len(SCALE_ABLATION_PUZZLES)} scale ablation puzzles")
