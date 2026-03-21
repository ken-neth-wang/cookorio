"""Belt segment grouping with lane awareness."""

from __future__ import annotations

from typing import Dict, List, Optional, Set, Tuple

from ..formatters import Direction, Entity
from .types import DIRECTION_OFFSET, BeltSegment


# Belt entity names we recognise.
_BELT_NAMES = frozenset({
    "transport-belt",
    "fast-transport-belt",
    "express-transport-belt",
})


def _is_belt(entity: Entity) -> bool:
    return entity.name in _BELT_NAMES


def _output_tile(x: int, y: int, direction: Direction) -> Tuple[int, int]:
    """The tile a belt at (x, y) facing *direction* feeds into."""
    dx, dy = DIRECTION_OFFSET[direction]
    return (x + dx, y + dy)


def _input_tile(x: int, y: int, direction: Direction) -> Tuple[int, int]:
    """The tile a belt at (x, y) receives from (directly behind it)."""
    dx, dy = DIRECTION_OFFSET[direction]
    return (x - dx, y - dy)


def group_belt_segments(
    grid: Dict[Tuple[int, int], Entity],
    entities: List[Entity],
) -> List[BeltSegment]:
    """Group belt tiles into contiguous directional segments.

    Algorithm (chain-follow, not flood-fill):
    1. Build a lookup of belt tiles.
    2. Find *segment heads*: belt tiles that no other belt outputs into.
    3. From each head, follow forward until a non-belt or already-visited
       tile is reached.
    4. When the next tile is an already-visited belt, record the
       connection but don't merge segments.

    Returns an ordered list of ``BeltSegment`` objects.
    """
    # 1. Belt-tile lookup
    belt_at: Dict[Tuple[int, int], Entity] = {}
    for entity in entities:
        if _is_belt(entity) and entity.direction is not None:
            tile = (int(entity.x), int(entity.y))
            belt_at[tile] = entity

    if not belt_at:
        return []

    # 2. Find tiles that are fed by another belt
    fed_tiles: Set[Tuple[int, int]] = set()
    for tile, entity in belt_at.items():
        out = _output_tile(*tile, entity.direction)
        if out in belt_at:
            fed_tiles.add(out)

    # Segment heads = belt tiles NOT in fed_tiles
    heads = [t for t in belt_at if t not in fed_tiles]
    # Deterministic ordering
    heads.sort()

    # If every tile is fed (cycle), pick one arbitrary start
    if not heads:
        heads = [min(belt_at.keys())]

    # 3. Chain-follow from each head
    visited: Set[Tuple[int, int]] = set()
    segments: List[BeltSegment] = []
    seg_id = 0

    for head in heads:
        if head in visited:
            continue

        tiles: List[Tuple[int, int]] = []
        direction_at: Dict[Tuple[int, int], Direction] = {}
        current = head

        while current in belt_at and current not in visited:
            visited.add(current)
            entity = belt_at[current]
            tiles.append(current)
            direction_at[current] = entity.direction
            current = _output_tile(*current, entity.direction)

        if tiles:
            segments.append(BeltSegment(id=seg_id, tiles=tiles, direction_at=direction_at))
            seg_id += 1

    # Pick up any belt tiles missed (isolated cycles)
    for tile in belt_at:
        if tile not in visited:
            entity = belt_at[tile]
            tiles_list: List[Tuple[int, int]] = []
            dir_at: Dict[Tuple[int, int], Direction] = {}
            current = tile
            while current in belt_at and current not in visited:
                visited.add(current)
                entity = belt_at[current]
                tiles_list.append(current)
                dir_at[current] = entity.direction
                current = _output_tile(*current, entity.direction)
            if tiles_list:
                segments.append(BeltSegment(id=seg_id, tiles=tiles_list, direction_at=dir_at))
                seg_id += 1

    return segments


def detect_sideloads(
    belt_at: Dict[Tuple[int, int], Entity],
    segments: List[BeltSegment],
) -> List[Tuple[BeltSegment, BeltSegment]]:
    """Detect sideloads: a belt's output enters a perpendicular belt.

    Returns pairs ``(source_segment, target_segment)`` where the source
    feeds into the *far lane* of the target.
    """
    tile_to_seg: Dict[Tuple[int, int], BeltSegment] = {}
    for seg in segments:
        for tile in seg.tiles:
            tile_to_seg[tile] = seg

    sideloads: List[Tuple[BeltSegment, BeltSegment]] = []
    for seg in segments:
        tail = seg.tail
        tail_dir = seg.tail_direction
        out = _output_tile(*tail, tail_dir)
        if out in belt_at:
            target_entity = belt_at[out]
            target_dir = target_entity.direction
            if target_dir is not None and target_dir != tail_dir:
                target_seg = tile_to_seg.get(out)
                if target_seg is not None and target_seg is not seg:
                    sideloads.append((seg, target_seg))

    return sideloads
