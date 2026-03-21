"""Tests for reachability and the validator factory."""

from spatial_puzzle_eval.formatters import Direction
from spatial_puzzle_eval.graph import build_graph, validate_flow, make_graph_validator
from spatial_puzzle_eval.graph.validation import can_reach
from .conftest import make_state, belt, inserter, drill, furnace, chest


def _drill_to_furnace_state():
    """drill → 3 belts → inserter → furnace"""
    return make_state([
        drill(0, 0, Direction.SOUTH),
        belt(0, 2, Direction.EAST),
        belt(1, 2, Direction.EAST),
        belt(2, 2, Direction.EAST),
        inserter(3, 2, Direction.EAST),
        furnace(4, 2),
    ])


def test_connected_chain_passes():
    state = _drill_to_furnace_state()
    graph = build_graph(state)
    assert validate_flow(
        graph,
        lambda e: "mining-drill" in e.name,
        lambda e: "furnace" in e.name,
    )


def test_rotated_inserter_fails():
    """Inserter facing wrong way breaks the chain."""
    state = make_state([
        drill(0, 0, Direction.SOUTH),
        belt(0, 2, Direction.EAST),
        belt(1, 2, Direction.EAST),
        belt(2, 2, Direction.EAST),
        inserter(3, 2, Direction.WEST),  # faces away from furnace
        furnace(4, 2),
    ])
    graph = build_graph(state)
    assert not validate_flow(
        graph,
        lambda e: "mining-drill" in e.name,
        lambda e: "furnace" in e.name,
    )


def test_removed_belt_fails():
    """Missing belt in the middle breaks the chain."""
    state = make_state([
        drill(0, 0, Direction.SOUTH),
        belt(0, 2, Direction.EAST),
        # belt(1, 2) missing!
        belt(2, 2, Direction.EAST),
        inserter(3, 2, Direction.EAST),
        furnace(4, 2),
    ])
    graph = build_graph(state)
    assert not validate_flow(
        graph,
        lambda e: "mining-drill" in e.name,
        lambda e: "furnace" in e.name,
    )


def test_overlapping_entities_fail_validator():
    """Collisions cause make_graph_validator to reject."""
    state = make_state([
        belt(5, 5, Direction.EAST),
        chest(5, 5),  # collision
    ])
    validator = make_graph_validator([])
    assert not validator(state)


def test_make_graph_validator_connected():
    state = _drill_to_furnace_state()
    validator = make_graph_validator([
        (lambda e: "mining-drill" in e.name, lambda e: "furnace" in e.name),
    ])
    assert validator(state)


def test_make_graph_validator_disconnected():
    state = make_state([
        drill(0, 0, Direction.SOUTH),
        furnace(15, 15),  # far away, disconnected
    ])
    validator = make_graph_validator([
        (lambda e: "mining-drill" in e.name, lambda e: "furnace" in e.name),
    ])
    assert not validator(state)


def test_can_reach_self():
    state = make_state([drill(0, 0, Direction.SOUTH)])
    graph = build_graph(state)
    drill_nodes = [n for n in graph.nodes if n.kind == "drill"]
    assert len(drill_nodes) == 1
    assert can_reach(graph, drill_nodes[0], drill_nodes[0])


def test_no_sources_returns_false():
    state = make_state([furnace(5, 5)])
    graph = build_graph(state)
    assert not validate_flow(
        graph,
        lambda e: "mining-drill" in e.name,  # no drills
        lambda e: "furnace" in e.name,
    )


def test_full_drill_furnace_assembler_path():
    """Full chain: drill → belt → inserter → furnace → inserter → belt → inserter → assembler."""
    from spatial_puzzle_eval.formatters import Entity
    assembler = Entity(name="assembling-machine-1", x=12, y=2, width=3, height=3)
    state = make_state([
        drill(0, 0, Direction.SOUTH),
        belt(0, 2, Direction.EAST),
        belt(1, 2, Direction.EAST),
        belt(2, 2, Direction.EAST),
        inserter(3, 2, Direction.EAST),
        furnace(4, 2),
        inserter(6, 2, Direction.EAST),  # pickup from furnace (5,2 still in furnace footprint? no, furnace is 2x2 at (4,2)→(5,3), inserter at (6,2) picks from (5,2) which is inside furnace)
        belt(7, 2, Direction.EAST),
        belt(8, 2, Direction.EAST),
        belt(9, 2, Direction.EAST),
        belt(10, 2, Direction.EAST),
        inserter(11, 2, Direction.EAST),  # picks from (10,2), drops at (12,2)
        assembler,
    ])
    validator = make_graph_validator([
        (lambda e: "mining-drill" in e.name, lambda e: "furnace" in e.name),
        (lambda e: "furnace" in e.name, lambda e: "assembling-machine" in e.name),
    ])
    assert validator(state)
