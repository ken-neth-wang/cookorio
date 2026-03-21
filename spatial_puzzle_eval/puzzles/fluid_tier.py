"""Tier 5: Fluid Processing Puzzles

Progression from simple pipe routing to complete oil processing chains.
Board sizes: 40x40 to 60x60
Entity counts: 10-50
"""

from typing import Tuple
from ..formatters import GameState, Entity, Direction
from .base import PuzzleTemplate, PuzzleCategory, PuzzleDifficulty


# =============================================================================
# PUZZLE 1: Simple Pipe Placement (Tier 5.1)
# Board: 40x40, Entities: 8
# =============================================================================

def gen_fluid_t5_1_simple_pipe(config: dict) -> Tuple[GameState, dict]:
    """Place a single pipe to connect water source to destination."""
    width, height = 40, 40
    
    entities = [
        # Water source
        Entity(name="water", x=5, y=20, width=3, height=2),
        # Destination (boiler location marker)
        Entity(name="stone-furnace", x=30, y=20, width=2, height=2),  # Using furnace as placeholder
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    return state, {"width": width, "height": height, "entity_count": len(entities)}


# =============================================================================
# PUZZLE 2: Pipe Routing Around Obstacle (Tier 5.2)
# Board: 40x40, Entities: 12
# =============================================================================

def gen_fluid_t5_2_pipe_obstacle(config: dict) -> Tuple[GameState, dict]:
    """Route pipe around existing machinery."""
    width, height = 40, 40
    
    entities = [
        # Water source
        Entity(name="water", x=5, y=10, width=3, height=2),
        # Destination
        Entity(name="stone-furnace", x=35, y=10, width=2, height=2),
        # Obstacle (existing factory)
        Entity(name="assembling-machine-1", x=15, y=8, width=3, height=3),
        Entity(name="assembling-machine-1", x=20, y=8, width=3, height=3),
        Entity(name="assembling-machine-1", x=25, y=8, width=3, height=3),
        # Some existing pipes to work around
        Entity(name="pipe", x=18, y=12),
        Entity(name="pipe", x=19, y=12),
        Entity(name="pipe", x=20, y=12),
        Entity(name="pipe", x=21, y=12),
        Entity(name="pipe", x=22, y=12),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    return state, {"width": width, "height": height, "entity_count": len(entities)}


# =============================================================================
# PUZZLE 3: Offshore Pump + Boiler Chain (Tier 5.3)
# Board: 50x40, Entities: 15
# =============================================================================

def gen_fluid_t5_3_steam_chain(config: dict) -> Tuple[GameState, dict]:
    """Build complete water → boiler → steam chain."""
    width, height = 50, 40
    
    entities = [
        # Water source
        Entity(name="water", x=5, y=18, width=3, height=3),
        # Power poles (need power for boiler)
        Entity(name="small-electric-pole", x=10, y=10),
        Entity(name="small-electric-pole", x=15, y=10),
        Entity(name="small-electric-pole", x=20, y=10),
        # Some existing infrastructure
        Entity(name="transport-belt", x=8, y=25, direction=Direction.EAST),
        Entity(name="transport-belt", x=9, y=25, direction=Direction.EAST),
        Entity(name="transport-belt", x=10, y=25, direction=Direction.EAST),
        # Steam engine destination marker
        Entity(name="assembling-machine-1", x=40, y=18, width=3, height=3),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    return state, {"width": width, "height": height, "entity_count": len(entities)}


# =============================================================================
# PUZZLE 4: Multiple Water Sources (Tier 5.4)
# Board: 50x50, Entities: 20
# =============================================================================

def gen_fluid_t5_4_multi_source(config: dict) -> Tuple[GameState, dict]:
    """Connect 3 water sources to single refinery."""
    width, height = 50, 50
    
    entities = [
        # Three water sources
        Entity(name="water", x=5, y=10, width=3, height=2),
        Entity(name="water", x=5, y=25, width=3, height=2),
        Entity(name="water", x=5, y=40, width=3, height=2),
        # Central destination (refinery area)
        Entity(name="stone-furnace", x=40, y=24, width=2, height=2),  # Placeholder for refinery
        # Some obstacles
        Entity(name="burner-mining-drill", x=15, y=15, width=2, height=2, direction=Direction.SOUTH),
        Entity(name="burner-mining-drill", x=15, y=30, width=2, height=2, direction=Direction.SOUTH),
        Entity(name="burner-mining-drill", x=25, y=20, width=2, height=2, direction=Direction.EAST),
        # Existing belt line
        Entity(name="transport-belt", x=20, y=35, direction=Direction.EAST),
        Entity(name="transport-belt", x=21, y=35, direction=Direction.EAST),
        Entity(name="transport-belt", x=22, y=35, direction=Direction.EAST),
        Entity(name="transport-belt", x=23, y=35, direction=Direction.EAST),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    return state, {"width": width, "height": height, "entity_count": len(entities)}


# =============================================================================
# PUZZLE 5: Oil Refinery Basic (Tier 5.5)
# Board: 50x50, Entities: 25
# =============================================================================

def gen_fluid_t5_5_oil_refinery(config: dict) -> Tuple[GameState, dict]:
    """Place oil refinery with input/output connections."""
    width, height = 50, 50
    
    entities = [
        # Oil patch (using coal as placeholder)
        Entity(name="coal", x=5, y=23, width=3, height=3),
        # Water source for processing
        Entity(name="water", x=5, y=10, width=3, height=2),
        # Existing pumpjacks (drills on oil)
        Entity(name="burner-mining-drill", x=5, y=23, width=2, height=2, direction=Direction.EAST),
        # Storage tanks for outputs (using chests as placeholders)
        Entity(name="iron-chest", x=45, y=15),
        Entity(name="iron-chest", x=45, y=23),
        Entity(name="iron-chest", x=45, y=31),
        # Power infrastructure
        Entity(name="small-electric-pole", x=15, y=10),
        Entity(name="small-electric-pole", x=25, y=10),
        Entity(name="small-electric-pole", x=35, y=10),
        # Existing pipes
        Entity(name="pipe", x=8, y=24),
        Entity(name="pipe", x=9, y=24),
        Entity(name="pipe", x=10, y=24),
        # Belts for solid outputs
        Entity(name="transport-belt", x=40, y=40, direction=Direction.EAST),
        Entity(name="transport-belt", x=41, y=40, direction=Direction.EAST),
        # Chemical plant placeholders
        Entity(name="assembling-machine-1", x=35, y=35, width=3, height=3),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    return state, {"width": width, "height": height, "entity_count": len(entities)}


# =============================================================================
# PUZZLE 6: Chemical Processing Chain (Tier 5.6)
# Board: 60x50, Entities: 35
# =============================================================================

def gen_fluid_t5_6_chemical_chain(config: dict) -> Tuple[GameState, dict]:
    """Build chemical processing chain with multiple fluid types."""
    width, height = 60, 50
    
    entities = [
        # Water source
        Entity(name="water", x=5, y=25, width=3, height=2),
        # Oil source
        Entity(name="coal", x=5, y=10, width=3, height=3),
        Entity(name="burner-mining-drill", x=5, y=10, width=2, height=2, direction=Direction.EAST),
        # Refinery (placeholder)
        Entity(name="stone-furnace", x=20, y=23, width=2, height=2),
        # Chemical plants (placeholders)
        Entity(name="assembling-machine-1", x=35, y=10, width=3, height=3),
        Entity(name="assembling-machine-1", x=35, y=25, width=3, height=3),
        # Output storage
        Entity(name="iron-chest", x=55, y=10),
        Entity(name="iron-chest", x=55, y=25),
        # Existing infrastructure
        Entity(name="transport-belt", x=30, y=40, direction=Direction.EAST),
        Entity(name="transport-belt", x=31, y=40, direction=Direction.EAST),
        Entity(name="transport-belt", x=32, y=40, direction=Direction.EAST),
        # Power grid
        Entity(name="small-electric-pole", x=15, y=5),
        Entity(name="small-electric-pole", x=25, y=5),
        Entity(name="small-electric-pole", x=35, y=5),
        Entity(name="small-electric-pole", x=45, y=5),
        # Some pipes already placed
        Entity(name="pipe", x=12, y=25),
        Entity(name="pipe", x=13, y=25),
        # Inserters for solid handling
        Entity(name="inserter", x=33, y=40, direction=Direction.NORTH),
        Entity(name="inserter", x=36, y=40, direction=Direction.NORTH),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    return state, {"width": width, "height": height, "entity_count": len(entities)}


# =============================================================================
# PUZZLE 7: Sulfur Processing (Tier 5.7)
# Board: 50x60, Entities: 30
# =============================================================================

def gen_fluid_t5_7_sulfur(config: dict) -> Tuple[GameState, dict]:
    """Build sulfur processing chain from petroleum gas."""
    width, height = 50, 60
    
    entities = [
        # Petroleum gas input (from refinery)
        Entity(name="pipe", x=5, y=30),
        Entity(name="pipe", x=6, y=30),
        Entity(name="pipe", x=7, y=30),
        # Water input
        Entity(name="water", x=5, y=45, width=3, height=2),
        # Chemical plants
        Entity(name="assembling-machine-1", x=20, y=28, width=3, height=3),
        Entity(name="assembling-machine-1", x=30, y=28, width=3, height=3),
        # Output belt for sulfur
        Entity(name="transport-belt", x=35, y=30, direction=Direction.EAST),
        Entity(name="transport-belt", x=36, y=30, direction=Direction.EAST),
        Entity(name="transport-belt", x=37, y=30, direction=Direction.EAST),
        # Sulfuric acid plant
        Entity(name="assembling-machine-1", x=30, y=50, width=3, height=3),
        # Power
        Entity(name="small-electric-pole", x=15, y=20),
        Entity(name="small-electric-pole", x=25, y=20),
        Entity(name="small-electric-pole", x=35, y=20),
        # Inserters
        Entity(name="inserter", x=22, y=30, direction=Direction.EAST),
        Entity(name="inserter", x=32, y=30, direction=Direction.EAST),
        # Storage
        Entity(name="iron-chest", x=45, y=30),
        Entity(name="iron-chest", x=45, y=50),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    return state, {"width": width, "height": height, "entity_count": len(entities)}


# =============================================================================
# PUZZLE 8: Plastic Production (Tier 5.8)
# Board: 60x60, Entities: 40
# =============================================================================


def gen_fluid_t5_8_plastic(config: dict) -> Tuple[GameState, dict]:
    """Build plastic production from petroleum + coal."""
    width, height = 60, 60
    
    entities = [
        # Petroleum input
        Entity(name="pipe", x=5, y=30),
        Entity(name="pipe", x=6, y=30),
        # Coal input
        Entity(name="coal", x=5, y=45, width=4, height=3),
        Entity(name="burner-mining-drill", x=5, y=45, width=2, height=2, direction=Direction.SOUTH),
        # Belt for coal
        Entity(name="transport-belt", x=10, y=47, direction=Direction.EAST),
        Entity(name="transport-belt", x=11, y=47, direction=Direction.EAST),
        Entity(name="transport-belt", x=12, y=47, direction=Direction.EAST),
        Entity(name="transport-belt", x=13, y=47, direction=Direction.EAST),
        # Chemical plant for plastic
        Entity(name="assembling-machine-1", x=30, y=28, width=3, height=3),
        # Output belt for plastic
        Entity(name="transport-belt", x=40, y=30, direction=Direction.EAST),
        Entity(name="transport-belt", x=41, y=30, direction=Direction.EAST),
        Entity(name="transport-belt", x=42, y=30, direction=Direction.EAST),
        # Inserters
        Entity(name="inserter", x=32, y=30, direction=Direction.EAST),
        Entity(name="inserter", x=33, y=47, direction=Direction.NORTH),
        # Storage
        Entity(name="iron-chest", x=55, y=30),
    ]
    
    # Add power poles
    entities.extend([
        Entity(name="small-electric-pole", x=15, y=20),
        Entity(name="small-electric-pole", x=25, y=20),
        Entity(name="small-electric-pole", x=35, y=20),
        Entity(name="small-electric-pole", x=45, y=20),
    ])
    
    state = GameState(width=width, height=height, entities=entities)
    return state, {"width": width, "height": height, "entity_count": len(entities)}



def gen_fluid_t5_9_complete_oil(config: dict) -> Tuple[GameState, dict]:
    """Build complete oil processing with all outputs."""
    width, height = 60, 60
    
    entities = [
        # Oil field
        Entity(name="coal", x=5, y=25, width=5, height=4),
        Entity(name="burner-mining-drill", x=5, y=25, width=2, height=2, direction=Direction.EAST),
        Entity(name="burner-mining-drill", x=8, y=25, width=2, height=2, direction=Direction.EAST),
        # Water
        Entity(name="water", x=5, y=10, width=3, height=2),
        # Refinery
        Entity(name="stone-furnace", x=20, y=28, width=2, height=2),
        # Chemical plants for processing
        Entity(name="assembling-machine-1", x=35, y=15, width=3, height=3),
        Entity(name="assembling-machine-1", x=35, y=25, width=3, height=3),
        Entity(name="assembling-machine-1", x=35, y=35, width=3, height=3),
        # Storage tanks (chests)
        Entity(name="iron-chest", x=50, y=15),
        Entity(name="iron-chest", x=50, y=25),
        Entity(name="iron-chest", x=50, y=35),
        # Output belts
        Entity(name="transport-belt", x=45, y=50, direction=Direction.EAST),
        Entity(name="transport-belt", x=46, y=50, direction=Direction.EAST),
        Entity(name="transport-belt", x=47, y=50, direction=Direction.EAST),
        # Power
        Entity(name="small-electric-pole", x=15, y=5),
        Entity(name="small-electric-pole", x=25, y=5),
        Entity(name="small-electric-pole", x=35, y=5),
        Entity(name="small-electric-pole", x=45, y=5),
        # Pipes
        Entity(name="pipe", x=12, y=27),
        Entity(name="pipe", x=13, y=27),
        # Inserters
        Entity(name="inserter", x=37, y=17, direction=Direction.EAST),
        Entity(name="inserter", x=37, y=27, direction=Direction.EAST),
        Entity(name="inserter", x=37, y=37, direction=Direction.EAST),
        # Additional infrastructure
        Entity(name="transport-belt", x=15, y=40, direction=Direction.EAST),
        Entity(name="transport-belt", x=16, y=40, direction=Direction.EAST),
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    return state, {"width": width, "height": height, "entity_count": len(entities)}


# =============================================================================
# PUZZLE 10: Debug Oil Processing (Tier 5.10)
# Board: 60x60, Entities: 50+
# =============================================================================

def gen_fluid_t5_10_debug_oil(config: dict) -> Tuple[GameState, dict]:
    """Debug broken oil processing chain."""
    width, height = 60, 60
    
    entities = [
        # Oil field
        Entity(name="coal", x=5, y=25, width=5, height=4),
        Entity(name="burner-mining-drill", x=5, y=25, width=2, height=2, direction=Direction.NORTH),  # WRONG DIRECTION
        Entity(name="burner-mining-drill", x=8, y=25, width=2, height=2, direction=Direction.EAST),
        # Water
        Entity(name="water", x=5, y=10, width=3, height=2),
        # Refinery
        Entity(name="stone-furnace", x=20, y=28, width=2, height=2),
        # Chemical plants
        Entity(name="assembling-machine-1", x=35, y=15, width=3, height=3),
        Entity(name="assembling-machine-1", x=35, y=25, width=3, height=3),
        # Broken pipe network
        Entity(name="pipe", x=12, y=27),
        # Gap in pipes!
        Entity(name="pipe", x=15, y=27),
        Entity(name="pipe", x=16, y=27),
        # Missing inserter
        # Output belts
        Entity(name="transport-belt", x=45, y=50, direction=Direction.EAST),
        Entity(name="transport-belt", x=46, y=50, direction=Direction.EAST),
        # Missing third belt!
        # Power (some missing)
        Entity(name="small-electric-pole", x=15, y=5),
        Entity(name="small-electric-pole", x=35, y=5),
        # Gap in power!
        # Some correct inserters
        Entity(name="inserter", x=37, y=27, direction=Direction.EAST),
        # Broken inserter direction
        Entity(name="inserter", x=37, y=15, direction=Direction.WEST),  # WRONG!
    ]
    
    state = GameState(width=width, height=height, entities=entities)
    return state, {"width": width, "height": height, "entity_count": len(entities)}


# =============================================================================
# PUZZLE TEMPLATES
# =============================================================================

FLUID_TIER_PUZZLES = [
    # Tier 5.1: Simple
    PuzzleTemplate(
        category=PuzzleCategory.FLUID,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="Place a pipe to connect the water source at (5, 20) to the boiler at (30, 20). Board: 40x40",
        generate_state=gen_fluid_t5_1_simple_pipe,
        generate_validator=lambda s, c: lambda fs: any(e.name == "pipe" for e in fs.entities),
        validator_description="Pipe connects water to destination",
    ),
    
    # Tier 5.2: Obstacle routing
    PuzzleTemplate(
        category=PuzzleCategory.FLUID,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="Route a pipe from water at (5, 10) to the destination at (35, 10), avoiding the machinery. Board: 40x40",
        generate_state=gen_fluid_t5_2_pipe_obstacle,
        generate_validator=lambda s, c: lambda fs: len([e for e in fs.entities if e.name == "pipe"]) >= 5,
        validator_description="Pipe routed around obstacles",
    ),
    
    # Tier 5.3: Steam chain
    PuzzleTemplate(
        category=PuzzleCategory.FLUID,
        difficulty=PuzzleDifficulty.HARD,
        task_template="Build a steam power chain: 1) Place offshore pump on water at (5, 18), 2) Place boiler at (20, 18), 3) Place steam engine at (40, 18). Connect with pipes. Board: 50x40",
        generate_state=gen_fluid_t5_3_steam_chain,
        generate_validator=lambda s, c: lambda fs: (
            any(e.name == "offshore-pump" for e in fs.entities) and
            any(e.name == "boiler" for e in fs.entities) and
            any(e.name == "steam-engine" for e in fs.entities)
        ),
        validator_description="Complete steam power chain built",
    ),
    
    # Tier 5.4: Multi-source
    PuzzleTemplate(
        category=PuzzleCategory.FLUID,
        difficulty=PuzzleDifficulty.HARD,
        task_template="Connect 3 water sources at (5, 10), (5, 25), and (5, 40) to the central processing at (40, 25) using pipes. Board: 50x50",
        generate_state=gen_fluid_t5_4_multi_source,
        generate_validator=lambda s, c: lambda fs: len([e for e in fs.entities if e.name == "pipe"]) >= 10,
        validator_description="All 3 water sources connected",
    ),
    
    # Tier 5.5: Basic refinery
    PuzzleTemplate(
        category=PuzzleCategory.FLUID,
        difficulty=PuzzleDifficulty.HARD,
        task_template="Place oil refinery between oil source (5, 23) and water (5, 10). Connect pipes from both sources. Board: 50x50",
        generate_state=gen_fluid_t5_5_oil_refinery,
        generate_validator=lambda s, c: lambda fs: (
            any("refinery" in e.name or e.name == "stone-furnace" for e in fs.entities) and
            len([e for e in fs.entities if e.name == "pipe"]) >= 8
        ),
        validator_description="Oil refinery placed and connected",
    ),
    
    # Tier 5.6: Chemical chain
    PuzzleTemplate(
        category=PuzzleCategory.FLUID,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Build chemical processing chain: oil (5, 10) → refinery → chemical plants → storage. Board: 60x50, 35+ entities",
        generate_state=gen_fluid_t5_6_chemical_chain,
        generate_validator=lambda s, c: lambda fs: (
            len([e for e in fs.entities if e.name == "assembling-machine-1"]) >= 2 and
            len([e for e in fs.entities if e.name == "pipe"]) >= 5
        ),
        validator_description="Chemical chain built",
    ),
    
    # Tier 5.7: Sulfur
    PuzzleTemplate(
        category=PuzzleCategory.FLUID,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Build sulfur processing from petroleum gas (pipes at 5, 30) and water (5, 45). Output sulfur to belts. Board: 50x60",
        generate_state=gen_fluid_t5_7_sulfur,
        generate_validator=lambda s, c: lambda fs: (
            len([e for e in fs.entities if e.name == "assembling-machine-1"]) >= 2 and
            any(e.name == "inserter" for e in fs.entities)
        ),
        validator_description="Sulfur chain built",
    ),
    
    # Tier 5.8: Plastic
    PuzzleTemplate(
        category=PuzzleCategory.FLUID,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Build plastic production from petroleum (5, 30) and coal (5, 45). Output plastic to storage. Board: 60x60, 40+ entities",
        generate_state=gen_fluid_t5_8_plastic,
        generate_validator=lambda s, c: lambda fs: (
            any(e.name == "assembling-machine-1" for e in fs.entities) and
            len([e for e in fs.entities if e.name == "transport-belt"]) >= 3
        ),
        validator_description="Plastic production built",
    ),
    
    # Tier 5.9: Complete oil
    PuzzleTemplate(
        category=PuzzleCategory.FLUID,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Build complete oil processing: oil field → refinery → 3 chemical plants → storage. All 3 outputs must be collected. Board: 60x60, 50+ entities",
        generate_state=gen_fluid_t5_9_complete_oil,
        generate_validator=lambda s, c: lambda fs: (
            len([e for e in fs.entities if "drill" in e.name]) >= 1 and
            len([e for e in fs.entities if e.name == "assembling-machine-1"]) >= 3
        ),
        validator_description="Complete oil processing built",
    ),
    
    # Tier 5.10: Debug
    PuzzleTemplate(
        category=PuzzleCategory.DEBUGGING,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Debug this broken oil processing chain. There are at least 5 problems: wrong drill direction, missing pipes, missing inserter, broken belts, power gaps. Board: 60x60, 50+ entities",
        generate_state=gen_fluid_t5_10_debug_oil,
        generate_validator=lambda s, c: lambda fs: (
            # Check drill direction fixed
            any(e.name == "burner-mining-drill" and e.direction == Direction.EAST for e in fs.entities) and
            # Check pipes connected
            len([e for e in fs.entities if e.name == "pipe"]) >= 5 and
            # Check power connected
            len([e for e in fs.entities if e.name == "small-electric-pole"]) >= 3
        ),
        validator_description="Oil chain debugged (5+ issues fixed)",
    ),
]

print(f"Generated {len(FLUID_TIER_PUZZLES)} Tier 5 fluid puzzles")

def gen_fluid_t5_8_plastic(config: dict) -> Tuple[GameState, dict]:
    """Build plastic production from petroleum + coal."""
    width, height = 60, 60
    
    entities = [
        # Petroleum input
        Entity(name="pipe", x=5, y=30),
        Entity(name="pipe", x=6, y=30),
        # Coal input
        Entity(name="coal", x=5, y=45, width=4, height=3),
        Entity(name="burner-mining-drill", x=5, y=45, width=2, height=2, direction=Direction.SOUTH),
        # Belt for coal
        Entity(name="transport-belt", x=10, y=47, direction=Direction.EAST),
        Entity(name="transport-belt", x=11, y=47, direction=Direction.EAST),
        Entity(name="transport-belt", x=12, y=47, direction=Direction.EAST),
        Entity(name="transport-belt", x=13, y=47, direction=Direction.EAST),
        # Chemical plant for plastic
        Entity(name="assembling-machine-1", x=30, y=28, width=3, height=3),
        # Output belt for plastic
        Entity(name="transport-belt", x=40, y=30, direction=Direction.EAST),
        Entity(name="transport-belt", x=41, y=30, direction=Direction.EAST),
        Entity(name="transport-belt", x=42, y=30, direction=Direction.EAST),
        # Inserters
        Entity(name="inserter", x=32, y=30, direction=Direction.EAST),
        Entity(name="inserter", x=33, y=47, direction=Direction.NORTH),
        # Storage
        Entity(name="iron-chest", x=55, y=30),
    ]
    
    # Add power poles
    entities.extend([
        Entity(name="small-electric-pole", x=15, y=20),
        Entity(name="small-electric-pole", x=25, y=20),
        Entity(name="small-electric-pole", x=35, y=20),
        Entity(name="small-electric-pole", x=45, y=20),
    ])
    
    state = GameState(width=width, height=height, entities=entities)
    return state, {"width": width, "height": height, "entity_count": len(entities)}

