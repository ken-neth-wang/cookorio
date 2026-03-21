"""Occupancy grid construction and collision detection."""

from __future__ import annotations

from typing import Dict, List, Tuple

from ..formatters import Entity, GameState

# Ground resources — these don't collide with placed buildings.
# Water is NOT included: you cannot build on water in Factorio.
_RESOURCE_NAMES = frozenset({
    "iron-ore", "copper-ore", "coal", "stone", "uranium-ore",
    "crude-oil",
})


def _is_resource(entity: Entity) -> bool:
    return entity.name in _RESOURCE_NAMES


def build_occupancy(
    state: GameState,
) -> Tuple[Dict[Tuple[int, int], Entity], List[Tuple[Tuple[int, int], List[Entity]]]]:
    """Build an occupancy grid and report collisions.

    Ground resources (ore, oil) are skipped — in Factorio,
    buildings sit on top of resource patches without colliding.
    Water is NOT skipped: you cannot build on water tiles.

    Returns
    -------
    grid : dict[(x, y) -> Entity]
        Maps each tile to the *first* placed entity there.
    collisions : list[(tile, [entity, …])]
        Every tile where two or more *placed* entities overlap.
    """
    grid: Dict[Tuple[int, int], Entity] = {}
    overlap: Dict[Tuple[int, int], List[Entity]] = {}

    for entity in state.entities:
        if _is_resource(entity):
            continue
        for x in range(int(entity.x), int(entity.x) + entity.width):
            for y in range(int(entity.y), int(entity.y) + entity.height):
                tile = (x, y)
                if tile in grid:
                    # Collision
                    if tile not in overlap:
                        overlap[tile] = [grid[tile]]
                    overlap[tile].append(entity)
                else:
                    grid[tile] = entity

    collisions = [(tile, entities) for tile, entities in sorted(overlap.items())]
    return grid, collisions
