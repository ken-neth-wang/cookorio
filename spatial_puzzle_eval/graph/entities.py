"""Inserter and drill output resolution."""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from ..formatters import Direction, Entity
from .types import DIRECTION_OFFSET, opposite_direction


def resolve_inserters(
    grid: Dict[Tuple[int, int], Entity],
    entities: List[Entity],
) -> List[Tuple[Entity, Tuple[int, int], Tuple[int, int]]]:
    """Resolve each inserter's pickup and drop tiles.

    An inserter picks up from the tile *behind* it (opposite its facing
    direction) and drops onto the tile *in front* (its facing direction).

    Returns a list of ``(inserter_entity, pickup_tile, drop_tile)``.
    Only inserters with a valid direction are included.
    """
    results: List[Tuple[Entity, Tuple[int, int], Tuple[int, int]]] = []
    for entity in entities:
        if "inserter" not in entity.name:
            continue
        if entity.direction is None:
            continue

        cx, cy = int(entity.x), int(entity.y)
        dx, dy = DIRECTION_OFFSET[entity.direction]
        odx, ody = DIRECTION_OFFSET[opposite_direction(entity.direction)]

        pickup = (cx + odx, cy + ody)
        drop = (cx + dx, cy + dy)
        results.append((entity, pickup, drop))

    return results


# Entity sizes used for drill output calculation.
# Factorio drills are 2×2 (burner) or 3×3 (electric).
_DRILL_SIZE: Dict[str, int] = {
    "burner-mining-drill": 2,
    "electric-mining-drill": 3,
}


def resolve_drill_output(
    entity: Entity,
) -> Optional[Tuple[int, int]]:
    """Return the output tile of a mining drill.

    The output tile is 1 tile beyond the footprint edge in the drill's
    facing direction, centered on the footprint span perpendicular to
    the facing direction.

    For a 2×2 burner drill facing SOUTH with origin (x, y):
      footprint covers (x, y) to (x+1, y+1)
      output tile = (x, y+2)  — 1 tile below the bottom edge, left-aligned

    Returns ``None`` if the entity is not a recognised drill or has no
    direction.
    """
    if entity.direction is None:
        return None

    size = _DRILL_SIZE.get(entity.name)
    if size is None:
        return None

    ox, oy = int(entity.x), int(entity.y)
    d = entity.direction
    dx, dy = DIRECTION_OFFSET[d]

    if d == Direction.NORTH:
        # Output is 1 tile above the top edge, left-most column
        return (ox, oy - 1)
    elif d == Direction.SOUTH:
        # 1 tile below the bottom edge
        return (ox, oy + size)
    elif d == Direction.EAST:
        # 1 tile right of the right edge
        return (ox + size, oy)
    elif d == Direction.WEST:
        # 1 tile left of the left edge
        return (ox - 1, oy)

    return None
