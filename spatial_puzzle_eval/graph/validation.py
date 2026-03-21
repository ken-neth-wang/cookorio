"""Reachability queries and validator factory."""

from __future__ import annotations

from collections import deque
from typing import Callable, Dict, List, Set, Tuple

from ..formatters import Entity, GameState
from .types import FactoryGraph, NodeId
from .graph import build_graph


def can_reach(graph: FactoryGraph, source: NodeId, target: NodeId) -> bool:
    """Return True if *target* is reachable from *source* via directed edges."""
    if source == target:
        return True

    adj: Dict[NodeId, List[NodeId]] = {}
    for edge in graph.edges:
        adj.setdefault(edge.source, []).append(edge.target)

    visited: Set[NodeId] = {source}
    queue = deque([source])
    while queue:
        current = queue.popleft()
        for neighbour in adj.get(current, []):
            if neighbour == target:
                return True
            if neighbour not in visited:
                visited.add(neighbour)
                queue.append(neighbour)
    return False


def validate_flow(
    graph: FactoryGraph,
    source_filter: Callable[[Entity], bool],
    target_filter: Callable[[Entity], bool],
) -> bool:
    """Check that every source node can reach at least one target node.

    Returns False if there are no source nodes, no target nodes, or any
    source cannot reach any target.
    """
    sources = [nid for nid, e in graph.nodes.items() if source_filter(e)]
    targets = [nid for nid, e in graph.nodes.items() if target_filter(e)]

    if not sources or not targets:
        return False

    # Pre-build adjacency once
    adj: Dict[NodeId, List[NodeId]] = {}
    for edge in graph.edges:
        adj.setdefault(edge.source, []).append(edge.target)

    target_set = set(targets)

    for src in sources:
        if not _bfs_reaches_any(src, target_set, adj):
            return False
    return True


def _bfs_reaches_any(
    start: NodeId,
    targets: Set[NodeId],
    adj: Dict[NodeId, List[NodeId]],
) -> bool:
    if start in targets:
        return True
    visited: Set[NodeId] = {start}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        for neighbour in adj.get(current, []):
            if neighbour in targets:
                return True
            if neighbour not in visited:
                visited.add(neighbour)
                queue.append(neighbour)
    return False


def make_graph_validator(
    checks: List[Tuple[Callable[[Entity], bool], Callable[[Entity], bool]]],
) -> Callable[[GameState], bool]:
    """Create a validator function compatible with the puzzle framework.

    *checks* is a list of ``(source_filter, target_filter)`` pairs.  The
    returned callable builds the factory graph and returns ``True`` only
    when:

    1. There are no tile collisions.
    2. Every ``(source, target)`` flow check passes.

    Example::

        validator = make_graph_validator([
            (lambda e: "mining-drill" in e.name, lambda e: "furnace" in e.name),
        ])
        assert validator(state)  # drill ore reaches furnace
    """

    def _validate(state: GameState) -> bool:
        graph = build_graph(state)

        if graph.collisions:
            return False

        for src_filter, tgt_filter in checks:
            if not validate_flow(graph, src_filter, tgt_filter):
                return False

        return True

    return _validate
