"""Data structures and direction helpers for the factory graph."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Tuple

from ..formatters import Direction, Entity

# Direction → (dx, dy) offset.  NORTH = up = y-1 in screen coords.
DIRECTION_OFFSET: Dict[Direction, Tuple[int, int]] = {
    Direction.NORTH: (0, -1),
    Direction.SOUTH: (0, 1),
    Direction.EAST: (1, 0),
    Direction.WEST: (-1, 0),
}

_OPPOSITE: Dict[Direction, Direction] = {
    Direction.NORTH: Direction.SOUTH,
    Direction.SOUTH: Direction.NORTH,
    Direction.EAST: Direction.WEST,
    Direction.WEST: Direction.EAST,
}


def opposite_direction(d: Direction) -> Direction:
    """Return the direction 180° from *d*."""
    return _OPPOSITE[d]


class Lane(Enum):
    """Belt lane identifier (looking in the belt's travel direction)."""
    LEFT = "LEFT"
    RIGHT = "RIGHT"


@dataclass(frozen=True)
class NodeId:
    """Hashable identifier for a node in the factory graph.

    *kind* is a short tag such as ``"belt"``, ``"inserter"``, ``"drill"``,
    ``"furnace"``, etc.  *index* distinguishes instances.  *lane* is set
    only for belt-segment nodes (one node per lane).
    """
    kind: str
    index: int
    lane: Optional[Lane] = None

    def __repr__(self) -> str:
        parts = [self.kind, str(self.index)]
        if self.lane is not None:
            parts.append(self.lane.value)
        return f"NodeId({', '.join(parts)})"


@dataclass
class BeltSegment:
    """A contiguous chain of belt tiles travelling in the same logical stream."""
    id: int
    tiles: List[Tuple[int, int]]  # ordered head → tail
    direction_at: Dict[Tuple[int, int], Direction]  # per-tile direction

    @property
    def head(self) -> Tuple[int, int]:
        return self.tiles[0]

    @property
    def tail(self) -> Tuple[int, int]:
        return self.tiles[-1]

    @property
    def tail_direction(self) -> Direction:
        return self.direction_at[self.tail]


@dataclass(frozen=True)
class GraphEdge:
    """A directed edge in the factory graph."""
    source: NodeId
    target: NodeId
    item_type: Optional[str] = None


@dataclass
class FactoryGraph:
    """Complete item-flow graph for a factory layout."""
    nodes: Dict[NodeId, Entity]  # node → originating entity
    edges: List[GraphEdge]
    collisions: List[Tuple[Tuple[int, int], List[Entity]]]  # (tile, entities)

    # Internal lookups populated during build
    _belt_segments: List[BeltSegment] = field(default_factory=list, repr=False)
    _tile_to_segment: Dict[Tuple[int, int], BeltSegment] = field(
        default_factory=dict, repr=False
    )
    _segment_node_ids: Dict[int, Tuple[NodeId, NodeId]] = field(
        default_factory=dict, repr=False
    )
