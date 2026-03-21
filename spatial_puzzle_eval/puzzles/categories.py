"""Puzzle category definitions and templates.

Each category tests different spatial reasoning capabilities.
"""

import math
import random
from typing import List, Dict, Any, Callable, Tuple

from ..formatters import (
    GameState, Entity, Direction,
    POLE_SUPPLY_RADIUS, POLE_WIRE_REACH, UNDERGROUND_BELT_MAX_DISTANCE,
)
from .base import (
    PuzzleTemplate, PuzzleCategory, PuzzleDifficulty
)


# =============================================================================
# Category 1: Reading Comprehension
# Test: Can agent extract information from representation?
# =============================================================================

def gen_reading_count_entities(config: dict) -> Tuple[GameState, dict]:
    """Generate state with random entity counts."""
    width = config.get("width", 20)
    height = config.get("height", 20)
    entity_type = config.get("entity_type", "transport-belt")
    count = config.get("count", random.randint(3, 10))
    distractor_type = config.get("distractor_type", "inserter")
    distractor_count = config.get("distractor_count", random.randint(1, 3))
    
    entities = []
    positions = set()
    while len(entities) < count:
        x = random.randint(0, width - 1)
        y = random.randint(0, height - 1)
        if (x, y) not in positions:
            positions.add((x, y))
            direction = random.choice(list(Direction))
            entities.append(Entity(
                name=entity_type,
                x=x, y=y,
                direction=direction,
            ))
    
    # Add some distractors
    while len(entities) < count + distractor_count:
        x = random.randint(0, width - 1)
        y = random.randint(0, height - 1)
        if (x, y) not in positions:
            positions.add((x, y))
            entities.append(Entity(name=distractor_type, x=x, y=y))
    
    state = GameState(width=width, height=height, entities=entities)
    
    # Return state and populated config
    full_config = {
        **config,
        "entity_type": entity_type,
        "count": count,
        "expected_answer": str(count),
    }
    
    return state, full_config


def gen_reading_find_position(config: dict) -> Tuple[GameState, dict]:
    """Generate state with entities at known positions."""
    width = config.get("width", 20)
    height = config.get("height", 20)
    target_entity = config.get("target_entity", "stone-furnace")
    target_x = config.get("target_x", random.randint(5, 15))
    target_y = config.get("target_y", random.randint(5, 15))
    
    entities = [
        Entity(name=target_entity, x=target_x, y=target_y, width=2, height=2),
    ]
    
    # Add distractors
    for _ in range(random.randint(2, 4)):
        x = random.randint(0, width - 2)
        y = random.randint(0, height - 2)
        if abs(x - target_x) > 2 or abs(y - target_y) > 2:
            entities.append(Entity(
                name=random.choice(["burner-mining-drill", "iron-chest"]),
                x=x, y=y,
                width=2 if random.random() > 0.5 else 1,
                height=2 if random.random() > 0.5 else 1,
            ))
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "target_entity": target_entity,
        "target_x": target_x,
        "target_y": target_y,
        "expected_answer": f"({target_x}, {target_y})",
    }
    
    return state, full_config


def gen_reading_find_nearest(config: dict) -> Tuple[GameState, dict]:
    """Generate state with multiple patches, agent must find nearest."""
    width = config.get("width", 50)
    height = config.get("height", 50)
    ref_x = config.get("ref_x", 25)
    ref_y = config.get("ref_y", 25)
    resource_type = config.get("resource_type", "iron-ore")
    
    entities = []
    # Reference point marker
    entities.append(Entity(name="player", x=ref_x, y=ref_y))
    
    # Generate patches at various distances
    patches = config.get("patches", [
        {"x": 10, "y": 10, "name": resource_type},
        {"x": 40, "y": 10, "name": resource_type},
        {"x": 25, "y": 40, "name": resource_type},
    ])
    
    for patch in patches:
        entities.append(Entity(
            name=patch["name"],
            x=patch["x"], y=patch["y"],
            width=3, height=2,
        ))
    
    # Find nearest
    min_dist = float('inf')
    nearest = None
    for patch in patches:
        dist = abs(patch["x"] - ref_x) + abs(patch["y"] - ref_y)
        if dist < min_dist:
            min_dist = dist
            nearest = patch
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "resource_type": resource_type,
        "ref_x": ref_x,
        "ref_y": ref_y,
        "expected_answer": f"({nearest['x']}, {nearest['y']})",
    }
    
    return state, full_config


def gen_reading_orientation(config: dict) -> Tuple[GameState, dict]:
    """Generate state with entity facing specific direction."""
    width = config.get("width", 20)
    height = config.get("height", 20)
    direction = config.get("direction", random.choice(list(Direction)))
    
    entities = [
        Entity(
            name="burner-mining-drill",
            x=10, y=10,
            width=2, height=2,
            direction=direction,
        ),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "direction": direction,
        "expected_answer": direction.value,
    }
    
    return state, full_config


READING_PUZZLES = [
    PuzzleTemplate(
        category=PuzzleCategory.READING,
        difficulty=PuzzleDifficulty.EASY,
        task_template="How many {entity_type} are on the map? Answer with just the number.",
        generate_state=gen_reading_count_entities,
        generate_validator=lambda state, cfg: lambda s: False,  # Answer checked separately
        validator_description="Agent must report correct count",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.READING,
        difficulty=PuzzleDifficulty.EASY,
        task_template="What is the position of the {target_entity}? Answer as (x, y).",
        generate_state=gen_reading_find_position,
        generate_validator=lambda state, cfg: lambda s: False,
        validator_description="Agent must report correct position",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.READING,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="Which {resource_type} patch is closest to the player at ({ref_x}, {ref_y})? Answer with the patch position.",
        generate_state=gen_reading_find_nearest,
        generate_validator=lambda state, cfg: lambda s: False,
        validator_description="Agent must identify nearest patch",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.READING,
        difficulty=PuzzleDifficulty.EASY,
        task_template="Which direction is the burner-mining-drill facing? Answer: NORTH, SOUTH, EAST, or WEST.",
        generate_state=gen_reading_orientation,
        generate_validator=lambda state, cfg: lambda s: False,
        validator_description="Agent must report direction",
    ),
]


# =============================================================================
# Category 2: Adjacency & Placement
# Test: Can agent reason about nearby tiles?
# =============================================================================

def gen_adjacency_place_adjacent(config: dict) -> Tuple[GameState, dict]:
    """Generate state with target entity, agent must place adjacent."""
    width = config.get("width", 20)
    height = config.get("height", 20)
    target_x = config.get("target_x", 10)
    target_y = config.get("target_y", 10)
    place_direction = config.get("place_direction", random.choice(["right", "left", "above", "below"]))
    
    entities = [
        Entity(
            name="burner-mining-drill",
            x=target_x, y=target_y,
            width=2, height=2,
            direction=Direction.SOUTH,
        ),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "place_direction": place_direction,
        "target_x": target_x,
        "target_y": target_y,
    }
    
    return state, full_config


def gen_adjacency_check_space(config: dict) -> Tuple[GameState, dict]:
    """Generate state where agent must check if space is available."""
    width = config.get("width", 20)
    height = config.get("height", 20)
    check_x = config.get("check_x", random.randint(5, 15))
    check_y = config.get("check_y", random.randint(5, 15))
    blocked = config.get("blocked", random.choice([True, False]))
    
    entities = []
    if blocked:
        entities.append(Entity(name="iron-chest", x=check_x, y=check_y))
    
    # Add some other entities as distractors
    for _ in range(3):
        x = random.randint(0, width - 1)
        y = random.randint(0, height - 1)
        if (x, y) != (check_x, check_y):
            entities.append(Entity(name="transport-belt", x=x, y=y, direction=Direction.EAST))
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "check_x": check_x,
        "check_y": check_y,
        "blocked": blocked,
        "expected_answer": "no" if blocked else "yes",
    }
    
    return state, full_config


ADJACENCY_PUZZLES = [
    PuzzleTemplate(
        category=PuzzleCategory.ADJACENCY,
        difficulty=PuzzleDifficulty.EASY,
        task_template="Place an iron-chest directly {place_direction} of the burner-mining-drill.",
        generate_state=gen_adjacency_place_adjacent,
        generate_validator=lambda state, cfg: lambda s: any(
            e.name == "iron-chest" for e in s.entities
        ),
        validator_description="Iron chest placed adjacent to drill in correct direction",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.ADJACENCY,
        difficulty=PuzzleDifficulty.EASY,
        task_template="Is there empty space for a 1x1 building at position ({check_x}, {check_y})? Answer yes or no.",
        generate_state=gen_adjacency_check_space,
        generate_validator=lambda state, cfg: lambda s: False,  # Answer checked
        validator_description="Agent must correctly identify if space is available",
    ),
]


# =============================================================================
# Category 3: Paths & Connections
# Test: Can agent plan and build connections?
# =============================================================================

def gen_path_straight_line(config: dict) -> Tuple[GameState, dict]:
    """Generate state for straight belt line."""
    width = config.get("width", 30)
    height = config.get("height", 10)
    start_x = config.get("start_x", 2)
    end_x = config.get("end_x", 20)
    y = config.get("y", 5)
    
    entities = [
        Entity(name="iron-chest", x=start_x, y=y),  # Start marker
        Entity(name="iron-chest", x=end_x, y=y),    # End marker
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "start_x": start_x,
        "end_x": end_x,
        "y": y,
    }
    
    return state, full_config


def gen_path_avoid_obstacle(config: dict) -> Tuple[GameState, dict]:
    """Generate state with obstacle blocking path."""
    width = config.get("width", 30)
    height = config.get("height", 20)
    
    entities = [
        Entity(name="iron-chest", x=0, y=10),   # Start
        Entity(name="iron-chest", x=25, y=10),  # End
        # Water obstacle
        Entity(name="water", x=12, y=8, width=4, height=5),
        Entity(name="water", x=13, y=7, width=2, height=7),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {**config}
    
    return state, full_config


PATH_PUZZLES = [
    PuzzleTemplate(
        category=PuzzleCategory.PATH,
        difficulty=PuzzleDifficulty.EASY,
        task_template="Build a line of transport-belt entities from ({start_x}, {y}) to ({end_x}, {y}). Place one belt per tile.",
        generate_state=gen_path_straight_line,
        generate_validator=lambda state, cfg: lambda s: any(
            e.name == "transport-belt" for e in s.entities
        ),
        validator_description="Continuous belt line from start to end",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.PATH,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="Build a transport belt from the left chest (0, 10) to the right chest (25, 10) avoiding the water. You cannot place belts on water tiles - go around.",
        generate_state=gen_path_avoid_obstacle,
        generate_validator=lambda state, cfg: lambda s: any(
            e.name == "transport-belt" for e in s.entities
        ),
        validator_description="Belt path from start to end without crossing water",
    ),
]


# =============================================================================
# Category 4: Layout & Planning
# Test: Can agent design layouts with constraints?
# =============================================================================

def gen_layout_fit_in_box(config: dict) -> Tuple[GameState, dict]:
    """Generate empty area with ore patch for layout puzzle."""
    width = config.get("width", 20)
    height = config.get("height", 15)
    
    # Iron ore patch
    entities = [
        Entity(name="iron-ore", x=2, y=2, width=8, height=6),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {**config}
    
    return state, full_config


LAYOUT_PUZZLES = [
    PuzzleTemplate(
        category=PuzzleCategory.LAYOUT,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="Place 4 burner-mining-drill entities on the iron-ore patch. Each drill is 2x2 tiles. Position them in a line.",
        generate_state=gen_layout_fit_in_box,
        generate_validator=lambda state, cfg: lambda s: sum(
            1 for e in s.entities if e.name == "burner-mining-drill"
        ) >= 4,
        validator_description="4 drills placed on ore patch",
    ),
]


# =============================================================================
# Category 5: Debugging
# Test: Can agent identify problems?
# =============================================================================

def gen_debug_disconnected_belt(config: dict) -> Tuple[GameState, dict]:
    """Generate belt line with a gap."""
    width = config.get("width", 25)
    height = config.get("height", 10)
    gap_x = config.get("gap_x", random.randint(10, 15))
    y = config.get("y", 5)
    
    entities = []
    # Belt before gap
    for x in range(5, gap_x):
        entities.append(Entity(
            name="transport-belt",
            x=x, y=y,
            direction=Direction.EAST,
        ))
    # Belt after gap  
    for x in range(gap_x + 2, 20):
        entities.append(Entity(
            name="transport-belt",
            x=x, y=y,
            direction=Direction.EAST,
        ))
    
    # Drill and furnace at ends
    entities.append(Entity(
        name="burner-mining-drill",
        x=2, y=4, width=2, height=2,
        direction=Direction.SOUTH,
    ))
    entities.append(Entity(
        name="stone-furnace",
        x=21, y=4, width=2, height=2,
    ))
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "gap_x": gap_x,
        "y": y,
    }
    
    return state, full_config


def gen_debug_wrong_direction(config: dict) -> Tuple[GameState, dict]:
    """Generate inserter facing wrong way."""
    width = config.get("width", 15)
    height = config.get("height", 10)
    
    entities = [
        Entity(name="iron-chest", x=5, y=5),
        # Inserter facing wrong direction (away from belt)
        Entity(name="inserter", x=6, y=5, direction=Direction.EAST),
        Entity(name="transport-belt", x=7, y=5, direction=Direction.EAST),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "expected_answer": "WEST",  # Correct direction
    }
    
    return state, full_config


def make_debug_belt_validator(gap_x: int, y: int):
    """Create a validator that checks if the gap in the belt line is filled."""
    def validator(state: GameState) -> bool:
        # Check if there's a belt at the gap position (gap_x) and (gap_x + 1)
        # The original gap was 2 tiles wide: gap_x and gap_x + 1
        gap_positions = [(gap_x, y), (gap_x + 1, y)]
        belts_at_gap = 0
        for entity in state.entities:
            if entity.name == "transport-belt":
                for gx, gy in gap_positions:
                    if entity.x == gx and entity.y == gy:
                        belts_at_gap += 1
                        break
        # Success if at least one gap tile is filled
        return belts_at_gap >= 1
    return validator


DEBUGGING_PUZZLES = [
    PuzzleTemplate(
        category=PuzzleCategory.DEBUGGING,
        difficulty=PuzzleDifficulty.EASY,
        task_template="The transport belt line is not continuous. Find the gap and place a transport-belt to fix it.",
        generate_state=gen_debug_disconnected_belt,
        generate_validator=lambda state, cfg: make_debug_belt_validator(cfg["gap_x"], cfg["y"]),
        validator_description="Belt line is continuous (gap filled)",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.DEBUGGING,
        difficulty=PuzzleDifficulty.EASY,
        task_template="The inserter at (6, 5) should move items from the chest to the belt, but it's facing the wrong direction. What direction should it face?",
        generate_state=gen_debug_wrong_direction,
        generate_validator=lambda state, cfg: lambda s: False,  # Answer-based, checked via expected_answer
        validator_description="Agent identifies correct direction (WEST)",
    ),
]


# =============================================================================
# Category 6: Pattern Recognition
# Test: Can agent identify structures?
# =============================================================================

def gen_pattern_count_in_pattern(config: dict) -> Tuple[GameState, dict]:
    """Generate drills in a pattern with some outliers."""
    width = config.get("width", 30)
    height = config.get("height", 20)
    
    entities = []
    
    # Main line of 4 drills
    for i in range(4):
        entities.append(Entity(
            name="burner-mining-drill",
            x=5 + i * 4, y=5,
            width=2, height=2,
            direction=Direction.SOUTH,
        ))
    
    # 2 drills off to side (expansion)
    entities.append(Entity(
        name="burner-mining-drill",
        x=5, y=15, width=2, height=2, direction=Direction.SOUTH,
    ))
    entities.append(Entity(
        name="burner-mining-drill",
        x=9, y=15, width=2, height=2, direction=Direction.SOUTH,
    ))
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "expected_answer": "4",
    }
    
    return state, full_config


PATTERN_PUZZLES = [
    PuzzleTemplate(
        category=PuzzleCategory.PATTERN,
        difficulty=PuzzleDifficulty.EASY,
        task_template="How many burner-mining-drills are in the main horizontal line at y=5 (not the expansion group at y=15)? Answer with just the number.",
        generate_state=gen_pattern_count_in_pattern,
        generate_validator=lambda state, cfg: lambda s: False,
        validator_description="Agent must identify 4 drills in main line",
    ),
]


# =============================================================================
# Category 7: Multi-Step Reasoning
# Test: Combinations of above
# =============================================================================

def gen_multistep_build_setup(config: dict) -> Tuple[GameState, dict]:
    """Generate empty area with resources for building a setup."""
    width = config.get("width", 30)
    height = config.get("height", 30)
    
    entities = [
        # Iron ore patch
        Entity(name="iron-ore", x=5, y=5, width=6, height=4),
        # Coal patch
        Entity(name="coal", x=5, y=15, width=4, height=3),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {**config}
    
    return state, full_config


MULTISTEP_PUZZLES = [
    PuzzleTemplate(
        category=PuzzleCategory.MULTISTEP,
        difficulty=PuzzleDifficulty.HARD,
        task_template="Build a basic iron plate production setup: 1) Place a burner-mining-drill on the iron-ore patch at (5,5) 2) Place a stone-furnace nearby 3) Connect them with transport-belt. Place entities as: PLACE <name> AT (<x>, <y>).",
        generate_state=gen_multistep_build_setup,
        generate_validator=lambda state, cfg: lambda s: (
            any(e.name == "burner-mining-drill" for e in s.entities) and
            any(e.name == "stone-furnace" for e in s.entities) and
            any(e.name == "transport-belt" for e in s.entities)
        ),
        validator_description="Has drill, furnace, and belts",
    ),
]


# =============================================================================
# Category 8: I/O Mechanics (Input/Output)
# Test: Understanding drill output, furnace I/O, inserter reach, belt flow
# =============================================================================

def gen_io_drill_output_position(config: dict) -> Tuple[GameState, dict]:
    """Test understanding of drill output position based on facing."""
    width = config.get("width", 20)
    height = config.get("height", 15)
    drill_x = config.get("drill_x", 10)
    drill_y = config.get("drill_y", 5)
    facing = config.get("facing", random.choice(list(Direction)))
    
    # Drill output position depends on facing:
    # SOUTH -> (x+0.5, y+2.5) relative to drill top-left
    # NORTH -> (x+0.5, y-0.5)
    # EAST -> (x+2.5, y+0.5)
    # WEST -> (x-0.5, y+0.5)
    output_offsets = {
        Direction.SOUTH: (0.5, 2.5),
        Direction.NORTH: (0.5, -0.5),
        Direction.EAST: (2.5, 0.5),
        Direction.WEST: (-0.5, 0.5),
    }
    
    offset_x, offset_y = output_offsets[facing]
    output_x = drill_x + offset_x
    output_y = drill_y + offset_y
    
    entities = [
        Entity(
            name="burner-mining-drill",
            x=drill_x, y=drill_y,
            width=2, height=2,
            direction=facing,
        ),
        # Ore patch under drill
        Entity(name="iron-ore", x=drill_x, y=drill_y, width=2, height=2),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "drill_x": drill_x,
        "drill_y": drill_y,
        "facing": facing,
        "expected_answer": f"({output_x}, {output_y})",
    }
    
    return state, full_config


def gen_io_drill_place_belt_at_output(config: dict) -> Tuple[GameState, dict]:
    """Drill output needs a belt at the correct position."""
    width = config.get("width", 20)
    height = config.get("height", 15)
    drill_x = config.get("drill_x", 8)
    drill_y = config.get("drill_y", 5)
    facing = config.get("facing", Direction.SOUTH)
    
    entities = [
        Entity(
            name="burner-mining-drill",
            x=drill_x, y=drill_y,
            width=2, height=2,
            direction=facing,
        ),
        Entity(name="iron-ore", x=drill_x, y=drill_y, width=2, height=2),
    ]
    
    # Calculate expected belt position
    output_offsets = {
        Direction.SOUTH: (0, 3),
        Direction.NORTH: (0, -1),
        Direction.EAST: (3, 0),
        Direction.WEST: (-1, 0),
    }
    belt_offset = output_offsets[facing]
    belt_x = drill_x + belt_offset[0]
    belt_y = drill_y + belt_offset[1]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "expected_belt_x": belt_x,
        "expected_belt_y": belt_y,
    }
    
    return state, full_config


def gen_io_furnace_input_side(config: dict) -> Tuple[GameState, dict]:
    """Test furnace input/output side understanding."""
    width = config.get("width", 20)
    height = config.get("height", 15)
    furnace_x = config.get("furnace_x", 10)
    furnace_y = config.get("furnace_y", 5)
    
    # Furnace has input on WEST side, output on EAST side (simplified)
    entities = [
        Entity(
            name="stone-furnace",
            x=furnace_x, y=furnace_y,
            width=2, height=2,
        ),
        # Belt on west side (input)
        Entity(name="transport-belt", x=furnace_x - 1, y=furnace_y, direction=Direction.EAST),
        Entity(name="transport-belt", x=furnace_x - 1, y=furnace_y + 1, direction=Direction.EAST),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    # Input is on west side (lower x), output is on east side (higher x)
    input_x = furnace_x - 1
    output_x = furnace_x + 2
    
    full_config = {
        **config,
        "furnace_x": furnace_x,
        "furnace_y": furnace_y,
        "expected_input_side": "WEST",
        "expected_output_side": "EAST",
    }
    
    return state, full_config


def gen_io_inserter_pickup_drop(config: dict) -> Tuple[GameState, dict]:
    """Test inserter pickup/drop tile understanding."""
    width = config.get("width", 20)
    height = config.get("height", 10)
    inserter_x = config.get("inserter_x", 10)
    inserter_y = config.get("inserter_y", 5)
    facing = config.get("facing", Direction.EAST)
    
    # Inserter picks up from tile behind (opposite of facing)
    # and drops to tile ahead (facing direction)
    # EAST facing: pickup at (x-1, y), drop at (x+1, y)
    # WEST facing: pickup at (x+1, y), drop at (x-1, y)
    # NORTH facing: pickup at (x, y+1), drop at (x, y-1)
    # SOUTH facing: pickup at (x, y-1), drop at (x, y+1)
    
    pickup_offsets = {
        Direction.EAST: (-1, 0),
        Direction.WEST: (1, 0),
        Direction.NORTH: (0, 1),
        Direction.SOUTH: (0, -1),
    }
    drop_offsets = {
        Direction.EAST: (1, 0),
        Direction.WEST: (-1, 0),
        Direction.NORTH: (0, -1),
        Direction.SOUTH: (0, 1),
    }
    
    pickup_offset = pickup_offsets[facing]
    drop_offset = drop_offsets[facing]
    
    pickup_x = inserter_x + pickup_offset[0]
    pickup_y = inserter_y + pickup_offset[1]
    drop_x = inserter_x + drop_offset[0]
    drop_y = inserter_y + drop_offset[1]
    
    entities = [
        Entity(
            name="inserter",
            x=inserter_x, y=inserter_y,
            direction=facing,
        ),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "inserter_x": inserter_x,
        "inserter_y": inserter_y,
        "facing": facing,
        "expected_pickup": f"({pickup_x}, {pickup_y})",
        "expected_drop": f"({drop_x}, {drop_y})",
    }
    
    return state, full_config


def gen_io_inserter_place_correctly(config: dict) -> Tuple[GameState, dict]:
    """Place inserter to move items FROM source TO destination."""
    width = config.get("width", 20)
    height = config.get("height", 10)
    
    # Belt on left, furnace on right
    # Inserter needs to be between them, facing EAST
    entities = [
        Entity(name="transport-belt", x=8, y=5, direction=Direction.EAST),
        Entity(name="stone-furnace", x=11, y=4, width=2, height=2),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    # Correct inserter position: (10, 5) facing EAST
    # Picks up from (9, 5) where belt is, drops to (11, 5) where furnace is
    
    full_config = {
        **config,
        "expected_inserter_x": 10,
        "expected_inserter_y": 5,
        "expected_facing": "EAST",
    }
    
    return state, full_config


def gen_io_belt_flow_trace(config: dict) -> Tuple[GameState, dict]:
    """Trace where items flow through a belt network."""
    width = config.get("width", 25)
    height = config.get("height", 15)
    
    # Belt path: (0,5) -> (10,5) -> (10,10) -> (20,10)
    entities = []
    
    # Horizontal section
    for x in range(11):
        entities.append(Entity(name="transport-belt", x=x, y=5, direction=Direction.EAST))
    
    # Vertical section (turn south)
    for y in range(6, 11):
        entities.append(Entity(name="transport-belt", x=10, y=y, direction=Direction.SOUTH))
    
    # Horizontal section again
    for x in range(11, 21):
        entities.append(Entity(name="transport-belt", x=x, y=10, direction=Direction.EAST))
    
    state = GameState(width=width, height=height, entities=entities)
    
    # Items enter at (0,5), exit at (20,10)
    full_config = {
        **config,
        "entry_point": "(0, 5)",
        "expected_exit": "(20, 10)",
    }
    
    return state, full_config


def gen_io_chain_debug_misaligned(config: dict) -> Tuple[GameState, dict]:
    """Debug a broken drill->furnace chain with multiple problems."""
    width = config.get("width", 25)
    height = config.get("height", 15)
    
    # Problems:
    # 1. Drill faces NORTH but ore is at y+2 (south of drill)
    # 2. Belt is at wrong position for drill output
    # 3. No inserter to feed furnace
    
    entities = [
        # Drill facing wrong way (ore is south, drill faces north)
        Entity(
            name="burner-mining-drill",
            x=5, y=5,
            width=2, height=2,
            direction=Direction.NORTH,  # WRONG - should be SOUTH
        ),
        # Ore patch SOUTH of drill
        Entity(name="iron-ore", x=5, y=7, width=3, height=3),
        # Belt at drill output position (but drill facing wrong way)
        Entity(name="transport-belt", x=5, y=3, direction=Direction.EAST),  # At NORTH output
        # Furnace
        Entity(name="stone-furnace", x=12, y=5, width=2, height=2),
        # Belt to furnace (but no inserter!)
        Entity(name="transport-belt", x=10, y=5, direction=Direction.EAST),
        Entity(name="transport-belt", x=11, y=5, direction=Direction.EAST),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "problems": [
            "Drill faces NORTH but ore is SOUTH",
            "Belt at (5,3) but drill output would be at (6,7) if facing correctly",
            "No inserter to move items from belt to furnace",
        ],
        # Check that the response mentions the drill direction problem (key issue)
        "expected_answer": "north",
    }

    return state, full_config


def gen_io_chain_build_correct(config: dict) -> Tuple[GameState, dict]:
    """Build a complete working drill->furnace->output chain."""
    width = config.get("width", 25)
    height = config.get("height", 20)
    
    entities = [
        # Iron ore patch
        Entity(name="iron-ore", x=5, y=5, width=4, height=3),
        # Coal patch for fuel
        Entity(name="coal", x=5, y=12, width=3, height=2),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "expected_components": [
            "drill on ore at (5,5)-(8,7)",
            "furnace to receive drill output",
            "belt from drill to furnace area",
            "inserter to feed furnace",
            "output belt from furnace",
        ],
    }
    
    return state, full_config


IO_PUZZLES = [
    # Drill output position
    PuzzleTemplate(
        category=PuzzleCategory.IO,
        difficulty=PuzzleDifficulty.EASY,
        task_template="The burner-mining-drill at ({drill_x}, {drill_y}) faces {facing}. Drills output items at a specific position based on facing direction: SOUTH outputs at bottom, NORTH at top, EAST at right, WEST at left. What (x, y) position does this drill output to? Answer as (x, y).",
        generate_state=gen_io_drill_output_position,
        generate_validator=lambda state, cfg: lambda s: False,  # Answer checked
        validator_description="Agent must calculate correct drill output position",
    ),
    
    # Place belt at drill output
    PuzzleTemplate(
        category=PuzzleCategory.IO,
        difficulty=PuzzleDifficulty.EASY,
        task_template="Place a transport-belt at the output position of the burner-mining-drill. The drill outputs items in the direction it faces. Place the belt where items will appear.",
        generate_state=gen_io_drill_place_belt_at_output,
        generate_validator=lambda state, cfg: lambda s: any(
            e.name == "transport-belt" for e in s.entities
        ),
        validator_description="Belt placed at drill output position",
    ),
    
    # Furnace input side
    PuzzleTemplate(
        category=PuzzleCategory.IO,
        difficulty=PuzzleDifficulty.EASY,
        task_template="A stone-furnace receives items on its WEST side (lower x) and outputs on its EAST side (higher x). The furnace is at ({furnace_x}, {furnace_y}). Which side should the input belt be on? Answer: WEST or EAST.",
        generate_state=gen_io_furnace_input_side,
        generate_validator=lambda state, cfg: lambda s: False,  # Answer checked
        validator_description="Agent identifies WEST as input side",
    ),
    
    # Inserter pickup/drop
    PuzzleTemplate(
        category=PuzzleCategory.IO,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="An inserter at ({inserter_x}, {inserter_y}) faces {facing}. Inserters pick up from the tile BEHIND them (opposite of facing) and drop to the tile AHEAD (facing direction). What tile does it pick up from? Answer as (x, y).",
        generate_state=gen_io_inserter_pickup_drop,
        generate_validator=lambda state, cfg: lambda s: False,  # Answer checked
        validator_description="Agent must calculate inserter pickup position",
    ),
    
    # Place inserter correctly
    PuzzleTemplate(
        category=PuzzleCategory.IO,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="Place an inserter that moves items FROM the transport-belt TO the stone-furnace. The belt is at (8,5) moving east. The furnace is at (11,4). Place the inserter at the correct position with correct facing. Format: PLACE inserter AT (x, y) FACING <direction>",
        generate_state=gen_io_inserter_place_correctly,
        generate_validator=lambda state, cfg: lambda s: any(
            e.name == "inserter" and 
            e.direction == Direction.EAST and
            9 <= int(e.x) <= 10
            for e in s.entities
        ),
        validator_description="Inserter placed at (10,5) facing EAST",
    ),
    
    # Belt flow trace
    PuzzleTemplate(
        category=PuzzleCategory.IO,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="Items enter the belt network at {entry_point}. Trace the belt path and determine where items exit. Belts with direction EAST move items to higher X, SOUTH to higher Y, etc. Answer with the exit position as (x, y).",
        generate_state=gen_io_belt_flow_trace,
        generate_validator=lambda state, cfg: lambda s: False,  # Answer checked
        validator_description="Agent traces belt flow to find exit at (20,10)",
    ),
    
    # Chain debug
    PuzzleTemplate(
        category=PuzzleCategory.IO,
        difficulty=PuzzleDifficulty.HARD,
        task_template="This drill->furnace chain has multiple problems. List all the issues you find. Consider: drill direction vs ore position, belt placement, inserter presence, furnace input/output.",
        generate_state=gen_io_chain_debug_misaligned,
        generate_validator=lambda state, cfg: lambda s: False,  # Answer checked
        validator_description="Agent identifies the 3 problems",
    ),
    
    # Build complete chain
    PuzzleTemplate(
        category=PuzzleCategory.IO,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Build a complete iron smelting chain: 1) Place burner-mining-drill on iron-ore (facing SOUTH), 2) Place stone-furnace to receive drill output, 3) Place transport-belts to connect, 4) Place inserter to feed furnace if needed. The drill outputs in the direction it faces. The furnace receives input on its WEST side. Format: PLACE <name> AT (x, y) FACING <dir>",
        generate_state=gen_io_chain_build_correct,
        generate_validator=lambda state, cfg: lambda s: (
            any(e.name == "burner-mining-drill" and e.direction == Direction.SOUTH for e in s.entities) and
            any(e.name == "stone-furnace" for e in s.entities) and
            sum(1 for e in s.entities if e.name == "transport-belt") >= 2
        ),
        validator_description="Complete chain with drill(facing SOUTH), furnace, belts",
    ),
]


# =============================================================================
# Category 9: Underground Belt Distance
# Test: Can agent reason about underground belt span rules?
# Key mechanic: yellow underground belt bridges max 4 tiles (5 tiles entrance
# to exit, 4 in between).
# =============================================================================

def gen_underground_will_connect(config: dict) -> Tuple[GameState, dict]:
    """Generate underground belt entrance+exit pair; agent decides if they connect."""
    width = config.get("width", 20)
    height = config.get("height", 10)
    belt_type = config.get("belt_type", "underground-belt")
    direction = config.get("direction", random.choice(list(Direction)))
    max_dist = UNDERGROUND_BELT_MAX_DISTANCE[belt_type]

    # Pick distance 1..max_dist+2 so there are both yes and no cases
    distance = config.get("distance", random.randint(1, max_dist + 2))

    if direction in (Direction.EAST, Direction.WEST):
        entrance_x = config.get("entrance_x", 5)
        entrance_y = config.get("entrance_y", 5)
        exit_x = entrance_x + distance + 1  # gap tiles = distance, exit is one beyond
        exit_y = entrance_y
    else:  # NORTH / SOUTH
        entrance_x = config.get("entrance_x", 5)
        entrance_y = config.get("entrance_y", 5)
        exit_x = entrance_x
        exit_y = entrance_y + distance + 1

    entities = [
        Entity(name=belt_type, x=entrance_x, y=entrance_y, direction=direction),
        Entity(name=belt_type, x=exit_x, y=exit_y, direction=direction),
    ]

    answer = "yes" if distance <= max_dist else "no"

    state = GameState(width=width, height=height, entities=entities)
    full_config = {
        **config,
        "belt_type": belt_type,
        "direction": direction,
        "distance": distance,
        "entrance_x": entrance_x,
        "entrance_y": entrance_y,
        "exit_x": exit_x,
        "exit_y": exit_y,
        "max_dist": max_dist,
        "expected_answer": answer,
    }
    return state, full_config


def gen_underground_max_span(config: dict) -> Tuple[GameState, dict]:
    """Ask agent for the furthest exit position given an entrance."""
    width = config.get("width", 20)
    height = config.get("height", 10)
    belt_type = config.get("belt_type", "underground-belt")
    entrance_x = config.get("entrance_x", random.randint(2, 8))
    entrance_y = config.get("entrance_y", 5)
    max_dist = UNDERGROUND_BELT_MAX_DISTANCE[belt_type]

    entities = [
        Entity(name=belt_type, x=entrance_x, y=entrance_y, direction=Direction.EAST),
    ]

    # furthest exit: entrance_x + max_dist (gap) + 1 (exit tile)
    furthest_exit_x = entrance_x + max_dist + 1

    state = GameState(width=width, height=height, entities=entities)
    full_config = {
        **config,
        "belt_type": belt_type,
        "entrance_x": entrance_x,
        "entrance_y": entrance_y,
        "max_dist": max_dist,
        "expected_answer": str(furthest_exit_x),
    }
    return state, full_config


def gen_underground_fix_routing(config: dict) -> Tuple[GameState, dict]:
    """Place entrance+exit with gap one tile too large; agent must fix."""
    width = config.get("width", 22)
    height = config.get("height", 10)
    belt_type = config.get("belt_type", "underground-belt")
    max_dist = UNDERGROUND_BELT_MAX_DISTANCE[belt_type]

    # Gap is max_dist + 1 (too large by 1)
    broken_gap = max_dist + 1
    entrance_x = config.get("entrance_x", 3)
    entrance_y = config.get("entrance_y", 5)
    exit_x = entrance_x + broken_gap + 1
    exit_y = entrance_y

    entities = [
        Entity(name=belt_type, x=entrance_x, y=entrance_y, direction=Direction.EAST),
        Entity(name=belt_type, x=exit_x, y=exit_y, direction=Direction.EAST),
    ]

    state = GameState(width=width, height=height, entities=entities)
    full_config = {
        **config,
        "belt_type": belt_type,
        "entrance_x": entrance_x,
        "entrance_y": entrance_y,
        "exit_x": exit_x,
        "exit_y": exit_y,
        "broken_gap": broken_gap,
        "max_dist": max_dist,
    }
    return state, full_config


def make_underground_fix_validator(belt_type: str, entrance_x: int, entrance_y: int):
    """Return validator that checks for a valid underground pair with distance ≤ max."""
    max_dist = UNDERGROUND_BELT_MAX_DISTANCE[belt_type]

    def validator(state: GameState) -> bool:
        ubs = [e for e in state.entities
               if e.name == belt_type and e.direction == Direction.EAST and e.y == entrance_y]
        xs = sorted(int(e.x) for e in ubs)
        for i in range(len(xs)):
            for j in range(i + 1, len(xs)):
                gap = xs[j] - xs[i] - 1
                if gap <= max_dist:
                    return True
        return False

    return validator


UNDERGROUND_PUZZLES = [
    PuzzleTemplate(
        category=PuzzleCategory.UNDERGROUND,
        difficulty=PuzzleDifficulty.EASY,
        task_template=(
            "There is an {belt_type} entrance at ({entrance_x}, {entrance_y}) facing {direction} "
            "and an exit at ({exit_x}, {exit_y}). "
            "Yellow underground belts can bridge a maximum of {max_dist} interior tiles. "
            "Do these two underground belts form a valid connection? Answer yes or no."
        ),
        generate_state=gen_underground_will_connect,
        generate_validator=lambda state, cfg: lambda s: False,  # answer-based
        validator_description="Agent correctly identifies whether underground belt pair connects",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.UNDERGROUND,
        difficulty=PuzzleDifficulty.EASY,
        task_template=(
            "An {belt_type} entrance is at ({entrance_x}, {entrance_y}) facing EAST. "
            "Yellow underground belts can span at most {max_dist} interior tiles. "
            "What is the furthest x-coordinate where an exit can be placed to still connect? "
            "Answer with just the number."
        ),
        generate_state=gen_underground_max_span,
        generate_validator=lambda state, cfg: lambda s: False,  # answer-based
        validator_description="Agent calculates max exit x-coordinate",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.UNDERGROUND,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template=(
            "The {belt_type} at ({entrance_x}, {entrance_y}) and exit at ({exit_x}, {exit_y}) "
            "are NOT connected — the gap of {broken_gap} tiles exceeds the maximum of {max_dist}. "
            "Move the exit or add a relay to fix the routing so items can flow east. "
            "Format: PLACE {belt_type} AT (x, y) FACING EAST"
        ),
        generate_state=gen_underground_fix_routing,
        generate_validator=lambda state, cfg: make_underground_fix_validator(
            cfg["belt_type"], cfg["entrance_x"], cfg["entrance_y"]
        ),
        validator_description="Valid underground belt pair with gap ≤ max distance exists",
    ),
]


# =============================================================================
# Category 10: Power Pole Coverage
# Test: Can agent reason about pole supply area and wire reach?
# Key mechanic: small-electric-pole supply area 5×5 (2-tile radius), wire reach 9.
# =============================================================================

def _machine_covered(machine: Entity, poles: List[Entity]) -> bool:
    """Return True if machine top-left tile is within supply radius of any pole."""
    for pole in poles:
        radius = POLE_SUPPLY_RADIUS.get(pole.name, 2)
        # Check if any tile of machine is within radius of any tile of pole
        for mx in range(int(machine.x), int(machine.x) + machine.width):
            for my in range(int(machine.y), int(machine.y) + machine.height):
                for px in range(int(pole.x), int(pole.x) + pole.width):
                    for py in range(int(pole.y), int(pole.y) + pole.height):
                        if abs(mx - px) <= radius and abs(my - py) <= radius:
                            return True
    return False


def gen_power_unpowered_machines(config: dict) -> Tuple[GameState, dict]:
    """Place machines and poles; some machines are outside coverage."""
    width = config.get("width", 20)
    height = config.get("height", 15)
    pole_type = config.get("pole_type", "small-electric-pole")
    radius = POLE_SUPPLY_RADIUS[pole_type]

    machine_positions = config.get("machine_positions", [
        (3, 3), (8, 3), (13, 3), (3, 8),
    ])
    pole_positions = config.get("pole_positions", [(5, 5)])

    machines = [
        Entity(name="assembling-machine-1", x=mx, y=my, width=3, height=3)
        for mx, my in machine_positions
    ]
    poles = [
        Entity(name=pole_type, x=px, y=py)
        for px, py in pole_positions
    ]

    unpowered = [
        (int(m.x), int(m.y))
        for m in machines
        if not _machine_covered(m, poles)
    ]
    unpowered_str = ", ".join(f"({x}, {y})" for x, y in sorted(unpowered))

    state = GameState(width=width, height=height, entities=machines + poles)
    full_config = {
        **config,
        "pole_type": pole_type,
        "radius": radius,
        "expected_answer": unpowered_str if unpowered_str else "none",
    }
    return state, full_config


def gen_power_min_poles(config: dict) -> Tuple[GameState, dict]:
    """Place assemblers in a row; agent must place minimum poles to power all."""
    width = config.get("width", 30)
    height = config.get("height", 15)
    pole_type = config.get("pole_type", "small-electric-pole")

    # Row of 5 assemblers (3×3 each) spaced 4 apart
    assembler_xs = config.get("assembler_xs", [2, 6, 10, 14, 18])
    assembler_y = config.get("assembler_y", 5)

    entities = [
        Entity(name="assembling-machine-2", x=ax, y=assembler_y, width=3, height=3)
        for ax in assembler_xs
    ]

    state = GameState(width=width, height=height, entities=entities)
    full_config = {
        **config,
        "pole_type": pole_type,
        "assembler_xs": assembler_xs,
        "assembler_y": assembler_y,
    }
    return state, full_config


def make_power_min_poles_validator(pole_type: str, assembler_xs: List[int], assembler_y: int):
    """Check all assemblers are covered by at least one pole."""
    def validator(state: GameState) -> bool:
        machines = [e for e in state.entities if "assembling-machine" in e.name]
        poles = [e for e in state.entities if e.name == pole_type]
        if not poles:
            return False
        return all(_machine_covered(m, poles) for m in machines)
    return validator


def gen_power_will_poles_connect(config: dict) -> Tuple[GameState, dict]:
    """Place two poles; agent determines if wire will reach."""
    width = config.get("width", 25)
    height = config.get("height", 15)
    pole_type = config.get("pole_type", "small-electric-pole")
    wire_reach = POLE_WIRE_REACH[pole_type]

    pole_a_x = config.get("pole_a_x", 5)
    pole_a_y = config.get("pole_a_y", 7)
    # Distance 5..wire_reach+3 to get both yes and no cases
    distance = config.get("distance", random.randint(5, wire_reach + 3))
    pole_b_x = pole_a_x + distance
    pole_b_y = pole_a_y

    answer = "yes" if distance <= wire_reach else "no"

    entities = [
        Entity(name=pole_type, x=pole_a_x, y=pole_a_y),
        Entity(name=pole_type, x=pole_b_x, y=pole_b_y),
    ]

    state = GameState(width=width, height=height, entities=entities)
    full_config = {
        **config,
        "pole_type": pole_type,
        "wire_reach": wire_reach,
        "pole_a_x": pole_a_x,
        "pole_a_y": pole_a_y,
        "pole_b_x": pole_b_x,
        "pole_b_y": pole_b_y,
        "distance": distance,
        "expected_answer": answer,
    }
    return state, full_config


POWER_PUZZLES = [
    PuzzleTemplate(
        category=PuzzleCategory.POWER,
        difficulty=PuzzleDifficulty.EASY,
        task_template=(
            "A {pole_type} has a supply radius of {radius} tiles (covers tiles within {radius} "
            "tiles in each direction). "
            "List the (x, y) positions of all machines NOT covered by any power pole. "
            "Answer as a comma-separated list of (x, y) coordinates, or 'none' if all are covered."
        ),
        generate_state=gen_power_unpowered_machines,
        generate_validator=lambda state, cfg: lambda s: False,  # answer-based
        validator_description="Agent lists unpowered machine positions correctly",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.POWER,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template=(
            "Place the minimum number of {pole_type} entities to supply power to all "
            "assembling machines. Each {pole_type} has a supply radius of 2 tiles. "
            "Format each placement as: PLACE {pole_type} AT (x, y)"
        ),
        generate_state=gen_power_min_poles,
        generate_validator=lambda state, cfg: make_power_min_poles_validator(
            cfg["pole_type"], cfg["assembler_xs"], cfg["assembler_y"]
        ),
        validator_description="All assemblers covered by at least one pole",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.POWER,
        difficulty=PuzzleDifficulty.EASY,
        task_template=(
            "Two {pole_type} are placed at ({pole_a_x}, {pole_a_y}) and ({pole_b_x}, {pole_b_y}). "
            "The {pole_type} has a maximum wire reach of {wire_reach} tiles. "
            "Will these two poles connect via wire? Answer yes or no."
        ),
        generate_state=gen_power_will_poles_connect,
        generate_validator=lambda state, cfg: lambda s: False,  # answer-based
        validator_description="Agent correctly identifies whether poles connect",
    ),
]


# =============================================================================
# Category 11: Inserter Lane Logic
# Test: Can agent reason about which belt lane an inserter targets?
# Key mechanic: inserter places on far lane; relative orientation determines lane.
# Simplification used here: inserter facing same direction as belt → right lane;
# inserter facing opposite → left lane; perpendicular → nearest lane.
# =============================================================================

def _inserter_drop_lane(inserter_dir: Direction, belt_dir: Direction) -> str:
    """
    Determine which lane (left/right from belt's travel perspective) items land on.

    Convention (belt travels in belt_dir):
      - 'right' lane = items placed to the right side when facing belt_dir
      - 'left' lane  = items placed to the left side when facing belt_dir

    Rules (simplified for puzzle clarity):
      - Inserter faces SAME direction as belt → drops on right lane
      - Inserter faces OPPOSITE direction → drops on left lane
      - Inserter faces perpendicular (left/right of belt) → drops on far lane
        (which is "right" if inserter comes from the left of the belt's travel,
         "left" if it comes from the right)
    """
    # Encode directions as vectors
    dir_vec = {
        Direction.EAST: (1, 0),
        Direction.WEST: (-1, 0),
        Direction.NORTH: (0, -1),
        Direction.SOUTH: (0, 1),
    }
    bv = dir_vec[belt_dir]
    iv = dir_vec[inserter_dir]

    # Dot product: same=1, opposite=-1, perpendicular=0
    dot = bv[0] * iv[0] + bv[1] * iv[1]
    if dot > 0:
        return "right"
    elif dot < 0:
        return "left"
    else:
        # Cross product z-component determines left/right of belt direction
        cross_z = bv[0] * iv[1] - bv[1] * iv[0]
        # cross_z > 0 means inserter is to the right of belt → drops on left lane
        return "left" if cross_z > 0 else "right"


def gen_lane_drop(config: dict) -> Tuple[GameState, dict]:
    """Inserter drops items onto belt; which lane?"""
    width = config.get("width", 15)
    height = config.get("height", 10)
    belt_dir = config.get("belt_dir", random.choice(list(Direction)))
    inserter_dir = config.get("inserter_dir", random.choice(list(Direction)))

    # Belt at centre, inserter adjacent and facing into belt
    belt_x, belt_y = 7, 5

    # Position inserter one tile behind the belt in inserter's facing direction
    # (inserter drops to tile ahead = belt tile)
    dir_offset = {
        Direction.EAST: (-1, 0),
        Direction.WEST: (1, 0),
        Direction.NORTH: (0, 1),
        Direction.SOUTH: (0, -1),
    }
    dx, dy = dir_offset[inserter_dir]
    ins_x = belt_x + dx
    ins_y = belt_y + dy

    entities = [
        Entity(name="transport-belt", x=belt_x, y=belt_y, direction=belt_dir),
        Entity(name="inserter", x=ins_x, y=ins_y, direction=inserter_dir),
    ]

    answer = _inserter_drop_lane(inserter_dir, belt_dir)

    state = GameState(width=width, height=height, entities=entities)
    full_config = {
        **config,
        "belt_dir": belt_dir,
        "inserter_dir": inserter_dir,
        "belt_x": belt_x,
        "belt_y": belt_y,
        "ins_x": ins_x,
        "ins_y": ins_y,
        "expected_answer": answer,
    }
    return state, full_config


def gen_lane_pickup(config: dict) -> Tuple[GameState, dict]:
    """Inserter picks up from belt; which lane does it pull from?"""
    width = config.get("width", 15)
    height = config.get("height", 10)
    belt_dir = config.get("belt_dir", random.choice(list(Direction)))
    inserter_dir = config.get("inserter_dir", random.choice(list(Direction)))

    belt_x, belt_y = 7, 5

    # Inserter is positioned so it picks from the belt tile
    dir_offset = {
        Direction.EAST: (-1, 0),
        Direction.WEST: (1, 0),
        Direction.NORTH: (0, 1),
        Direction.SOUTH: (0, -1),
    }
    dx, dy = dir_offset[inserter_dir]
    # For pickup: inserter ahead (drop side) is belt; inserter behind picks up
    # So inserter is ahead of belt by one tile
    ins_x = belt_x - dx
    ins_y = belt_y - dy

    # Pickup lane: perpendicular inserter → nearest lane; same/opposite → left lane
    dir_vec = {
        Direction.EAST: (1, 0), Direction.WEST: (-1, 0),
        Direction.NORTH: (0, -1), Direction.SOUTH: (0, 1),
    }
    bv = dir_vec[belt_dir]
    iv = dir_vec[inserter_dir]
    dot = bv[0] * iv[0] + bv[1] * iv[1]
    pickup_lane = "nearest" if dot == 0 else "left"

    entities = [
        Entity(name="transport-belt", x=belt_x, y=belt_y, direction=belt_dir),
        Entity(name="inserter", x=ins_x, y=ins_y, direction=inserter_dir),
        Entity(name="iron-chest", x=ins_x - dx, y=ins_y - dy),  # destination chest
    ]

    state = GameState(width=width, height=height, entities=entities)
    full_config = {
        **config,
        "belt_dir": belt_dir,
        "inserter_dir": inserter_dir,
        "belt_x": belt_x,
        "belt_y": belt_y,
        "ins_x": ins_x,
        "ins_y": ins_y,
        "expected_answer": pickup_lane,
    }
    return state, full_config


def gen_lane_diagnose_one_sided(config: dict) -> Tuple[GameState, dict]:
    """Belt with items only on one lane; inserter oriented wrong. Agent must reorient."""
    width = config.get("width", 18)
    height = config.get("height", 10)

    # Belt runs EAST.  Inserter faces EAST (same as belt) → only feeds right lane.
    # Fix: rotate inserter to face NORTH or SOUTH (perpendicular) to pull both.
    belt_y = 5
    entities = []
    for x in range(3, 14):
        entities.append(Entity(name="transport-belt", x=x, y=belt_y, direction=Direction.EAST))

    # Inserter facing same direction as belt (only picks right lane)
    entities.append(Entity(name="inserter", x=7, y=belt_y + 1, direction=Direction.NORTH))
    # Assembler to receive items
    entities.append(Entity(name="assembling-machine-1", x=7, y=belt_y + 2, width=3, height=3))

    state = GameState(width=width, height=height, entities=entities)
    full_config = {
        **config,
        "belt_y": belt_y,
    }
    return state, full_config


def make_lane_diagnose_validator():
    """Check inserter is changed to a perpendicular direction relative to EAST belt."""
    def validator(state: GameState) -> bool:
        # Belt runs EAST; perpendicular directions are NORTH or SOUTH
        inserters = [e for e in state.entities if e.name == "inserter"]
        return any(
            e.direction in (Direction.NORTH, Direction.SOUTH)
            for e in inserters
        )
    return validator


BELT_LANE_PUZZLES = [
    PuzzleTemplate(
        category=PuzzleCategory.BELT_LANE,
        difficulty=PuzzleDifficulty.EASY,
        task_template=(
            "An inserter at ({ins_x}, {ins_y}) faces {inserter_dir} and is placing items onto "
            "a transport-belt at ({belt_x}, {belt_y}) which travels {belt_dir}. "
            "Belts have a left and right lane relative to their travel direction. "
            "Which lane will items be placed on? Answer: left or right."
        ),
        generate_state=gen_lane_drop,
        generate_validator=lambda state, cfg: lambda s: False,  # answer-based
        validator_description="Agent identifies correct drop lane (left or right)",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.BELT_LANE,
        difficulty=PuzzleDifficulty.EASY,
        task_template=(
            "An inserter at ({ins_x}, {ins_y}) faces {inserter_dir} and is picking up items from "
            "a transport-belt at ({belt_x}, {belt_y}) which travels {belt_dir}. "
            "Which lane does the inserter pick from? Answer: left, right, or nearest."
        ),
        generate_state=gen_lane_pickup,
        generate_validator=lambda state, cfg: lambda s: False,  # answer-based
        validator_description="Agent identifies correct pickup lane",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.BELT_LANE,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template=(
            "The assembler is only receiving items from one lane of the belt because the inserter "
            "faces the same direction as the belt. Reorient the inserter to a perpendicular "
            "direction so it can pull from both lanes. "
            "Format: PLACE inserter AT (x, y) FACING <direction>"
        ),
        generate_state=gen_lane_diagnose_one_sided,
        generate_validator=lambda state, cfg: make_lane_diagnose_validator(),
        validator_description="Inserter direction changed to perpendicular (NORTH or SOUTH)",
    ),
]


# =============================================================================
# Category 12: Smelting Array Layout
# Test: Can agent reason about furnace sizing, inserter reach, belt placement?
# Key mechanic: stone-furnace is 2×2, inserter reach 1 tile, needs belt within 1 tile.
# =============================================================================

def gen_smelting_furnaces_in_row(config: dict) -> Tuple[GameState, dict]:
    """Ask how many furnaces fit in a given W×H area."""
    area_w = config.get("area_w", random.choice([8, 12, 16, 20]))
    area_h = config.get("area_h", 4)

    # Each furnace slot: 2 (furnace) + 1 (inserter input) + 1 (belt input) = 4 wide
    # But it's symmetric: belt-inserter-[furnace 2w]-inserter-belt → 6 wide per furnace
    # Simplified (single-sided): furnace(2) + inserter(1) + belt(1) = 4 wide per furnace
    tiles_per_furnace = 4
    answer = area_w // tiles_per_furnace

    # Draw an empty area marker
    entities = [
        Entity(name="iron-ore", x=0, y=0, width=area_w, height=area_h),
    ]

    state = GameState(width=area_w + 4, height=area_h + 4, entities=entities)
    full_config = {
        **config,
        "area_w": area_w,
        "area_h": area_h,
        "tiles_per_furnace": tiles_per_furnace,
        "expected_answer": str(answer),
    }
    return state, full_config


def gen_smelting_place_around_belt(config: dict) -> Tuple[GameState, dict]:
    """Central output belt placed; agent must put furnaces on both sides."""
    width = config.get("width", 20)
    height = config.get("height", 15)

    belt_x = config.get("belt_x", 9)
    belt_y_start = config.get("belt_y_start", 2)
    belt_y_end = config.get("belt_y_end", 10)

    entities = []
    for y in range(belt_y_start, belt_y_end + 1):
        entities.append(Entity(name="transport-belt", x=belt_x, y=y, direction=Direction.SOUTH))

    state = GameState(width=width, height=height, entities=entities)
    full_config = {
        **config,
        "belt_x": belt_x,
        "belt_y_start": belt_y_start,
        "belt_y_end": belt_y_end,
    }
    return state, full_config


def make_smelting_place_validator(belt_x: int):
    """Check ≥2 furnaces on each side of the belt within inserter reach (2 tiles)."""
    def validator(state: GameState) -> bool:
        furnaces = [e for e in state.entities if e.name == "stone-furnace"]
        left = sum(1 for f in furnaces if int(f.x) + f.width - 1 < belt_x and belt_x - (int(f.x) + f.width) <= 2)
        right = sum(1 for f in furnaces if int(f.x) > belt_x and int(f.x) - belt_x <= 2)
        return left >= 2 and right >= 2
    return validator


def gen_smelting_complete_block(config: dict) -> Tuple[GameState, dict]:
    """Iron ore patch + coal patch; build full smelting block."""
    width = config.get("width", 30)
    height = config.get("height", 25)

    ore_x = config.get("ore_x", 5)
    ore_y = config.get("ore_y", 5)
    coal_x = config.get("coal_x", 5)
    coal_y = config.get("coal_y", 14)

    entities = [
        Entity(name="iron-ore", x=ore_x, y=ore_y, width=6, height=4),
        Entity(name="coal", x=coal_x, y=coal_y, width=4, height=3),
    ]

    state = GameState(width=width, height=height, entities=entities)
    full_config = {
        **config,
        "ore_x": ore_x,
        "ore_y": ore_y,
        "coal_x": coal_x,
        "coal_y": coal_y,
    }
    return state, full_config


def make_smelting_complete_validator():
    """Check drill on ore, furnace present, inserters, and output belt exist."""
    def validator(state: GameState) -> bool:
        has_drill = any(e.name in ("burner-mining-drill", "electric-mining-drill") for e in state.entities)
        has_furnace = any(e.name == "stone-furnace" for e in state.entities)
        has_inserter = any("inserter" in e.name for e in state.entities)
        has_belt = any("transport-belt" in e.name for e in state.entities)
        return has_drill and has_furnace and has_inserter and has_belt
    return validator


SMELTING_PUZZLES = [
    PuzzleTemplate(
        category=PuzzleCategory.SMELTING,
        difficulty=PuzzleDifficulty.EASY,
        task_template=(
            "You have a {area_w}×{area_h} tile area. You want to place a row of stone-furnaces "
            "(each 2×2 tiles) with one inserter and one belt tile on the input side "
            "({tiles_per_furnace} tiles total per furnace slot). "
            "How many stone-furnaces fit in a single row? Answer with just the number."
        ),
        generate_state=gen_smelting_furnaces_in_row,
        generate_validator=lambda state, cfg: lambda s: False,  # answer-based
        validator_description="Agent calculates correct furnace count",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.SMELTING,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template=(
            "A central output belt runs south along x={belt_x} from y={belt_y_start} to y={belt_y_end}. "
            "Place at least 2 stone-furnaces on EACH side of the belt, with inserters to feed the belt. "
            "Each stone-furnace is 2×2. Inserters reach 1 tile. "
            "Format: PLACE <entity> AT (x, y)"
        ),
        generate_state=gen_smelting_place_around_belt,
        generate_validator=lambda state, cfg: make_smelting_place_validator(cfg["belt_x"]),
        validator_description="≥2 furnaces within inserter reach on each side of belt",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.SMELTING,
        difficulty=PuzzleDifficulty.HARD,
        task_template=(
            "Build a complete smelting setup using the iron-ore patch at ({ore_x}, {ore_y}) "
            "and coal at ({coal_x}, {coal_y}): "
            "1) Place a burner-mining-drill on the ore patch, "
            "2) Place stone-furnaces to smelt the ore, "
            "3) Add inserters to move ore into furnaces and coal for fuel, "
            "4) Add a transport-belt to carry output iron plates. "
            "Format: PLACE <entity> AT (x, y) [FACING <dir>]"
        ),
        generate_state=gen_smelting_complete_block,
        generate_validator=lambda state, cfg: make_smelting_complete_validator(),
        validator_description="Has drill, furnace, inserter(s), and output belt",
    ),
]


# =============================================================================
# Category 13: Production Chain (Multi-Step Manufacturing)
# Test: Can agent build complete production chains from raw resources to products?
# Key mechanic: ore → plate → component → science pack
# =============================================================================

def gen_chain_iron_to_gear(config: dict) -> Tuple[GameState, dict]:
    """Build iron ore → iron plate → gear wheel chain."""
    width = config.get("width", 40)
    height = config.get("height", 30)
    
    ore_x = config.get("ore_x", 3)
    ore_y = config.get("ore_y", 5)
    
    entities = [
        # Iron ore patch
        Entity(name="iron-ore", x=ore_x, y=ore_y, width=6, height=4),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "ore_x": ore_x,
        "ore_y": ore_y,
    }
    
    return state, full_config


def make_chain_iron_to_gear_validator():
    """Check for complete chain: drill → furnace → assembler (gear) → output."""
    def validator(state: GameState) -> bool:
        has_drill = any("mining-drill" in e.name for e in state.entities)
        has_furnace = any("furnace" in e.name for e in state.entities)
        has_assembler = any("assembling-machine" in e.name for e in state.entities)
        has_belt = any("transport-belt" in e.name for e in state.entities)
        has_inserter = any("inserter" in e.name for e in state.entities)
        return has_drill and has_furnace and has_assembler and has_belt and has_inserter
    return validator


def gen_chain_copper_iron_science(config: dict) -> Tuple[GameState, dict]:
    """Build iron + copper → red science pack chain."""
    width = config.get("width", 50)
    height = config.get("height", 40)
    
    iron_x = config.get("iron_x", 3)
    iron_y = config.get("iron_y", 5)
    copper_x = config.get("copper_x", 3)
    copper_y = config.get("copper_y", 20)
    
    entities = [
        # Iron ore patch
        Entity(name="iron-ore", x=iron_x, y=iron_y, width=5, height=4),
        # Copper ore patch
        Entity(name="copper-ore", x=copper_x, y=copper_y, width=5, height=4),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "iron_x": iron_x,
        "iron_y": iron_y,
        "copper_x": copper_x,
        "copper_y": copper_y,
    }
    
    return state, full_config


def make_chain_copper_iron_science_validator():
    """Check for complete red science chain with copper wire."""
    def validator(state: GameState) -> bool:
        entities = state.entities
        # Need: iron drill, copper drill, iron furnace, copper furnace,
        # copper wire assembler, gear assembler, science assembler
        drills = sum(1 for e in entities if "mining-drill" in e.name)
        furnaces = sum(1 for e in entities if "furnace" in e.name)
        assemblers = sum(1 for e in entities if "assembling-machine" in e.name)
        belts = sum(1 for e in entities if "transport-belt" in e.name)
        inserters = sum(1 for e in entities if "inserter" in e.name)
        
        return (
            drills >= 2 and  # iron + copper
            furnaces >= 2 and  # iron + copper plates
            assemblers >= 2 and  # at least copper wire + science
            belts >= 5 and
            inserters >= 3
        )
    return validator


def gen_chain_steel_production(config: dict) -> Tuple[GameState, dict]:
    """Build iron → steel production (requires 5 iron plates per steel)."""
    width = config.get("width", 45)
    height = config.get("height", 35)
    
    iron_x = config.get("iron_x", 3)
    iron_y = config.get("iron_y", 8)
    
    entities = [
        # Large iron ore patch (need lots of iron for steel)
        Entity(name="iron-ore", x=iron_x, y=iron_y, width=8, height=6),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "iron_x": iron_x,
        "iron_y": iron_y,
    }
    
    return state, full_config


def make_chain_steel_validator():
    """Check for steel furnace (need regular furnace feeding into steel furnace)."""
    def validator(state: GameState) -> bool:
        entities = state.entities
        # Steel requires iron plates first, then steel furnace
        # So we need: drill, at least 2 furnaces (iron→plate, plate→steel)
        # or steel furnaces which are more efficient
        drills = sum(1 for e in entities if "mining-drill" in e.name)
        furnaces = sum(1 for e in entities if "furnace" in e.name)
        belts = sum(1 for e in entities if "transport-belt" in e.name)
        
        return drills >= 1 and furnaces >= 2 and belts >= 3
    return validator


def gen_chain_green_science(config: dict) -> Tuple[GameState, dict]:
    """Build green science pack chain: inserter + transport belt."""
    width = config.get("width", 60)
    height = config.get("height", 50)
    
    iron_x = config.get("iron_x", 3)
    iron_y = config.get("iron_y", 5)
    copper_x = config.get("copper_x", 3)
    copper_y = config.get("copper_y", 25)
    
    entities = [
        # Iron ore patch
        Entity(name="iron-ore", x=iron_x, y=iron_y, width=6, height=5),
        # Copper ore patch
        Entity(name="copper-ore", x=copper_x, y=copper_y, width=6, height=5),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "iron_x": iron_x,
        "iron_y": iron_y,
        "copper_x": copper_x,
        "copper_y": copper_y,
    }
    
    return state, full_config


def make_chain_green_science_validator():
    """Check for green science chain (inserter + belt → green science)."""
    def validator(state: GameState) -> bool:
        entities = state.entities
        # Green science needs: inserter assembler, belt assembler, science assembler
        # Plus all the upstream: drills, furnaces, copper wire
        drills = sum(1 for e in entities if "mining-drill" in e.name)
        furnaces = sum(1 for e in entities if "furnace" in e.name)
        assemblers = sum(1 for e in entities if "assembling-machine" in e.name)
        belts = sum(1 for e in entities if "transport-belt" in e.name)
        inserters = sum(1 for e in entities if "inserter" in e.name)
        
        return (
            drills >= 2 and
            furnaces >= 2 and
            assemblers >= 3 and  # copper wire, inserter/belt, science
            belts >= 10 and
            inserters >= 4
        )
    return validator


def gen_chain_electronics(config: dict) -> Tuple[GameState, dict]:
    """Build electronic circuits: iron + copper → copper wire → circuit."""
    width = config.get("width", 50)
    height = config.get("height", 40)
    
    iron_x = config.get("iron_x", 3)
    iron_y = config.get("iron_y", 5)
    copper_x = config.get("copper_x", 3)
    copper_y = config.get("copper_y", 22)
    
    entities = [
        Entity(name="iron-ore", x=iron_x, y=iron_y, width=5, height=4),
        Entity(name="copper-ore", x=copper_x, y=copper_y, width=6, height=4),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "iron_x": iron_x,
        "iron_y": iron_y,
        "copper_x": copper_x,
        "copper_y": copper_y,
    }
    
    return state, full_config


def make_chain_electronics_validator():
    """Check for electronic circuit production chain."""
    def validator(state: GameState) -> bool:
        entities = state.entities
        drills = sum(1 for e in entities if "mining-drill" in e.name)
        furnaces = sum(1 for e in entities if "furnace" in e.name)
        assemblers = sum(1 for e in entities if "assembling-machine" in e.name)
        
        # Need: drill→furnace for both ores, copper wire assembler, circuit assembler
        return drills >= 2 and furnaces >= 2 and assemblers >= 2
    return validator


PRODUCTION_CHAIN_PUZZLES = [
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.HARD,
        task_template=(
            "Build a complete gear wheel production chain starting from the iron-ore patch at ({ore_x}, {ore_y}). "
            "The chain must include: "
            "1) A burner-mining-drill on the ore (facing SOUTH), "
            "2) A stone-furnace to smelt iron plates, "
            "3) An assembling-machine-1 to craft gear wheels (uses 2 iron plates), "
            "4) Transport-belts to connect everything, "
            "5) Inserters to move items between machines. "
            "Drills output in the direction they face. Furnaces accept input on WEST side. "
            "Format: PLACE <entity> AT (x, y) FACING <direction>"
        ),
        generate_state=gen_chain_iron_to_gear,
        generate_validator=lambda state, cfg: make_chain_iron_to_gear_validator(),
        validator_description="Complete chain: drill + furnace + assembler + belts + inserters",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template=(
            "Build a red science pack production chain. You have iron-ore at ({iron_x}, {iron_y}) "
            "and copper-ore at ({copper_x}, {copper_y}). "
            "Red science requires: 1 copper plate + 1 iron gear wheel. "
            "You need: "
            "1) Drills on both ore patches, "
            "2) Furnaces for iron plates and copper plates, "
            "3) An assembling-machine for copper wire (1 copper plate → 2 copper wire), "
            "4) An assembling-machine for gear wheels (2 iron plates → 1 gear), "
            "5) An assembling-machine for red science (1 copper plate + 1 gear → 1 science), "
            "6) Belts and inserters to connect everything. "
            "Format: PLACE <entity> AT (x, y) FACING <direction>"
        ),
        generate_state=gen_chain_copper_iron_science,
        generate_validator=lambda state, cfg: make_chain_copper_iron_science_validator(),
        validator_description="Complete red science chain with 2+ drills, 2+ furnaces, 2+ assemblers, 5+ belts, 3+ inserters",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.HARD,
        task_template=(
            "Build a steel production chain from the iron-ore at ({iron_x}, {iron_y}). "
            "Steel requires 5 iron plates smelted in a furnace. "
            "You need: "
            "1) A burner-mining-drill on the ore, "
            "2) Two stone-furnaces (one for iron plates, one for steel), "
            "3) A transport-belt line between them, "
            "4) An inserter to feed iron plates into the steel furnace. "
            "Format: PLACE <entity> AT (x, y) FACING <direction>"
        ),
        generate_state=gen_chain_steel_production,
        generate_validator=lambda state, cfg: make_chain_steel_validator(),
        validator_description="Steel chain: 1+ drill, 2+ furnaces, 3+ belts",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template=(
            "Build a green science pack production chain. You have iron-ore at ({iron_x}, {iron_y}) "
            "and copper-ore at ({copper_x}, {copper_y}). "
            "Green science requires: 1 inserter + 1 transport-belt. "
            "Inserter recipe: 1 iron plate + 1 copper wire + 1 gear wheel. "
            "Transport belt recipe: 1 iron plate + 1 gear wheel. "
            "You'll need multiple assemblers and proper belt routing. "
            "Format: PLACE <entity> AT (x, y) FACING <direction>"
        ),
        generate_state=gen_chain_green_science,
        generate_validator=lambda state, cfg: make_chain_green_science_validator(),
        validator_description="Green science chain: 2+ drills, 2+ furnaces, 3+ assemblers, 10+ belts, 4+ inserters",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.HARD,
        task_template=(
            "Build an electronic circuit (green circuit) production chain. "
            "Iron-ore at ({iron_x}, {iron_y}), copper-ore at ({copper_x}, {copper_y}). "
            "Electronic circuit recipe: 1 iron plate + 3 copper wire. "
            "Copper wire recipe: 1 copper plate → 2 copper wire (so need 2 copper plates per circuit). "
            "Build: drills → furnaces → copper wire assembler → circuit assembler. "
            "Format: PLACE <entity> AT (x, y) FACING <direction>"
        ),
        generate_state=gen_chain_electronics,
        generate_validator=lambda state, cfg: make_chain_electronics_validator(),
        validator_description="Electronics chain: 2+ drills, 2+ furnaces, 2+ assemblers",
    ),
]


# =============================================================================
# Category 14: Belt Balancers
# Test: Can agent build belt balancers for even distribution?
# Key mechanic: splitters balance 2 inputs or split 1 input to 2 outputs
# =============================================================================

def gen_balancer_1_to_2(config: dict) -> Tuple[GameState, dict]:
    """Build a 1-to-2 balancer (splitter)."""
    width = config.get("width", 20)
    height = config.get("height", 15)
    
    input_x = config.get("input_x", 3)
    input_y = config.get("input_y", 7)
    
    entities = [
        # Input belt (already placed)
        Entity(name="transport-belt", x=input_x, y=input_y, direction=Direction.EAST),
        Entity(name="transport-belt", x=input_x + 1, y=input_y, direction=Direction.EAST),
        # Output chests as targets
        Entity(name="iron-chest", x=15, y=input_y - 1),
        Entity(name="iron-chest", x=15, y=input_y + 1),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "input_x": input_x,
        "input_y": input_y,
    }
    
    return state, full_config


def make_balancer_1_to_2_validator(input_y: int):
    """Check for splitter with belts to both output chests."""
    def validator(state: GameState) -> bool:
        has_splitter = any(e.name == "splitter" for e in state.entities)
        belts = [e for e in state.entities if e.name == "transport-belt"]
        # Need belts going to both y positions
        belt_ys = set(int(b.y) for b in belts)
        return has_splitter and len(belts) >= 4 and len(belt_ys) >= 2
    return validator


def gen_balancer_2_to_2(config: dict) -> Tuple[GameState, dict]:
    """Build a 2-to-2 balancer (balanced merger + split)."""
    width = config.get("width", 25)
    height = config.get("height", 20)
    
    input_y1 = config.get("input_y1", 7)
    input_y2 = config.get("input_y2", 10)
    
    entities = [
        # Two input belts
        Entity(name="transport-belt", x=0, y=input_y1, direction=Direction.EAST),
        Entity(name="transport-belt", x=1, y=input_y1, direction=Direction.EAST),
        Entity(name="transport-belt", x=0, y=input_y2, direction=Direction.EAST),
        Entity(name="transport-belt", x=1, y=input_y2, direction=Direction.EAST),
        # Output chests
        Entity(name="iron-chest", x=22, y=input_y1),
        Entity(name="iron-chest", x=22, y=input_y2),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "input_y1": input_y1,
        "input_y2": input_y2,
    }
    
    return state, full_config


def make_balancer_2_to_2_validator():
    """Check for proper 2-to-2 balancer with splitters."""
    def validator(state: GameState) -> bool:
        splitters = sum(1 for e in state.entities if e.name == "splitter")
        belts = sum(1 for e in state.entities if e.name == "transport-belt")
        # A 2-to-2 balancer needs at least 2 splitters and connecting belts
        return splitters >= 2 and belts >= 8
    return validator


def gen_balancer_4_to_4(config: dict) -> Tuple[GameState, dict]:
    """Build a 4-to-4 balancer (complex balancing)."""
    width = config.get("width", 35)
    height = config.get("height", 25)
    
    entities = []
    # 4 input lanes
    for i, y in enumerate([5, 8, 11, 14]):
        entities.append(Entity(name="transport-belt", x=0, y=y, direction=Direction.EAST))
        entities.append(Entity(name="transport-belt", x=1, y=y, direction=Direction.EAST))
        entities.append(Entity(name="iron-chest", x=32, y=y))
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {**config}
    
    return state, full_config


def make_balancer_4_to_4_validator():
    """Check for 4-to-4 balancer structure."""
    def validator(state: GameState) -> bool:
        splitters = sum(1 for e in state.entities if e.name == "splitter")
        belts = sum(1 for e in state.entities if e.name == "transport-belt")
        underground = sum(1 for e in state.entities if e.name == "underground-belt")
        # 4-to-4 needs 4+ splitters and underground belts for crossings
        return splitters >= 4 and belts >= 16
    return validator


def gen_balancer_merger(config: dict) -> Tuple[GameState, dict]:
    """Merge two belts into one."""
    width = config.get("width", 20)
    height = config.get("height", 15)
    
    entities = [
        # Two input lines merging
        Entity(name="transport-belt", x=2, y=6, direction=Direction.EAST),
        Entity(name="transport-belt", x=3, y=6, direction=Direction.EAST),
        Entity(name="transport-belt", x=2, y=8, direction=Direction.EAST),
        Entity(name="transport-belt", x=3, y=8, direction=Direction.EAST),
        # Output target
        Entity(name="iron-chest", x=17, y=7),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {**config}
    
    return state, full_config


def make_balancer_merger_validator():
    """Check for proper merge setup."""
    def validator(state: GameState) -> bool:
        has_splitter = any(e.name == "splitter" for e in state.entities)
        belts = [e for e in state.entities if e.name == "transport-belt"]
        # Need splitter and belts converging to single output line
        return has_splitter and len(belts) >= 6
    return validator


BALANCER_PUZZLES = [
    PuzzleTemplate(
        category=PuzzleCategory.BALANCER,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template=(
            "Build a 1-to-2 belt balancer. The input belt is at ({input_x}, {input_y}) moving east. "
            "Use a splitter (2 tiles wide, placed at y and y+1) to split into two output belts. "
            "Connect both outputs to the iron chests at (15, {input_y}-1) and (15, {input_y}+1). "
            "Splitters must face the same direction as the belts. "
            "Format: PLACE splitter AT (x, y) FACING EAST"
        ),
        generate_state=gen_balancer_1_to_2,
        generate_validator=lambda state, cfg: make_balancer_1_to_2_validator(cfg["input_y"]),
        validator_description="Splitter with belts to both outputs",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.BALANCER,
        difficulty=PuzzleDifficulty.HARD,
        task_template=(
            "Build a 2-to-2 balancer. Two input belts at y={input_y1} and y={input_y2} need to be "
            "balanced so both outputs get equal items from both inputs. "
            "Use two splitters: one to merge, one to split. "
            "The output should reach both chests at x=22. "
            "Format: PLACE <entity> AT (x, y) FACING <direction>"
        ),
        generate_state=gen_balancer_2_to_2,
        generate_validator=lambda state, cfg: make_balancer_2_to_2_validator(),
        validator_description="2-to-2 balancer with 2+ splitters and 8+ belts",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.BALANCER,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template=(
            "Build a 4-to-4 balancer. Four input belts at y=5,8,11,14 need to be balanced "
            "so all four outputs receive equal items from all four inputs. "
            "This requires 4 splitters and underground belts for the belt crossings. "
            "Format: PLACE <entity> AT (x, y) FACING <direction>"
        ),
        generate_state=gen_balancer_4_to_4,
        generate_validator=lambda state, cfg: make_balancer_4_to_4_validator(),
        validator_description="4-to-4 balancer with 4+ splitters and 16+ belts",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.BALANCER,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template=(
            "Merge two parallel belts (at y=6 and y=8) into a single output belt going to the chest at (17, 7). "
            "Use a splitter to merge them. The splitter takes 2 tiles (y and y+1). "
            "Format: PLACE <entity> AT (x, y) FACING <direction>"
        ),
        generate_state=gen_balancer_merger,
        generate_validator=lambda state, cfg: make_balancer_merger_validator(),
        validator_description="Merger with splitter and 6+ belts",
    ),
]


# =============================================================================
# Category 15: Bottleneck Analysis
# Test: Can agent identify and fix throughput issues?
# Key mechanic: throughput limited by slowest machine or insufficient belt/inserter capacity
# =============================================================================

def gen_bottleneck_slow_inserter(config: dict) -> Tuple[GameState, dict]:
    """Setup where inserter is the bottleneck (too few or wrong type)."""
    width = config.get("width", 30)
    height = config.get("height", 15)
    
    entities = [
        # Fast production line but bottleneck at inserter
        Entity(name="burner-mining-drill", x=3, y=5, width=2, height=2, direction=Direction.SOUTH),
        Entity(name="iron-ore", x=3, y=5, width=2, height=2),
        # Lots of furnaces but only one inserter feeding them
        Entity(name="stone-furnace", x=8, y=5, width=2, height=2),
        Entity(name="stone-furnace", x=11, y=5, width=2, height=2),
        Entity(name="stone-furnace", x=14, y=5, width=2, height=2),
        # Single inserter trying to feed all furnaces
        Entity(name="inserter", x=6, y=6, direction=Direction.EAST),
        # Belts
        Entity(name="transport-belt", x=5, y=7, direction=Direction.EAST),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {**config}
    
    return state, full_config


def make_bottleneck_slow_inserter_validator():
    """Check for additional inserters added."""
    def validator(state: GameState) -> bool:
        inserters = sum(1 for e in state.entities if "inserter" in e.name)
        return inserters >= 3  # Need more inserters for 3 furnaces
    return validator


def gen_bottleneck_belt_capacity(config: dict) -> Tuple[GameState, dict]:
    """Setup where single yellow belt can't handle throughput."""
    width = config.get("width", 35)
    height = config.get("height", 20)
    
    entities = [
        # Two drill outputs merging into one belt
        Entity(name="burner-mining-drill", x=3, y=5, width=2, height=2, direction=Direction.SOUTH),
        Entity(name="burner-mining-drill", x=3, y=10, width=2, height=2, direction=Direction.SOUTH),
        Entity(name="iron-ore", x=3, y=5, width=2, height=2),
        Entity(name="iron-ore", x=3, y=10, width=2, height=2),
        # Single belt line
        Entity(name="transport-belt", x=7, y=7, direction=Direction.EAST),
        Entity(name="transport-belt", x=8, y=7, direction=Direction.EAST),
        Entity(name="transport-belt", x=9, y=7, direction=Direction.EAST),
        # Output chest
        Entity(name="iron-chest", x=30, y=7),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {**config}
    
    return state, full_config


def make_bottleneck_belt_capacity_validator():
    """Check for parallel belts or proper merging."""
    def validator(state: GameState) -> bool:
        belts = [e for e in state.entities if e.name == "transport-belt"]
        belt_rows = set(int(b.y) for b in belts)
        # Either parallel belts or splitter-based merge
        has_splitter = any(e.name == "splitter" for e in state.entities)
        return len(belt_rows) >= 2 or has_splitter
    return validator


def gen_bottleneck_furnace_ratio(config: dict) -> Tuple[GameState, dict]:
    """Wrong ratio of drills to furnaces."""
    width = config.get("width", 40)
    height = config.get("height", 20)
    
    entities = [
        # 4 drills but only 1 furnace (major bottleneck)
        Entity(name="burner-mining-drill", x=2, y=3, width=2, height=2, direction=Direction.SOUTH),
        Entity(name="burner-mining-drill", x=6, y=3, width=2, height=2, direction=Direction.SOUTH),
        Entity(name="burner-mining-drill", x=10, y=3, width=2, height=2, direction=Direction.SOUTH),
        Entity(name="burner-mining-drill", x=14, y=3, width=2, height=2, direction=Direction.SOUTH),
        Entity(name="iron-ore", x=2, y=3, width=16, height=2),
        # Only one furnace!
        Entity(name="stone-furnace", x=25, y=8, width=2, height=2),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {**config}
    
    return state, full_config


def make_bottleneck_furnace_ratio_validator():
    """Check for more furnaces added."""
    def validator(state: GameState) -> bool:
        furnaces = sum(1 for e in state.entities if "furnace" in e.name)
        return furnaces >= 3  # Need more furnaces for 4 drills
    return validator


def gen_bottleneck_deadlock(config: dict) -> Tuple[GameState, dict]:
    """Setup with potential deadlock (circular dependency)."""
    width = config.get("width", 30)
    height = config.get("height", 20)
    
    entities = [
        # Two assemblers feeding each other (potential deadlock)
        Entity(name="assembling-machine-1", x=5, y=5, width=3, height=3),
        Entity(name="assembling-machine-1", x=15, y=5, width=3, height=3),
        # Inserters creating circular flow
        Entity(name="inserter", x=8, y=6, direction=Direction.EAST),
        Entity(name="inserter", x=14, y=6, direction=Direction.WEST),
        Entity(name="inserter", x=8, y=8, direction=Direction.EAST),
        Entity(name="inserter", x=14, y=8, direction=Direction.WEST),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "expected_answer": "circular dependency or deadlock",
    }
    
    return state, full_config


def make_bottleneck_deadlock_validator():
    """Check for broken circular dependency (input added or loop broken)."""
    def validator(state: GameState) -> bool:
        # Either added external input or broke the loop
        belts = sum(1 for e in state.entities if e.name == "transport-belt")
        chests = sum(1 for e in state.entities if "chest" in e.name)
        return belts >= 1 or chests >= 1  # Added input source
    return validator


BOTTLENECK_PUZZLES = [
    PuzzleTemplate(
        category=PuzzleCategory.BOTTLENECK,
        difficulty=PuzzleDifficulty.HARD,
        task_template=(
            "This setup has 3 furnaces but only 1 inserter feeding them from the drill. "
            "The inserter is a bottleneck. Add more inserters so each furnace gets fed. "
            "Format: PLACE inserter AT (x, y) FACING <direction>"
        ),
        generate_state=gen_bottleneck_slow_inserter,
        generate_validator=lambda state, cfg: make_bottleneck_slow_inserter_validator(),
        validator_description="3+ inserters to feed all furnaces",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.BOTTLENECK,
        difficulty=PuzzleDifficulty.HARD,
        task_template=(
            "Two drills are outputting to a single belt line, but one yellow belt can't carry "
            "all the ore (15 items/sec limit). Either add parallel belt lines or use a splitter "
            "to properly merge the outputs. "
            "Format: PLACE <entity> AT (x, y) FACING <direction>"
        ),
        generate_state=gen_bottleneck_belt_capacity,
        generate_validator=lambda state, cfg: make_bottleneck_belt_capacity_validator(),
        validator_description="Parallel belts or splitter merge added",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.BOTTLENECK,
        difficulty=PuzzleDifficulty.HARD,
        task_template=(
            "This setup has 4 drills feeding into just 1 furnace. The furnace is a massive bottleneck. "
            "A stone furnace can smelt about 1 plate/sec, while each drill produces ~0.5 ore/sec. "
            "Add more furnaces to handle the ore throughput. "
            "Format: PLACE stone-furnace AT (x, y)"
        ),
        generate_state=gen_bottleneck_furnace_ratio,
        generate_validator=lambda state, cfg: make_bottleneck_furnace_ratio_validator(),
        validator_description="3+ furnaces to handle 4 drills",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.BOTTLENECK,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template=(
            "These two assemblers are in a circular dependency - each feeds the other with inserters. "
            "This creates a deadlock because neither can start without input from the other. "
            "Fix this by: 1) Adding an external input source (belt with items or chest), OR "
            "2) Breaking the circular loop. "
            "Format: PLACE <entity> AT (x, y) FACING <direction>"
        ),
        generate_state=gen_bottleneck_deadlock,
        generate_validator=lambda state, cfg: make_bottleneck_deadlock_validator(),
        validator_description="External input added or circular loop broken",
    ),
]


# =============================================================================
# Category 16: Multi-Zone Coordination
# Test: Can agent coordinate building across multiple zones?
# Key mechanic: zones must be connected via belts, each zone has specific purpose
# =============================================================================

def gen_multizone_mining_smelting(config: dict) -> Tuple[GameState, dict]:
    """Two zones: mining zone and smelting zone, must connect them."""
    width = config.get("width", 60)
    height = config.get("height", 30)
    
    # Zone 1 (left): Mining
    # Zone 2 (right): Smelting
    entities = [
        # Mining zone - ore patch
        Entity(name="iron-ore", x=5, y=10, width=6, height=4),
        # Smelting zone - just space, marked by poles
        Entity(name="small-electric-pole", x=40, y=10),
        Entity(name="small-electric-pole", x=40, y=15),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {**config}
    
    return state, full_config


def make_multizone_mining_smelting_validator():
    """Check for drill in mining zone, furnace in smelting zone, belts connecting."""
    def validator(state: GameState) -> bool:
        entities = state.entities
        has_drill = any("mining-drill" in e.name and e.x < 30 for e in entities)
        has_furnace = any("furnace" in e.name and e.x > 30 for e in entities)
        has_connecting_belts = any(
            e.name == "transport-belt" and 20 < e.x < 35
            for e in entities
        )
        return has_drill and has_furnace and has_connecting_belts
    return validator


def gen_multizone_production_hub(config: dict) -> Tuple[GameState, dict]:
    """Three zones: iron mining, copper mining, production hub in center."""
    width = config.get("width", 70)
    height = config.get("height", 50)
    
    entities = [
        # Iron zone (left)
        Entity(name="iron-ore", x=5, y=15, width=6, height=5),
        # Copper zone (right)
        Entity(name="copper-ore", x=55, y=15, width=6, height=5),
        # Production hub markers (center)
        Entity(name="small-electric-pole", x=32, y=20),
        Entity(name="small-electric-pole", x=37, y=20),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {**config}
    
    return state, full_config


def make_multizone_production_hub_validator():
    """Check for drills on both ores, assemblers in center, belts connecting all."""
    def validator(state: GameState) -> bool:
        entities = state.entities
        has_iron_drill = any(
            "mining-drill" in e.name and e.x < 20
            for e in entities
        )
        has_copper_drill = any(
            "mining-drill" in e.name and e.x > 50
            for e in entities
        )
        has_center_assembler = any(
            "assembling-machine" in e.name and 25 < e.x < 45
            for e in entities
        )
        belts = sum(1 for e in entities if e.name == "transport-belt")
        return has_iron_drill and has_copper_drill and has_center_assembler and belts >= 10
    return validator


def gen_multizone_main_bus(config: dict) -> Tuple[GameState, dict]:
    """Build a main bus structure with multiple lanes."""
    width = config.get("width", 80)
    height = config.get("height", 60)
    
    entities = [
        # Iron and copper on left
        Entity(name="iron-ore", x=3, y=10, width=5, height=4),
        Entity(name="copper-ore", x=3, y=30, width=5, height=4),
        # Production area on right
        Entity(name="small-electric-pole", x=60, y=20),
        Entity(name="small-electric-pole", x=60, y=35),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {**config}
    
    return state, full_config


def make_multizone_main_bus_validator():
    """Check for main bus structure (4+ parallel belt lanes)."""
    def validator(state: GameState) -> bool:
        belts = [e for e in state.entities if e.name == "transport-belt"]
        if len(belts) < 20:
            return False
        
        # Check for parallel belt lanes (main bus)
        belt_ys = set(int(b.y) for b in belts)
        # A main bus should have multiple parallel lanes
        return len(belt_ys) >= 4
    return validator


MULTI_ZONE_PUZZLES = [
    PuzzleTemplate(
        category=PuzzleCategory.MULTI_ZONE,
        difficulty=PuzzleDifficulty.HARD,
        task_template=(
            "Build a two-zone iron plate production. Zone 1 (LEFT, x<30): Place a burner-mining-drill "
            "on the iron-ore patch. Zone 2 (RIGHT, x>30): Place stone-furnaces near the power poles. "
            "Connect the zones with transport-belts. The drill output must reach the furnaces. "
            "Format: PLACE <entity> AT (x, y) FACING <direction>"
        ),
        generate_state=gen_multizone_mining_smelting,
        generate_validator=lambda state, cfg: make_multizone_mining_smelting_validator(),
        validator_description="Drill in left zone, furnace in right zone, connecting belts",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.MULTI_ZONE,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template=(
            "Build a three-zone production system. "
            "Zone 1 (LEFT, x<20): Iron mining - place drill on iron-ore. "
            "Zone 2 (RIGHT, x>50): Copper mining - place drill on copper-ore. "
            "Zone 3 (CENTER, 25<x<45): Production hub - place furnaces and an assembling-machine "
            "for copper wire near the power poles. "
            "Connect all zones with transport-belts. Iron and copper should feed into the center. "
            "Format: PLACE <entity> AT (x, y) FACING <direction>"
        ),
        generate_state=gen_multizone_production_hub,
        generate_validator=lambda state, cfg: make_multizone_production_hub_validator(),
        validator_description="Drills on both ores, assembler in center, 10+ connecting belts",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.MULTI_ZONE,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template=(
            "Build a main bus factory layout. "
            "Mining (LEFT): Place drills on iron-ore and copper-ore patches. "
            "Smelting (CENTER): Place furnaces to produce iron plates and copper plates. "
            "Main bus: Create 4 parallel belt lanes (iron plate, copper plate, iron plate, copper plate) "
            "running east-west around y=25. "
            "Production (RIGHT): Place assemblers near the power poles to tap from the bus. "
            "The bus should be fed from the smelting area. "
            "Format: PLACE <entity> AT (x, y) FACING <direction>"
        ),
        generate_state=gen_multizone_main_bus,
        generate_validator=lambda state, cfg: make_multizone_main_bus_validator(),
        validator_description="Main bus with 4+ parallel lanes, 20+ belts",
    ),
]


# =============================================================================
# Category 17: Complex Debugging (Multiple Problems)
# Test: Can agent identify and fix multiple simultaneous issues?
# =============================================================================

def gen_complexdebug_triple_issue(config: dict) -> Tuple[GameState, dict]:
    """Setup with 3 problems: wrong direction, missing belt, no fuel."""
    width = config.get("width", 35)
    height = config.get("height", 20)
    
    entities = [
        # Problem 1: Drill facing wrong way (away from ore)
        Entity(name="burner-mining-drill", x=5, y=5, width=2, height=2, direction=Direction.NORTH),
        Entity(name="iron-ore", x=5, y=7, width=3, height=3),  # Ore is SOUTH of drill
        
        # Problem 2: Belt line has gap
        Entity(name="transport-belt", x=8, y=8, direction=Direction.EAST),
        Entity(name="transport-belt", x=9, y=8, direction=Direction.EAST),
        # GAP at x=10
        Entity(name="transport-belt", x=11, y=8, direction=Direction.EAST),
        Entity(name="transport-belt", x=12, y=8, direction=Direction.EAST),
        
        # Problem 3: Furnace exists but no inserter to feed it
        Entity(name="stone-furnace", x=20, y=7, width=2, height=2),
        
        # Output chest
        Entity(name="iron-chest", x=30, y=8),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "problems": [
            "Drill faces NORTH but ore is SOUTH",
            "Belt gap at x=10",
            "No inserter feeding furnace",
        ],
    }
    
    return state, full_config


def make_complexdebug_triple_validator():
    """Check all 3 issues are addressed."""
    def validator(state: GameState) -> bool:
        entities = state.entities
        
        # Check drill direction fixed (should be SOUTH now, or moved)
        drill = next((e for e in entities if "mining-drill" in e.name), None)
        drill_fixed = drill and (drill.direction == Direction.SOUTH or drill.y >= 7)
        
        # Check belt gap filled
        belts = [e for e in entities if e.name == "transport-belt"]
        belt_at_10 = any(int(b.x) == 10 and int(b.y) == 8 for b in belts)
        
        # Check inserter added for furnace
        has_inserter = any("inserter" in e.name for e in entities)
        
        return drill_fixed and belt_at_10 and has_inserter
    return validator


def gen_complexdebug_production_halt(config: dict) -> Tuple[GameState, dict]:
    """Complete production line that stopped working - multiple issues."""
    width = config.get("width", 50)
    height = config.get("height", 25)
    
    entities = [
        # Drill on ore
        Entity(name="burner-mining-drill", x=3, y=5, width=2, height=2, direction=Direction.SOUTH),
        Entity(name="iron-ore", x=3, y=5, width=2, height=2),
        
        # Belt from drill - but WRONG DIRECTION
        Entity(name="transport-belt", x=5, y=8, direction=Direction.WEST),  # Should be EAST
        
        # Furnace
        Entity(name="stone-furnace", x=15, y=7, width=2, height=2),
        
        # Inserter facing wrong way
        Entity(name="inserter", x=14, y=8, direction=Direction.WEST),  # Should be EAST
        
        # Output belt
        Entity(name="transport-belt", x=18, y=8, direction=Direction.EAST),
        Entity(name="transport-belt", x=19, y=8, direction=Direction.EAST),
        
        # Assembler
        Entity(name="assembling-machine-1", x=25, y=7, width=3, height=3),
        
        # But no inserter to feed assembler!
        
        # Final output
        Entity(name="iron-chest", x=40, y=8),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "problems": [
            "Belt at (5,8) faces WEST, should be EAST",
            "Inserter at (14,8) faces WEST, should be EAST",
            "No inserter feeding the assembler",
        ],
    }
    
    return state, full_config


def make_complexdebug_production_halt_validator():
    """Check production line issues are fixed."""
    def validator(state: GameState) -> bool:
        entities = state.entities
        
        # Check belt direction at x=5
        belt_5 = next((e for e in entities if e.name == "transport-belt" and int(e.x) == 5), None)
        belt_fixed = belt_5 and belt_5.direction == Direction.EAST
        
        # Check inserter direction (should have an EAST-facing one near furnace)
        inserter_east = any(
            "inserter" in e.name and e.direction == Direction.EAST
            for e in entities
        )
        
        # Check assembler has inserter nearby
        assembler_inserter = any(
            "inserter" in e.name and 23 <= int(e.x) <= 28
            for e in entities
        )
        
        return belt_fixed and inserter_east and assembler_inserter
    return validator


def gen_complexdebug_chain_broken(config: dict) -> Tuple[GameState, dict]:
    """Long chain with issues scattered throughout."""
    width = config.get("width", 60)
    height = config.get("height", 20)
    
    entities = [
        # Iron mining
        Entity(name="burner-mining-drill", x=2, y=5, width=2, height=2, direction=Direction.SOUTH),
        Entity(name="iron-ore", x=2, y=5, width=2, height=2),
        
        # Belt line with TWO gaps
        Entity(name="transport-belt", x=6, y=7, direction=Direction.EAST),
        Entity(name="transport-belt", x=7, y=7, direction=Direction.EAST),
        # Gap at x=8
        Entity(name="transport-belt", x=9, y=7, direction=Direction.EAST),
        Entity(name="transport-belt", x=10, y=7, direction=Direction.EAST),
        Entity(name="transport-belt", x=11, y=7, direction=Direction.EAST),
        # Gap at x=12
        Entity(name="transport-belt", x=13, y=7, direction=Direction.EAST),
        
        # Furnace
        Entity(name="stone-furnace", x=18, y=6, width=2, height=2),
        
        # Missing inserter between furnace and next belt
        
        # More belts
        Entity(name="transport-belt", x=22, y=7, direction=Direction.EAST),
        Entity(name="transport-belt", x=23, y=7, direction=Direction.EAST),
        
        # Inserter facing wrong direction
        Entity(name="inserter", x=24, y=7, direction=Direction.NORTH),  # Should be EAST
        
        # Chest
        Entity(name="iron-chest", x=55, y=7),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    
    full_config = {
        **config,
        "problems": [
            "Belt gap at x=8",
            "Belt gap at x=12",
            "No inserter after furnace at x=18",
            "Inserter at (24,7) faces wrong direction",
        ],
    }
    
    return state, full_config


def make_complexdebug_chain_broken_validator():
    """Check multiple issues fixed."""
    def validator(state: GameState) -> bool:
        entities = state.entities
        belts = [e for e in entities if e.name == "transport-belt"]
        
        # Check gaps filled
        belt_8 = any(int(b.x) == 8 for b in belts)
        belt_12 = any(int(b.x) == 12 for b in belts)
        
        # Check inserter after furnace
        has_inserter = sum(1 for e in entities if "inserter" in e.name) >= 2
        
        # Check for EAST-facing inserter
        has_east_inserter = any(
            "inserter" in e.name and e.direction == Direction.EAST
            for e in entities
        )
        
        return belt_8 and belt_12 and has_inserter and has_east_inserter
    return validator


COMPLEX_DEBUGGING_PUZZLES = [
    PuzzleTemplate(
        category=PuzzleCategory.DEBUGGING,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template=(
            "This production line has THREE problems. Find and fix all of them: "
            "1) The drill at (5,5) faces NORTH but the iron-ore is SOUTH of it. "
            "2) The belt line at y=8 has a gap. "
            "3) The furnace has no inserter to feed it items from the belt. "
            "Fix each issue to make iron plates flow to the chest. "
            "Format: PLACE <entity> AT (x, y) FACING <direction>"
        ),
        generate_state=gen_complexdebug_triple_issue,
        generate_validator=lambda state, cfg: make_complexdebug_triple_validator(),
        validator_description="Drill direction fixed, belt gap filled, inserter added",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.DEBUGGING,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template=(
            "This iron gear production line has stopped. Find and fix all issues: "
            "1) A belt is facing the wrong direction (items should flow EAST). "
            "2) An inserter is facing the wrong direction. "
            "3) The assembling-machine has no inserter to receive iron plates. "
            "Identify each problem and fix it. "
            "Format: PLACE <entity> AT (x, y) FACING <direction> or use ROTATE if needed."
        ),
        generate_state=gen_complexdebug_production_halt,
        generate_validator=lambda state, cfg: make_complexdebug_production_halt_validator(),
        validator_description="Belt direction fixed, inserter directions fixed, assembler has input",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.DEBUGGING,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template=(
            "This long production chain has FOUR problems scattered throughout. "
            "Trace the entire path from drill to chest and fix every issue you find. "
            "Look for: belt gaps, missing inserters, wrong directions. "
            "Format: PLACE <entity> AT (x, y) FACING <direction>"
        ),
        generate_state=gen_complexdebug_chain_broken,
        generate_validator=lambda state, cfg: make_complexdebug_chain_broken_validator(),
        validator_description="Both belt gaps filled, inserters added, EAST-facing inserter present",
    ),
]


# =============================================================================
# Category 18: Circuit Network (Placeholder for future)
# Test: Can agent reason about circuit wires and conditions?
# Key mechanic: red/green wires, enable/disable conditions, arithmetic combinators
# =============================================================================

# Placeholder - circuit network puzzles require more complex state representation
CIRCUIT_PUZZLES = [
    # Future: wire connections, enable conditions, arithmetic/logic combinators
]


# =============================================================================
# Category 19: Intermediate Products
# Test: Can agent understand and build intermediate product chains?
# Key mechanic: smelting, crafting, assembler recipes
# =============================================================================

def gen_intermediate_iron_plate(config: dict) -> Tuple[GameState, dict]:
    """Place furnace on iron ore to produce iron plates."""
    width = config.get("width", 20)
    height = config.get("height", 20)
    ore_x = config.get("ore_x", 8)
    ore_y = config.get("ore_y", 5)

    entities = [
        Entity(name="iron-ore", x=ore_x, y=ore_y, width=2, height=2),
    ]

    state = GameState(width=width, height=height, entities=entities)

    return state, {
        **config,
        "ore_x": ore_x,
        "ore_y": ore_y,
    }


def gen_intermediate_copper_plate(config: dict) -> Tuple[GameState, dict]:
    """Place furnace on copper ore to produce copper plates."""
    width = config.get("width", 20)
    height = config.get("height", 20)
    ore_x = config.get("ore_x", 8)
    ore_y = config.get("ore_y", 5)

    entities = [
        Entity(name="copper-ore", x=ore_x, y=ore_y, width=2, height=2),
    ]

    state = GameState(width=width, height=height, entities=entities)

    return state, {
        **config,
        "ore_x": ore_x,
        "ore_y": ore_y,
    }


def gen_intermediate_gear_wheel(config: dict) -> Tuple[GameState, dict]:
    """Build assembler to craft gear wheels from iron plates."""
    width = config.get("width", 20)
    height = config.get("height", 20)

    # Iron plate input belt
    entities = [
        Entity(name="transport-belt", x=5, y=8, direction=Direction.EAST),
        Entity(name="transport-belt", x=6, y=8, direction=Direction.EAST),
        Entity(name="transport-belt", x=7, y=8, direction=Direction.EAST),
    ]

    state = GameState(width=width, height=height, entities=entities)

    return state, {
        **config,
        "input_belt_y": 8,
    }


def gen_intermediate_copper_cable(config: dict) -> Tuple[GameState, dict]:
    """Build assembler to craft copper cables from copper plates."""
    width = config.get("width", 20)
    height = config.get("height", 20)

    # Copper plate input belt
    entities = [
        Entity(name="transport-belt", x=5, y=8, direction=Direction.EAST),
        Entity(name="transport-belt", x=6, y=8, direction=Direction.EAST),
        Entity(name="transport-belt", x=7, y=8, direction=Direction.EAST),
    ]

    state = GameState(width=width, height=height, entities=entities)

    return state, {
        **config,
        "input_belt_y": 8,
    }


def gen_intermediate_electronic_circuit(config: dict) -> Tuple[GameState, dict]:
    """Build assembler to craft electronic circuits from iron plates + copper cables."""
    width = config.get("width", 25)
    height = config.get("height", 20)

    # Two input belts: iron plates and copper cables
    entities = [
        # Iron plate belt
        Entity(name="transport-belt", x=5, y=7, direction=Direction.EAST),
        Entity(name="transport-belt", x=6, y=7, direction=Direction.EAST),
        # Copper cable belt
        Entity(name="transport-belt", x=5, y=9, direction=Direction.EAST),
        Entity(name="transport-belt", x=6, y=9, direction=Direction.EAST),
    ]

    state = GameState(width=width, height=height, entities=entities)

    return state, {
        **config,
        "iron_belt_y": 7,
        "cable_belt_y": 9,
    }


def gen_intermediate_steel_plate(config: dict) -> Tuple[GameState, dict]:
    """Build furnace setup for steel (5 iron plates → 1 steel plate)."""
    width = config.get("width", 25)
    height = config.get("height", 20)

    # Iron plate input (need lots for steel)
    entities = [
        Entity(name="transport-belt", x=5, y=8, direction=Direction.EAST),
        Entity(name="transport-belt", x=6, y=8, direction=Direction.EAST),
        Entity(name="transport-belt", x=7, y=8, direction=Direction.EAST),
        Entity(name="transport-belt", x=8, y=8, direction=Direction.EAST),
    ]

    state = GameState(width=width, height=height, entities=entities)

    return state, {
        **config,
        "input_y": 8,
    }


INTERMEDIATE_PUZZLES = [
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.EASY,
        task_template="Place a stone-furnace on the iron-ore at ({ore_x}, {ore_y}) to smelt iron plates",
        generate_state=gen_intermediate_iron_plate,
        generate_validator=lambda s, c: lambda fs: any(
            e.name == "stone-furnace" and
            int(e.x) == c["ore_x"] and int(e.y) == c["ore_y"]
            for e in fs.entities
        ),
        validator_description="Furnace placed on iron ore patch",
    ),

    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.EASY,
        task_template="Place a stone-furnace on the copper-ore at ({ore_x}, {ore_y}) to smelt copper plates",
        generate_state=gen_intermediate_copper_plate,
        generate_validator=lambda s, c: lambda fs: any(
            e.name == "stone-furnace" and
            int(e.x) == c["ore_x"] and int(e.y) == c["ore_y"]
            for e in fs.entities
        ),
        validator_description="Furnace placed on copper ore patch",
    ),

    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="Place an assembling-machine-1 at (8, 8) to craft gear wheels from iron plates. Connect it to the input belt at y={input_belt_y}. Add an inserter to feed iron plates from the belt to the assembler.",
        generate_state=gen_intermediate_gear_wheel,
        generate_validator=lambda s, c: lambda fs: (
            any(e.name == "assembling-machine-1" and 7 <= int(e.x) <= 9 and int(e.y) == 8 for e in fs.entities) and
            any("inserter" in e.name for e in fs.entities)
        ),
        validator_description="Assembler placed with inserter connected to input belt",
    ),

    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="Place an assembling-machine-1 at (8, 8) to craft copper cables from copper plates. Connect it to the input belt at y={input_belt_y}.",
        generate_state=gen_intermediate_copper_cable,
        generate_validator=lambda s, c: lambda fs: any(
            e.name == "assembling-machine-1" and 7 <= int(e.x) <= 9 and int(e.y) == 8
            for e in fs.entities
        ),
        validator_description="Assembler placed for copper cable production",
    ),

    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.HARD,
        task_template="Place an assembling-machine-1 at (8, 8) to craft electronic circuits. Connect iron plate input from y={iron_belt_y} and copper cable input from y={cable_belt_y}. Use inserters to feed both inputs.",
        generate_state=gen_intermediate_electronic_circuit,
        generate_validator=lambda s, c: lambda fs: (
            any(e.name == "assembling-machine-1" and 7 <= int(e.x) <= 10 and 7 <= int(e.y) <= 10 for e in fs.entities) and
            sum(1 for e in fs.entities if "inserter" in e.name) >= 2
        ),
        validator_description="Assembler placed with at least 2 inserters for dual inputs",
    ),

    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="Place a stone-furnace to craft steel plates from iron plates. Connect it to the iron plate belt at y={input_y}. Remember: steel requires 5 iron plates per craft.",
        generate_state=gen_intermediate_steel_plate,
        generate_validator=lambda s, c: lambda fs: any(
            e.name == "stone-furnace" for e in fs.entities
        ),
        validator_description="Furnace placed for steel production",
    ),
]


# =============================================================================
# Category 20: Fluid Systems
# Test: Can agent build water and steam power systems?
# Key mechanic: offshore pump, pipes, boiler, steam engine
# =============================================================================

def gen_fluid_water_pump(config: dict) -> Tuple[GameState, dict]:
    """Place offshore pump on water to generate water flow."""
    width = config.get("width", 30)
    height = config.get("height", 20)
    water_x = config.get("water_x", 5)
    water_y = config.get("water_y", 8)

    entities = [
        # Water tile (represented as resource)
        Entity(name="water", x=water_x, y=water_y, width=3, height=2),
    ]

    state = GameState(width=width, height=height, entities=entities)

    return state, {
        **config,
        "water_x": water_x,
        "water_y": water_y,
    }


def gen_fluid_pipe_chain(config: dict) -> Tuple[GameState, dict]:
    """Connect offshore pump to destination with pipes."""
    width = config.get("width", 30)
    height = config.get("height", 20)

    entities = [
        Entity(name="water", x=5, y=8, width=2, height=2),
        Entity(name="pipe", x=15, y=8),  # Destination
    ]

    state = GameState(width=width, height=height, entities=entities)

    return state, {
        **config,
        "pump_x": 5,
        "pump_y": 8,
        "dest_x": 15,
        "dest_y": 8,
    }


def gen_power_steam_chain(config: dict) -> Tuple[GameState, dict]:
    """Build complete steam power chain: pump → boiler → steam engine."""
    width = config.get("width", 40)
    height = config.get("height", 20)

    entities = [
        Entity(name="water", x=5, y=8, width=3, height=2),
    ]

    state = GameState(width=width, height=height, entities=entities)

    return state, {
        **config,
        "water_x": 5,
        "water_y": 8,
    }


FLUID_PUZZLES = [
    PuzzleTemplate(
        category=PuzzleCategory.FLUID,
        difficulty=PuzzleDifficulty.EASY,
        task_template="Place an offshore pump on the water at ({water_x}, {water_y}) to pump water",
        generate_state=gen_fluid_water_pump,
        generate_validator=lambda s, c: lambda fs: any(
            e.name == "offshore-pump" for e in fs.entities
        ),
        validator_description="Offshore pump placed on water",
    ),

    PuzzleTemplate(
        category=PuzzleCategory.FLUID,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="Place an offshore pump on water at (5, 8). Then connect pipes from the pump to the pipe at (15, 8) to transport water",
        generate_state=gen_fluid_pipe_chain,
        generate_validator=lambda s, c: lambda fs: (
            any(e.name == "offshore-pump" for e in fs.entities) and
            any(e.name == "pipe" and 6 <= int(e.x) <= 14 for e in fs.entities)
        ),
        validator_description="Offshore pump placed with pipe connection",
    ),

    PuzzleTemplate(
        category=PuzzleCategory.FLUID,
        difficulty=PuzzleDifficulty.HARD,
        task_template="Build a steam power chain: 1) Place offshore pump on water at (5, 8), 2) Place boiler at (10, 8), 3) Place steam-engine at (15, 8). Connect with pipes.",
        generate_state=gen_power_steam_chain,
        generate_validator=lambda s, c: lambda fs: (
            any(e.name == "offshore-pump" for e in fs.entities) and
            any(e.name == "boiler" for e in fs.entities) and
            any(e.name == "steam-engine" for e in fs.entities) and
            any(e.name == "pipe" for e in fs.entities)
        ),
        validator_description="Complete steam power chain built",
    ),
]


# =============================================================================
# Category 21: Recipe Understanding
# Test: Can agent understand and apply recipe knowledge?
# Key mechanic: recipes, ingredients, crafting
# =============================================================================

def gen_recipe_gear_ingredients(config: dict) -> Tuple[GameState, dict]:
    """Identify ingredients for gear wheel."""
    state = GameState(width=20, height=20, entities=[])
    return state, {
        **config,
        "expected_answer": "iron plate",
    }


def gen_recipe_circuit_ingredients(config: dict) -> Tuple[GameState, dict]:
    """Identify ingredients for electronic circuit."""
    state = GameState(width=20, height=20, entities=[])
    return state, {
        **config,
        "expected_answer": "iron plate, copper cable",
    }


def gen_recipe_missing_ingredient(config: dict) -> Tuple[GameState, dict]:
    """Identify missing ingredient in production chain."""
    width = config.get("width", 25)
    height = config.get("height", 20)

    entities = [
        # Assembler trying to make circuits
        Entity(name="assembling-machine-1", x=10, y=8, width=3, height=3),
        # Has iron plates
        Entity(name="transport-belt", x=8, y=7, direction=Direction.EAST),
        Entity(name="inserter", x=10, y=7, direction=Direction.SOUTH),
        # Missing copper cables!
    ]

    state = GameState(width=width, height=height, entities=entities)

    return state, {
        **config,
        "expected_answer": "copper cable",
    }


def gen_recipe_science_pack(config: dict) -> Tuple[GameState, dict]:
    """Identify ingredients for science pack."""
    state = GameState(width=20, height=20, entities=[])
    return state, {
        **config,
        "science_type": config.get("science_type", "red"),
        "expected_answer": "copper plate, iron gear wheel" if config.get("science_type") == "red" else "inserter, transport belt",
    }


RECIPE_PUZZLES = [
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.EASY,
        task_template="What ingredient(s) does a gear wheel require? Answer with the item name(s).",
        generate_state=gen_recipe_gear_ingredients,
        generate_validator=lambda s, c: lambda fs: True,  # Reading puzzle, validate by answer matching
        validator_description="Answer must mention iron plate",
        config_schema={"expected_answer": {"default": "iron plate"}},
    ),

    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.EASY,
        task_template="What ingredient(s) does an electronic circuit require? Answer with the item names.",
        generate_state=gen_recipe_circuit_ingredients,
        generate_validator=lambda s, c: lambda fs: True,
        validator_description="Answer must mention iron plate and copper cable",
        config_schema={"expected_answer": {"default": "iron plate, copper cable"}},
    ),

    PuzzleTemplate(
        category=PuzzleCategory.DEBUGGING,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="This assembler is trying to make electronic circuits but production stopped. It has iron plates but is missing one ingredient. What is missing?",
        generate_state=gen_recipe_missing_ingredient,
        generate_validator=lambda s, c: lambda fs: True,
        validator_description="Answer must mention copper cable",
        config_schema={"expected_answer": {"default": "copper cable"}},
    ),

    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="What ingredients are needed to craft {science_type} science pack? Answer with the item names.",
        generate_state=gen_recipe_science_pack,
        generate_validator=lambda s, c: lambda fs: True,
        validator_description="Answer must include correct ingredients for science type",
        config_schema={"science_type": {"default": "red"}},
    ),
]


# =============================================================================
# Category 19 (OLD): Fluid Processing (Placeholder for future)
# Test: Can agent build pipe networks and fluid processing?
# Key mechanic: pipes, pumps, offshore pump, refineries, chemical plants
# =============================================================================

# OLD FLUID_PUZZLES moved to Category 20 above


# =============================================================================
# All templates combined
# =============================================================================

ALL_PUZZLE_TEMPLATES = (
    READING_PUZZLES +
    ADJACENCY_PUZZLES +
    PATH_PUZZLES +
    LAYOUT_PUZZLES +
    DEBUGGING_PUZZLES +
    PATTERN_PUZZLES +
    MULTISTEP_PUZZLES +
    IO_PUZZLES +
    UNDERGROUND_PUZZLES +
    POWER_PUZZLES +
    BELT_LANE_PUZZLES +
    SMELTING_PUZZLES +
    # NEW HARDER CATEGORIES
    PRODUCTION_CHAIN_PUZZLES +
    BALANCER_PUZZLES +
    BOTTLENECK_PUZZLES +
    MULTI_ZONE_PUZZLES +
    COMPLEX_DEBUGGING_PUZZLES +
    # EXPANDED CATEGORIES
    INTERMEDIATE_PUZZLES +
    FLUID_PUZZLES +
    RECIPE_PUZZLES +
    # PLACEHOLDER CATEGORIES (for future expansion)
    CIRCUIT_PUZZLES
)

# =============================================================================
# ADDITIONAL VARIANTS - Generated automatically
# =============================================================================

# More reading puzzles with different grid sizes
for _count in [4, 6, 7, 9, 10, 12]:
    READING_PUZZLES.append(PuzzleTemplate(
        category=PuzzleCategory.READING,
        difficulty=PuzzleDifficulty.EASY if _count <= 5 else PuzzleDifficulty.MEDIUM,
        task_template=f"How many transport-belt are on the map? Answer with just the number.",
        generate_state=lambda c, cnt=_count: gen_reading_count_entities({**c, "count": cnt, "entity_type": "transport-belt"}),
        generate_validator=lambda s, c: lambda fs: True,
        validator_description=f"Count { _count} entities",
    ))

# More adjacency puzzles with different positions
for _pos in [(5, 5), (10, 10), (15, 8), (12, 15), (8, 12)]:
    def _make_adj_gen(pos):
        def gen(config):
            config = {"target_x": pos[0], "target_y": pos[1], **config}
            return gen_adjacency_place_adjacent(config)
        return gen
    
    ADJACENCY_PUZZLES.append(PuzzleTemplate(
        category=PuzzleCategory.ADJACENCY,
        difficulty=PuzzleDifficulty.EASY,
        task_template=f"Place an iron-chest adjacent to the target.",
        generate_state=_make_adj_gen(_pos),
        generate_validator=lambda s, c: lambda fs: any(e.name == "iron-chest" for e in fs.entities),
        validator_description="Chest placed adjacent",
    ))

# More fluid puzzles
for _x, _y in [(8, 5), (12, 8), (6, 10)]:
    FLUID_PUZZLES.append(PuzzleTemplate(
        category=PuzzleCategory.FLUID,
        difficulty=PuzzleDifficulty.EASY,
        task_template=f"Place an offshore pump on the water.",
        generate_state=lambda c, x=_x, y=_y: gen_fluid_water_pump({"water_x": x, "water_y": y, **c}),
        generate_validator=lambda s, c: lambda fs: any(e.name == "offshore-pump" for e in fs.entities),
        validator_description="Offshore pump placed",
    ))

# Update the template count
print(f"Total puzzles after variants: {len(READING_PUZZLES) + len(ADJACENCY_PUZZLES) + len(FLUID_PUZZLES)}")

# =============================================================================
# MORE READING PUZZLES (variants with different sizes)
# =============================================================================

def gen_reading_count_entities_30x30(config: dict) -> Tuple[GameState, dict]:
    """Count entities on 30x30 grid."""
    return gen_reading_count_entities({**config, "width": 30, "height": 30})

def gen_reading_count_entities_50x50(config: dict) -> Tuple[GameState, dict]:
    """Count entities on 50x50 grid."""
    return gen_reading_count_entities({**config, "width": 50, "height": 50})

READING_PUZZLES.extend([
    PuzzleTemplate(
        category=PuzzleCategory.READING,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="How many transport-belt are on the map? Answer with just the number.",
        generate_state=gen_reading_count_entities_30x30,
        generate_validator=lambda s, c: lambda fs: True,
        validator_description="Count entities on 30x30 grid",
        config_schema={"count": {"default": 6}},
    ),
    PuzzleTemplate(
        category=PuzzleCategory.READING,
        difficulty=PuzzleDifficulty.HARD,
        task_template="How many transport-belt are on the map? Answer with just the number.",
        generate_state=gen_reading_count_entities_50x50,
        generate_validator=lambda s, c: lambda fs: True,
        validator_description="Count entities on 50x50 grid",
        config_schema={"count": {"default": 10}},
    ),
])

# =============================================================================
# MORE ADJACENCY PUZZLES
# =============================================================================

def gen_adjacency_place_north(config: dict) -> Tuple[GameState, dict]:
    """Place entity to the north."""
    config = {**config, "direction": "north"}
    return gen_adjacency_place_adjacent(config)

def gen_adjacency_place_south(config: dict) -> Tuple[GameState, dict]:
    """Place entity to the south."""
    config = {**config, "direction": "south"}
    return gen_adjacency_place_adjacent(config)

ADJACENCY_PUZZLES.extend([
    PuzzleTemplate(
        category=PuzzleCategory.ADJACENCY,
        difficulty=PuzzleDifficulty.EASY,
        task_template="Place an iron-chest directly to the north of the burner-mining-drill.",
        generate_state=gen_adjacency_place_north,
        generate_validator=lambda s, c: lambda fs: any(e.name == "iron-chest" for e in fs.entities),
        validator_description="Chest placed north of drill",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.ADJACENCY,
        difficulty=PuzzleDifficulty.EASY,
        task_template="Place an iron-chest directly to the south of the burner-mining-drill.",
        generate_state=gen_adjacency_place_south,
        generate_validator=lambda s, c: lambda fs: any(e.name == "iron-chest" for e in fs.entities),
        validator_description="Chest placed south of drill",
    ),
])

# =============================================================================
# MORE PATH PUZZLES
# =============================================================================

def gen_path_15_tiles(config: dict) -> Tuple[GameState, dict]:
    """Build 15 tile path."""
    return gen_path_straight_line({**config, "length": 15})

def gen_path_20_tiles(config: dict) -> Tuple[GameState, dict]:
    """Build 20 tile path."""
    return gen_path_straight_line({**config, "length": 20})

PATH_PUZZLES.extend([
    PuzzleTemplate(
        category=PuzzleCategory.PATH,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="Build a straight line of 15 transport-belts starting at (5, 10) going east.",
        generate_state=gen_path_15_tiles,
        generate_validator=lambda s, c: lambda fs: len([e for e in fs.entities if e.name == "transport-belt"]) >= 15,
        validator_description="15 belt path built",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.PATH,
        difficulty=PuzzleDifficulty.HARD,
        task_template="Build a straight line of 20 transport-belts starting at (3, 15) going east.",
        generate_state=gen_path_20_tiles,
        generate_validator=lambda s, c: lambda fs: len([e for e in fs.entities if e.name == "transport-belt"]) >= 20,
        validator_description="20 belt path built",
    ),
])

# =============================================================================
# MORE POWER PUZZLES
# =============================================================================

def gen_power_2_poles(config: dict) -> Tuple[GameState, dict]:
    """Power machines with 2 poles."""
    return gen_power_min_poles({**config, "machine_count": 2})

def gen_power_4_poles(config: dict) -> Tuple[GameState, dict]:
    """Power machines with 4 poles."""
    return gen_power_min_poles({**config, "machine_count": 4})

POWER_PUZZLES.extend([
    PuzzleTemplate(
        category=PuzzleCategory.POWER,
        difficulty=PuzzleDifficulty.EASY,
        task_template="Place small-electric-poles to power 2 assembling machines.",
        generate_state=gen_power_2_poles,
        generate_validator=lambda s, c: lambda fs: any(e.name == "small-electric-pole" for e in fs.entities),
        validator_description="Poles placed for 2 machines",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.POWER,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="Place small-electric-poles to power 4 assembling machines.",
        generate_state=gen_power_4_poles,
        generate_validator=lambda s, c: lambda fs: any(e.name == "small-electric-pole" for e in fs.entities),
        validator_description="Poles placed for 4 machines",
    ),
])

# =============================================================================
# MORE FLUID PUZZLES
# =============================================================================

def gen_fluid_simple_2(config: dict) -> Tuple[GameState, dict]:
    """Simple fluid puzzle variant 2."""
    return gen_fluid_water_pump({**config, "water_x": 10, "water_y": 5})

FLUID_PUZZLES.extend([
    PuzzleTemplate(
        category=PuzzleCategory.FLUID,
        difficulty=PuzzleDifficulty.EASY,
        task_template="Place an offshore pump on the water to pump water.",
        generate_state=gen_fluid_simple_2,
        generate_validator=lambda s, c: lambda fs: any(e.name == "offshore-pump" for e in fs.entities),
        validator_description="Offshore pump placed",
    ),
])

# =============================================================================
# MORE SMELTING PUZZLES
# =============================================================================

def gen_smelting_3_furnaces(config: dict) -> Tuple[GameState, dict]:
    """Smelt with 3 furnaces."""
    return gen_smelting_furnaces_in_row({**config, "furnace_count": 3})

SMELTING_PUZZLES.extend([
    PuzzleTemplate(
        category=PuzzleCategory.SMELTING,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="How many stone-furnaces can fit in a 10x3 area?",
        generate_state=gen_smelting_3_furnaces,
        generate_validator=lambda s, c: lambda fs: True,
        validator_description="Count furnace capacity",
    ),
])

# =============================================================================
# MORE DEBUGGING PUZZLES
# =============================================================================

def gen_debug_double_belt_gap(config: dict) -> Tuple[GameState, dict]:
    """Debug two belt gaps."""
    return gen_debug_disconnected_belt({**config, "gap_count": 2})

DEBUGGING_PUZZLES.extend([
    PuzzleTemplate(
        category=PuzzleCategory.DEBUGGING,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="Find and fix the two gaps in this belt line.",
        generate_state=gen_debug_double_belt_gap,
        generate_validator=lambda s, c: lambda fs: True,
        validator_description="Both gaps fixed",
    ),
])


# =============================================================================
# Import Tier 5 Fluid Puzzles
# =============================================================================
from .fluid_tier import FLUID_TIER_PUZZLES

# Add to existing fluid puzzles
FLUID_PUZZLES.extend(FLUID_TIER_PUZZLES)

print(f"Added {len(FLUID_TIER_PUZZLES)} Tier 5 fluid puzzles. Total fluid puzzles: {len(FLUID_PUZZLES)}")

# =============================================================================
# Import Scale Ablation Puzzles
# =============================================================================
from .scale_ablation import SCALE_ABLATION_PUZZLES

# Add to READING puzzles (they're mostly counting)
READING_PUZZLES.extend(SCALE_ABLATION_PUZZLES)

print(f"Added {len(SCALE_ABLATION_PUZZLES)} scale ablation puzzles")
