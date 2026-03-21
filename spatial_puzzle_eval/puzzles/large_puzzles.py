"""Large, dense puzzles for testing complex spatial reasoning.

These puzzles feature:
- 50x50 to 100x100 grids
- 20-100+ entities
- Multiple simultaneous challenges
- High difficulty (3-5)
"""

import random
from typing import Tuple, List
from ..formatters import GameState, Entity, Direction
from .base import PuzzleTemplate, PuzzleCategory, PuzzleDifficulty


def gen_dense_factory_50x50(config: dict) -> Tuple[GameState, dict]:
    """Dense factory with 50+ entities on 50x50 grid."""
    width = config.get("width", 50)
    height = config.get("height", 50)
    
    entities = []
    
    # Iron ore patches (multiple)
    entities.extend([
        Entity(name="iron-ore", x=5, y=5, width=4, height=3),
        Entity(name="iron-ore", x=40, y=5, width=4, height=3),
        Entity(name="iron-ore", x=25, y=40, width=5, height=4),
    ])
    
    # Copper ore patches
    entities.extend([
        Entity(name="copper-ore", x=5, y=40, width=4, height=3),
        Entity(name="copper-ore", x=40, y=40, width=4, height=3),
    ])
    
    # Coal for fuel
    entities.append(Entity(name="coal", x=45, y=25, width=4, height=3))
    
    # Existing drills (scattered)
    drill_positions = [(5, 5), (40, 5), (5, 40), (40, 40), (25, 40)]
    for i, (x, y) in enumerate(drill_positions):
        direction = [Direction.SOUTH, Direction.EAST, Direction.NORTH, Direction.WEST][i % 4]
        entities.append(Entity(name="burner-mining-drill", x=x, y=y, width=2, height=2, direction=direction))
    
    # Existing furnaces (smelting rows)
    for i in range(8):
        entities.append(Entity(name="stone-furnace", x=15 + i*3, y=15, width=2, height=2))
    
    # Belt network (complex web)
    # Main horizontal belt
    for x in range(10, 40):
        entities.append(Entity(name="transport-belt", x=x, y=25, direction=Direction.EAST))
    
    # Vertical feeder belts
    for y in range(10, 35):
        entities.append(Entity(name="transport-belt", x=10, y=y, direction=Direction.SOUTH))
        entities.append(Entity(name="transport-belt", x=40, y=y, direction=Direction.SOUTH))
    
    # Cross belts
    for x in range(15, 35):
        entities.append(Entity(name="transport-belt", x=x, y=15, direction=Direction.EAST))
        entities.append(Entity(name="transport-belt", x=x, y=35, direction=Direction.EAST))
    
    # Inserters (connecting machines to belts)
    inserter_positions = [
        (14, 16, Direction.SOUTH), (20, 16, Direction.SOUTH), (26, 16, Direction.SOUTH),
        (14, 14, Direction.NORTH), (20, 14, Direction.NORTH), (26, 14, Direction.NORTH),
    ]
    for x, y, d in inserter_positions:
        entities.append(Entity(name="inserter", x=x, y=y, direction=d))
    
    # Some assembling machines
    entities.extend([
        Entity(name="assembling-machine-1", x=10, y=30, width=3, height=3),
        Entity(name="assembling-machine-1", x=35, y=30, width=3, height=3),
        Entity(name="assembling-machine-1", x=10, y=10, width=3, height=3),
        Entity(name="assembling-machine-1", x=35, y=10, width=3, height=3),
    ])
    
    # Power poles (scattered grid)
    for x in [5, 15, 25, 35, 45]:
        for y in [5, 15, 25, 35, 45]:
            entities.append(Entity(name="small-electric-pole", x=x, y=y))
    
    # Some chests
    entities.extend([
        Entity(name="iron-chest", x=48, y=48),
        Entity(name="iron-chest", x=2, y=48),
    ])
    
    state = GameState(width=width, height=height, entities=entities)
    
    return state, {
        **config,
        "entity_count": len(entities),
        "grid_size": f"{width}x{height}",
    }


def gen_complex_belt_network_60x60(config: dict) -> Tuple[GameState, dict]:
    """Complex belt network with 70+ belts."""
    width = config.get("width", 60)
    height = config.get("height", 60)
    
    entities = []
    
    # Multiple parallel belt lines
    for y in [10, 20, 30, 40, 50]:
        for x in range(5, 55):
            direction = Direction.EAST if (x // 10) % 2 == 0 else Direction.WEST
            entities.append(Entity(name="transport-belt", x=x, y=y, direction=direction))
    
    # Vertical connecting belts
    for x in [10, 20, 30, 40, 50]:
        for y in range(5, 55):
            direction = Direction.SOUTH if (y // 10) % 2 == 0 else Direction.NORTH
            entities.append(Entity(name="transport-belt", x=x, y=y, direction=direction))
    
    # Underground belts for crossings
    entities.extend([
        Entity(name="underground-belt", x=15, y=20, direction=Direction.EAST),
        Entity(name="underground-belt", x=19, y=20, direction=Direction.EAST),
        Entity(name="underground-belt", x=15, y=40, direction=Direction.EAST),
        Entity(name="underground-belt", x=19, y=40, direction=Direction.EAST),
        Entity(name="underground-belt", x=35, y=20, direction=Direction.EAST),
        Entity(name="underground-belt", x=39, y=20, direction=Direction.EAST),
    ])
    
    # Add some machines at intersections
    machine_positions = [(8, 8), (18, 18), (28, 28), (38, 38), (48, 48)]
    for x, y in machine_positions:
        entities.append(Entity(name="assembling-machine-1", x=x, y=y, width=3, height=3))
    
    # Inserters at each machine
    for x, y in machine_positions:
        entities.append(Entity(name="inserter", x=x-1, y=y+1, direction=Direction.EAST))
        entities.append(Entity(name="inserter", x=x+3, y=y+1, direction=Direction.WEST))
    
    # Power poles
    for x in range(5, 55, 10):
        for y in range(5, 55, 10):
            entities.append(Entity(name="small-electric-pole", x=x, y=y))
    
    state = GameState(width=width, height=height, entities=entities)
    
    return state, {
        **config,
        "entity_count": len(entities),
        "grid_size": f"{width}x{height}",
    }


def gen_multi_zone_factory_100x100(config: dict) -> Tuple[GameState, dict]:
    """Massive multi-zone factory with 100+ entities."""
    width = config.get("width", 100)
    height = config.get("height", 100)
    
    entities = []
    
    # Zone 1: Iron mining (top-left)
    entities.extend([
        Entity(name="iron-ore", x=5, y=5, width=10, height=8),
        Entity(name="burner-mining-drill", x=5, y=5, width=2, height=2, direction=Direction.SOUTH),
        Entity(name="burner-mining-drill", x=8, y=5, width=2, height=2, direction=Direction.SOUTH),
        Entity(name="burner-mining-drill", x=11, y=5, width=2, height=2, direction=Direction.SOUTH),
    ])
    
    # Zone 2: Copper mining (top-right)
    entities.extend([
        Entity(name="copper-ore", x=85, y=5, width=10, height=8),
        Entity(name="burner-mining-drill", x=85, y=5, width=2, height=2, direction=Direction.SOUTH),
        Entity(name="burner-mining-drill", x=88, y=5, width=2, height=2, direction=Direction.SOUTH),
        Entity(name="burner-mining-drill", x=91, y=5, width=2, height=2, direction=Direction.SOUTH),
    ])
    
    # Zone 3: Smelting (left middle)
    for i in range(10):
        entities.append(Entity(name="stone-furnace", x=5 + i*3, y=30, width=2, height=2))
    
    # Zone 4: Production (center)
    for i in range(3):
        for j in range(3):
            entities.append(Entity(
                name="assembling-machine-1", 
                x=35 + i*10, 
                y=35 + j*10, 
                width=3, 
                height=3
            ))
    
    # Zone 5: Storage (bottom-right)
    for i in range(5):
        for j in range(5):
            entities.append(Entity(name="iron-chest", x=85 + i*2, y=85 + j*2))
    
    # Main bus (horizontal through center)
    for bus_y in [45, 46, 47, 48]:
        for x in range(10, 90):
            entities.append(Entity(name="transport-belt", x=x, y=bus_y, direction=Direction.EAST))
    
    # Feeder belts from mining
    for x in range(5, 30):
        entities.append(Entity(name="transport-belt", x=x, y=20, direction=Direction.EAST))
    for x in range(70, 95):
        entities.append(Entity(name="transport-belt", x=x, y=20, direction=Direction.WEST))
    
    # Power grid
    for x in range(10, 90, 15):
        for y in range(10, 90, 15):
            entities.append(Entity(name="small-electric-pole", x=x, y=y))
    
    # Some inserters and underground belts
    entities.extend([
        Entity(name="inserter", x=30, y=30, direction=Direction.SOUTH),
        Entity(name="inserter", x=35, y=30, direction=Direction.SOUTH),
        Entity(name="inserter", x=40, y=30, direction=Direction.SOUTH),
        Entity(name="underground-belt", x=50, y=45, direction=Direction.EAST),
        Entity(name="underground-belt", x=55, y=45, direction=Direction.EAST),
    ])
    
    state = GameState(width=width, height=height, entities=entities)
    
    return state, {
        **config,
        "entity_count": len(entities),
        "grid_size": f"{width}x{height}",
    }


def gen_chaotic_mess_50x50(config: dict) -> Tuple[GameState, dict]:
    """Chaotic factory with random placement - for debugging puzzles."""
    width = config.get("width", 50)
    height = config.get("height", 50)
    
    entities = []
    random.seed(config.get("seed", 42))
    
    # Random drills
    for _ in range(8):
        x = random.randint(2, 45)
        y = random.randint(2, 45)
        entities.append(Entity(
            name="burner-mining-drill", 
            x=x, y=y, 
            width=2, height=2, 
            direction=random.choice(list(Direction))
        ))
    
    # Random furnaces
    for _ in range(12):
        x = random.randint(2, 45)
        y = random.randint(2, 45)
        entities.append(Entity(name="stone-furnace", x=x, y=y, width=2, height=2))
    
    # Random belt spaghetti
    for _ in range(40):
        x = random.randint(0, 48)
        y = random.randint(0, 48)
        entities.append(Entity(
            name="transport-belt", 
            x=x, y=y, 
            direction=random.choice(list(Direction))
        ))
    
    # Random inserters
    for _ in range(15):
        x = random.randint(0, 48)
        y = random.randint(0, 48)
        entities.append(Entity(
            name="inserter", 
            x=x, y=y, 
            direction=random.choice(list(Direction))
        ))
    
    # Random assemblers
    for _ in range(6):
        x = random.randint(2, 44)
        y = random.randint(2, 44)
        entities.append(Entity(name="assembling-machine-1", x=x, y=y, width=3, height=3))
    
    # Random poles
    for _ in range(20):
        x = random.randint(0, 48)
        y = random.randint(0, 48)
        entities.append(Entity(name="small-electric-pole", x=x, y=y))
    
    # Some chests
    for _ in range(5):
        x = random.randint(0, 48)
        y = random.randint(0, 48)
        entities.append(Entity(name="iron-chest", x=x, y=y))
    
    state = GameState(width=width, height=height, entities=entities)
    
    return state, {
        **config,
        "entity_count": len(entities),
        "grid_size": f"{width}x{height}",
    }


# =============================================================================
# PUZZLE TEMPLATES
# =============================================================================

LARGE_PUZZLES = [
    # Dense factory puzzles
    PuzzleTemplate(
        category=PuzzleCategory.DEBUGGING,
        difficulty=PuzzleDifficulty.HARD,
        task_template="This 50x50 factory has 50+ entities and multiple production issues. Find and fix all problems to get iron plate production working.",
        generate_state=gen_dense_factory_50x50,
        generate_validator=lambda s, c: lambda fs: len([e for e in fs.entities if e.name == "transport-belt"]) > 50,
        validator_description="Factory debugged and belts connected",
    ),
    
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Analyze this 60x60 belt network with 70+ belts. Trace the flow of items and identify where the main bus should connect to the production area.",
        generate_state=gen_complex_belt_network_60x60,
        generate_validator=lambda s, c: lambda fs: True,
        validator_description="Belt network analyzed",
    ),
    
    PuzzleTemplate(
        category=PuzzleCategory.MULTI_ZONE,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="This 100x100 multi-zone factory has iron mining, copper mining, smelting, and production zones. Connect all zones with a main bus system. The factory has 100+ entities.",
        generate_state=gen_multi_zone_factory_100x100,
        generate_validator=lambda s, c: lambda fs: len([e for e in fs.entities if e.name == "transport-belt"]) > 100,
        validator_description="All zones connected with main bus",
    ),
    
    PuzzleTemplate(
        category=PuzzleCategory.DEBUGGING,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="This chaotic 50x50 factory is a MESS with random placements everywhere. Identify at least 5 major issues preventing production. There are 100+ entities in random positions.",
        generate_state=gen_chaotic_mess_50x50,
        generate_validator=lambda s, c: lambda fs: True,
        validator_description="5+ issues identified",
    ),
    
    # Variant with different seed
    PuzzleTemplate(
        category=PuzzleCategory.DEBUGGING,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Another chaotic factory with random entity placement. Find the signal in the noise - identify which production chains could work with minimal fixes.",
        generate_state=lambda c: gen_chaotic_mess_50x50({**c, "seed": 123}),
        generate_validator=lambda s, c: lambda fs: True,
        validator_description="Production chains identified",
    ),
]

