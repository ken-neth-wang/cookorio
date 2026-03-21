"""Tests for the graph assembly orchestrator."""

from spatial_puzzle_eval.formatters import Direction
from spatial_puzzle_eval.graph.graph import build_graph
from .conftest import make_state, belt, inserter, drill, furnace


def test_minimal_chain():
    """drill → belt → belt → belt → inserter → furnace"""
    entities = [
        drill(0, 0, Direction.SOUTH),    # 2×2, output at (0, 2)
        belt(0, 2, Direction.EAST),
        belt(1, 2, Direction.EAST),
        belt(2, 2, Direction.EAST),
        inserter(3, 2, Direction.EAST),  # pickup (2,2), drop (4,2)
        furnace(4, 2),                   # 2×2 at (4,2)
    ]
    state = make_state(entities)
    graph = build_graph(state)

    assert graph.collisions == []
    assert len(graph.edges) > 0

    # Check that drill node exists
    drill_nodes = [n for n in graph.nodes if n.kind == "drill"]
    assert len(drill_nodes) == 1

    # Check that furnace node exists
    furnace_nodes = [n for n in graph.nodes if n.kind == "furnace"]
    assert len(furnace_nodes) == 1

    # Check belt segments
    belt_nodes = [n for n in graph.nodes if n.kind == "belt"]
    assert len(belt_nodes) >= 2  # at least left + right lane


def test_drill_direct_onto_belt():
    entities = [
        drill(0, 0, Direction.SOUTH),
        belt(0, 2, Direction.EAST),
    ]
    state = make_state(entities)
    graph = build_graph(state)

    # drill should connect to belt segment
    drill_nodes = [n for n in graph.nodes if n.kind == "drill"]
    belt_nodes = [n for n in graph.nodes if n.kind == "belt"]
    assert len(drill_nodes) == 1
    assert len(belt_nodes) >= 2

    # At least one edge from drill to belt
    drill_edges = [e for e in graph.edges if e.source in drill_nodes]
    assert len(drill_edges) >= 1


def test_two_inserters_into_furnace():
    entities = [
        inserter(3, 2, Direction.EAST),
        inserter(3, 4, Direction.EAST),
        furnace(4, 2),  # 2×2, covers (4,2)-(5,3)
        furnace(4, 4),  # separate furnace
    ]
    state = make_state(entities)
    graph = build_graph(state)

    inserter_nodes = [n for n in graph.nodes if n.kind == "inserter"]
    assert len(inserter_nodes) == 2


def test_disconnected_entities():
    entities = [
        drill(0, 0, Direction.SOUTH),
        furnace(10, 10),
    ]
    state = make_state(entities)
    graph = build_graph(state)

    # No edges between drill and furnace (too far apart)
    drill_nodes = {n for n in graph.nodes if n.kind == "drill"}
    furnace_nodes = {n for n in graph.nodes if n.kind == "furnace"}
    connecting = [e for e in graph.edges
                  if e.source in drill_nodes and e.target in furnace_nodes]
    assert len(connecting) == 0
