"""Factory graph assembly orchestrator."""

from __future__ import annotations

from typing import Dict, List, Tuple

from ..formatters import Entity, GameState
from .types import (
    DIRECTION_OFFSET,
    BeltSegment,
    FactoryGraph,
    GraphEdge,
    Lane,
    NodeId,
)
from .occupancy import build_occupancy
from .belts import group_belt_segments, detect_sideloads, _is_belt, _output_tile
from .entities import resolve_inserters, resolve_drill_output


def build_graph(state: GameState) -> FactoryGraph:
    """Build the complete item-flow graph for *state*."""
    grid, collisions = build_occupancy(state)

    segments = group_belt_segments(grid, state.entities)

    inserter_info = resolve_inserters(grid, state.entities)

    # --- Build node registry ---
    nodes: Dict[NodeId, Entity] = {}
    segment_node_ids: Dict[int, Tuple[NodeId, NodeId]] = {}
    tile_to_segment: Dict[Tuple[int, int], BeltSegment] = {}

    # Belt segment nodes (two per segment — left/right lane)
    for seg in segments:
        left_id = NodeId("belt", seg.id, Lane.LEFT)
        right_id = NodeId("belt", seg.id, Lane.RIGHT)
        # Use the head tile's entity as representative
        rep = grid.get(seg.head)
        if rep:
            nodes[left_id] = rep
            nodes[right_id] = rep
        segment_node_ids[seg.id] = (left_id, right_id)
        for tile in seg.tiles:
            tile_to_segment[tile] = seg

    # Non-belt entity nodes
    entity_index: Dict[int, NodeId] = {}  # id(entity) → NodeId
    idx = 0
    for entity in state.entities:
        if _is_belt(entity):
            continue
        kind = _entity_kind(entity)
        nid = NodeId(kind, idx)
        nodes[nid] = entity
        entity_index[id(entity)] = nid
        idx += 1

    # --- Build edges ---
    edges: List[GraphEdge] = []

    # Belt segment chaining: tail of one segment → head of next
    for seg in segments:
        tail_dir = seg.tail_direction
        out_tile = _output_tile(*seg.tail, tail_dir)
        target_seg = tile_to_segment.get(out_tile)
        if target_seg is not None and target_seg is not seg:
            src_left, src_right = segment_node_ids[seg.id]
            tgt_left, tgt_right = segment_node_ids[target_seg.id]
            # Straight connection: left→left, right→right
            edges.append(GraphEdge(src_left, tgt_left))
            edges.append(GraphEdge(src_right, tgt_right))

    # Sideloads → far lane only
    belt_at = {t: grid[t] for t in tile_to_segment}
    for src_seg, tgt_seg in detect_sideloads(belt_at, segments):
        src_left, src_right = segment_node_ids[src_seg.id]
        _tgt_left, tgt_right = segment_node_ids[tgt_seg.id]
        # Sideload items go to the far lane (right when coming from left side)
        edges.append(GraphEdge(src_left, tgt_right))
        edges.append(GraphEdge(src_right, tgt_right))

    # Drill outputs
    for entity in state.entities:
        if "mining-drill" not in entity.name:
            continue
        out_tile = resolve_drill_output(entity)
        if out_tile is None:
            continue
        drill_nid = entity_index.get(id(entity))
        if drill_nid is None:
            continue
        # Connect to belt segment or entity at the output tile
        if out_tile in tile_to_segment:
            seg = tile_to_segment[out_tile]
            tgt_left, tgt_right = segment_node_ids[seg.id]
            edges.append(GraphEdge(drill_nid, tgt_left))
            edges.append(GraphEdge(drill_nid, tgt_right))
        elif out_tile in grid:
            tgt_entity = grid[out_tile]
            tgt_nid = entity_index.get(id(tgt_entity))
            if tgt_nid is not None:
                edges.append(GraphEdge(drill_nid, tgt_nid))

    # Inserter connections
    for inserter, pickup_tile, drop_tile in inserter_info:
        ins_nid = entity_index.get(id(inserter))
        if ins_nid is None:
            continue

        # Pickup: entity/belt at pickup_tile → inserter
        _connect_tile_to_node(
            pickup_tile, ins_nid, grid, tile_to_segment,
            segment_node_ids, entity_index, edges, is_pickup=True,
        )

        # Drop: inserter → entity/belt at drop_tile
        _connect_tile_to_node(
            drop_tile, ins_nid, grid, tile_to_segment,
            segment_node_ids, entity_index, edges, is_pickup=False,
        )

    graph = FactoryGraph(
        nodes=nodes,
        edges=edges,
        collisions=collisions,
    )
    graph._belt_segments = segments
    graph._tile_to_segment = tile_to_segment
    graph._segment_node_ids = segment_node_ids
    return graph


_KIND_TABLE: list[tuple[str, str]] = [
    ("mining-drill", "drill"),
    ("furnace", "furnace"),
    ("inserter", "inserter"),
    ("chest", "chest"),
    ("assembling-machine", "assembler"),
    ("oil-refinery", "refinery"),
    ("chemical-plant", "chemplant"),
    ("lab", "lab"),
    ("electric-pole", "pole"),
    ("substation", "pole"),
    ("roboport", "roboport"),
    ("beacon", "beacon"),
    ("rocket-silo", "silo"),
]


def _entity_kind(entity: Entity) -> str:
    """Derive a short kind tag from an entity name."""
    name = entity.name
    for substring, tag in _KIND_TABLE:
        if substring in name:
            return tag
    return name


def _connect_tile_to_node(
    tile: Tuple[int, int],
    node_id: NodeId,
    grid: Dict[Tuple[int, int], Entity],
    tile_to_segment: Dict[Tuple[int, int], BeltSegment],
    segment_node_ids: Dict[int, Tuple[NodeId, NodeId]],
    entity_index: Dict[int, NodeId],
    edges: List[GraphEdge],
    *,
    is_pickup: bool,
) -> None:
    """Add edges connecting *tile* to/from *node_id*.

    If *is_pickup* is True the edge goes tile→node_id (pickup from belt/entity).
    Otherwise node_id→tile (drop onto belt/entity).
    """
    if tile in tile_to_segment:
        seg = tile_to_segment[tile]
        left, right = segment_node_ids[seg.id]
        if is_pickup:
            edges.append(GraphEdge(left, node_id))
            edges.append(GraphEdge(right, node_id))
        else:
            edges.append(GraphEdge(node_id, left))
            edges.append(GraphEdge(node_id, right))
    elif tile in grid:
        target_entity = grid[tile]
        if not _is_belt(target_entity):
            tgt_nid = entity_index.get(id(target_entity))
            if tgt_nid is not None:
                if is_pickup:
                    edges.append(GraphEdge(tgt_nid, node_id))
                else:
                    edges.append(GraphEdge(node_id, tgt_nid))
