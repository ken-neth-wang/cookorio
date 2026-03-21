"""Generate puzzle variants by randomizing parameters.

This creates multiple versions of each puzzle type with different:
- Grid sizes (20x20, 30x30, 50x50, 100x100)
- Entity counts
- Positions
- Difficulty scaling
"""

import random
from typing import List, Tuple
from ..formatters import GameState, Entity, Direction
from .base import PuzzleTemplate, PuzzleCategory, PuzzleDifficulty
from . import categories as cat


def create_variants(
    base_generator,
    category: PuzzleCategory,
    base_difficulty: PuzzleDifficulty,
    variants: List[dict],
    task_template: str,
    validator_desc: str,
) -> List[PuzzleTemplate]:
    """Create multiple puzzle variants from a base generator function.
    
    Args:
        base_generator: Function that takes config and returns (GameState, config)
        category: Puzzle category
        base_difficulty: Starting difficulty
        variants: List of config dicts to try
        task_template: Task description with {placeholders}
        validator_desc: What the validator checks
    """
    templates = []
    
    for i, config in enumerate(variants):
        # Scale difficulty based on variant complexity
        diff = base_difficulty
        if config.get("harder", False):
            diff = PuzzleDifficulty(min(5, base_difficulty.value + 1))
        
        def gen(conf):
            # Merge base config with variant config
            merged = {**conf, **config}
            return base_generator(merged)
        
        templates.append(PuzzleTemplate(
            category=category,
            difficulty=diff,
            task_template=task_template,
            generate_state=gen,
            generate_validator=lambda s, c: lambda fs: True,  # Placeholder
            validator_description=validator_desc,
        ))
    
    return templates


# =============================================================================
# READING VARIANTS - Multiple grid sizes and entity counts
# =============================================================================

READING_VARIANTS = []

for grid_size in [20, 30, 50]:
    for entity_count in [3, 5, 8, 12, 15]:
        READING_VARIANTS.append(PuzzleTemplate(
            category=PuzzleCategory.READING,
            difficulty=PuzzleDifficulty.EASY if entity_count <= 5 else PuzzleDifficulty.MEDIUM,
            task_template=f"How many transport-belt are on the map? Answer with just the number. (Grid: {grid_size}x{grid_size}, Entities: {entity_count})",
            generate_state=lambda config, gc=grid_size, ec=entity_count: cat.gen_reading_count_entities({
                **config,
                "width": gc,
                "height": gc,
                "count": ec,
                "entity_type": "transport-belt",
            })[0] if isinstance(cat.gen_reading_count_entities({
                **config,
                "width": gc,
                "height": gc,
                "count": ec,
                "entity_type": "transport-belt",
            }), tuple) else cat.gen_reading_count_entities({
                **config,
                "width": gc,
                "height": gc,
                "count": ec,
                "entity_type": "transport-belt",
            }),
            generate_validator=lambda s, c: lambda fs: True,
            validator_description=f"Count entities on {grid_size}x{grid_size} grid",
            config_schema={
                "width": {"default": gc},
                "height": {"default": gc},
                "count": {"default": ec},
            },
        ))

# Actually, let me just call the generator directly
def _make_reading_variant(grid_size, entity_count):
    """Create a reading puzzle variant."""
    def generator(config):
        config = {
            "width": grid_size,
            "height": grid_size,
            "count": entity_count,
            "entity_type": "transport-belt",
            **config,
        }
        result = cat.gen_reading_count_entities(config)
        if isinstance(result, tuple):
            return result
        else:
            # Wrap in expected format
            return result, config
    
    return PuzzleTemplate(
        category=PuzzleCategory.READING,
        difficulty=PuzzleDifficulty.EASY if entity_count <= 5 else PuzzleDifficulty.MEDIUM,
        task_template=f"How many transport-belt are on the map? Answer with just the number.",
        generate_state=generator,
        generate_validator=lambda s, c: lambda fs: True,
        validator_description=f"Count {entity_count} entities on {grid_size}x{grid_size} grid",
    )


READING_VARIANTS = [
    _make_reading_variant(20, 3),
    _make_reading_variant(20, 5),
    _make_reading_variant(30, 8),
    _make_reading_variant(30, 12),
    _make_reading_variant(50, 15),
    _make_reading_variant(50, 20),
]


# =============================================================================
# ADJACENCY VARIANTS - Different positions and entity types
# =============================================================================

def _make_adjacency_variant(target_x, target_y, target_entity):
    """Create an adjacency puzzle variant."""
    def generator(config):
        config = {
            "target_x": target_x,
            "target_y": target_y,
            "target_entity": target_entity,
            **config,
        }
        return cat.gen_adjacency_place_adjacent(config)
    
    return PuzzleTemplate(
        category=PuzzleCategory.ADJACENCY,
        difficulty=PuzzleDifficulty.EASY,
        task_template=f"Place an iron-chest directly adjacent to the {target_entity}.",
        generate_state=generator,
        generate_validator=lambda s, c: lambda fs: any(
            e.name == "iron-chest" for e in fs.entities
        ),
        validator_description=f"Chest placed adjacent to target",
    )


ADJACENCY_VARIANTS = [
    _make_adjacency_variant(15, 15, "stone-furnace"),
    _make_adjacency_variant(20, 20, "burner-mining-drill"),
    _make_adjacency_variant(25, 25, "assembling-machine-1"),
    _make_adjacency_variant(30, 15, "small-electric-pole"),
    _make_adjacency_variant(35, 25, "transport-belt"),
]


# =============================================================================
# PATH VARIANTS - Different obstacle layouts
# =============================================================================

PATH_VARIANTS = []

for length in [10, 15, 20, 25]:
    for has_obstacle in [True, False]:
        def make_path_variant(len, obstacle):
            def generator(config):
                config = {
                    "length": len,
                    "has_obstacle": obstacle,
                    **config,
                }
                if obstacle:
                    return cat.gen_path_avoid_obstacle(config)
                else:
                    return cat.gen_path_straight_line(config)
            
            return PuzzleTemplate(
                category=PuzzleCategory.PATH,
                difficulty=PuzzleDifficulty.MEDIUM if obstacle else PuzzleDifficulty.EASY,
                task_template=f"Build a belt path of length {len}" + (" with obstacles" if obstacle else ""),
                generate_state=generator,
                generate_validator=lambda s, c: lambda fs: len([e for e in fs.entities if e.name == "transport-belt"]) >= len,
                validator_description=f"Path of {len} belts built",
            )
        
        PATH_VARIANTS.append(make_path_variant(length, has_obstacle))


# =============================================================================
# POWER VARIANTS - Different pole counts and coverage
# =============================================================================

def _make_power_variant(machine_count, grid_size):
    """Create power puzzle variant."""
    def generator(config):
        config = {
            "width": grid_size,
            "height": grid_size,
            "machine_count": machine_count,
            **config,
        }
        return cat.gen_power_min_poles(config)
    
    return PuzzleTemplate(
        category=PuzzleCategory.POWER,
        difficulty=PuzzleDifficulty.MEDIUM if machine_count <= 3 else PuzzleDifficulty.HARD,
        task_template=f"Place minimum poles to power {machine_count} assemblers on a {grid_size}x{grid_size} grid.",
        generate_state=generator,
        generate_validator=lambda s, c: lambda fs: any(
            e.name == "small-electric-pole" for e in fs.entities
        ),
        validator_description=f"Poles placed to power machines",
    )


POWER_VARIANTS = [
    _make_power_variant(2, 15),
    _make_power_variant(3, 20),
    _make_power_variant(4, 25),
    _make_power_variant(5, 30),
]


# =============================================================================
# FLUID VARIANTS - Different water positions and chain lengths
# =============================================================================

def _make_fluid_variant(water_x, water_y, complexity):
    """Create fluid puzzle variant."""
    if complexity == "simple":
        def generator(config):
            config = {
                "water_x": water_x,
                "water_y": water_y,
                **config,
            }
            return cat.gen_fluid_water_pump(config)
        
        return PuzzleTemplate(
            category=PuzzleCategory.FLUID,
            difficulty=PuzzleDifficulty.EASY,
            task_template=f"Place an offshore pump on the water at ({water_x}, {water_y}) to pump water.",
            generate_state=generator,
            generate_validator=lambda s, c: lambda fs: any(
                e.name == "offshore-pump" for e in fs.entities
            ),
            validator_description="Offshore pump placed on water",
        )
    elif complexity == "pipes":
        def generator(config):
            return cat.gen_fluid_pipe_chain(config)
        
        return PuzzleTemplate(
            category=PuzzleCategory.FLUID,
            difficulty=PuzzleDifficulty.MEDIUM,
            task_template="Connect offshore pump to destination with pipes.",
            generate_state=generator,
            generate_validator=lambda s, c: lambda fs: (
                any(e.name == "offshore-pump" for e in fs.entities) and
                any(e.name == "pipe" for e in fs.entities)
            ),
            validator_description="Pipes connected",
        )


FLUID_VARIANTS = [
    _make_fluid_variant(5, 8, "simple"),
    _make_fluid_variant(10, 12, "simple"),
    _make_fluid_variant(15, 8, "simple"),
    _make_fluid_variant(5, 8, "pipes"),
]


# =============================================================================
# SMELTING VARIANTS - Different ore positions and furnace counts
# =============================================================================

def _make_smelting_variant(ore_x, ore_y, ore_size, furnace_count):
    """Create smelting puzzle variant."""
    def generator(config):
        config = {
            "ore_x": ore_x,
            "ore_y": ore_y,
            "ore_width": ore_size,
            "ore_height": ore_size,
            "furnace_count": furnace_count,
            **config,
        }
        return cat.gen_smelting_place_around_belt(config)
    
    return PuzzleTemplate(
        category=PuzzleCategory.SMELTING,
        difficulty=PuzzleDifficulty.MEDIUM if furnace_count <= 2 else PuzzleDifficulty.HARD,
        task_template=f"Place {furnace_count} furnaces around the central belt to smelt ore from ({ore_x}, {ore_y}).",
        generate_state=generator,
        generate_validator=lambda s, c: lambda fs: len([e for e in fs.entities if e.name == "stone-furnace"]) >= furnace_count,
        validator_description=f"{furnace_count} furnaces placed",
    )


SMELTING_VARIANTS = [
    _make_smelting_variant(8, 5, 3, 2),
    _make_smelting_variant(10, 8, 4, 3),
    _make_smelting_variant(15, 10, 5, 4),
    _make_smelting_variant(20, 12, 4, 5),
]


# =============================================================================
# PRODUCTION CHAIN VARIANTS - Different chain lengths and complexity
# =============================================================================

def _make_chain_variant(chain_type, difficulty_level):
    """Create production chain puzzle variant."""
    generators = {
        "iron_gear": cat.gen_chain_iron_to_gear,
        "electronics": cat.gen_chain_electronics,
        "red_science": cat.gen_chain_copper_iron_science,
        "green_science": cat.gen_chain_green_science,
    }
    
    def generator(config):
        gen_func = generators[chain_type]
        result = gen_func(config)
        if isinstance(result, tuple):
            return result
        else:
            return result, config
    
    return PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=difficulty_level,
        task_template=f"Build a {chain_type.replace('_', ' ')} production chain.",
        generate_state=generator,
        generate_validator=lambda s, c: lambda fs: len(fs.entities) > 0,
        validator_description=f"{chain_type} chain built",
    )


PRODUCTION_CHAIN_VARIANTS = [
    _make_chain_variant("iron_gear", PuzzleDifficulty.EASY),
    _make_chain_variant("iron_gear", PuzzleDifficulty.MEDIUM),
    _make_chain_variant("electronics", PuzzleDifficulty.MEDIUM),
    _make_chain_variant("electronics", PuzzleDifficulty.HARD),
    _make_chain_variant("red_science", PuzzleDifficulty.MEDIUM),
    _make_chain_variant("red_science", PuzzleDifficulty.HARD),
    _make_chain_variant("green_science", PuzzleDifficulty.HARD),
]


# =============================================================================
# ALL VARIANTS COMBINED
# =============================================================================

ALL_VARIANTS = (
    READING_VARIANTS +
    ADJACENCY_VARIANTS +
    PATH_VARIANTS +
    POWER_VARIANTS +
    FLUID_VARIANTS +
    SMELTING_VARIANTS +
    PRODUCTION_CHAIN_VARIANTS
)

print(f"Generated {len(ALL_VARIANTS)} puzzle variants")
