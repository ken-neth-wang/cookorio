"""Tests for inserter and drill resolution."""

from spatial_puzzle_eval.formatters import Direction
from spatial_puzzle_eval.graph.entities import resolve_inserters, resolve_drill_output
from spatial_puzzle_eval.graph.occupancy import build_occupancy
from .conftest import make_state, inserter, drill, belt, furnace


def test_inserter_east():
    ins = inserter(5, 5, Direction.EAST)
    state = make_state([ins])
    grid, _ = build_occupancy(state)
    results = resolve_inserters(grid, state.entities)
    assert len(results) == 1
    _, pickup, drop = results[0]
    assert pickup == (4, 5)  # behind (west)
    assert drop == (6, 5)    # in front (east)


def test_inserter_north():
    ins = inserter(5, 5, Direction.NORTH)
    state = make_state([ins])
    grid, _ = build_occupancy(state)
    results = resolve_inserters(grid, state.entities)
    _, pickup, drop = results[0]
    assert pickup == (5, 6)  # behind (south)
    assert drop == (5, 4)    # in front (north)


def test_inserter_south():
    ins = inserter(5, 5, Direction.SOUTH)
    state = make_state([ins])
    grid, _ = build_occupancy(state)
    results = resolve_inserters(grid, state.entities)
    _, pickup, drop = results[0]
    assert pickup == (5, 4)
    assert drop == (5, 6)


def test_inserter_west():
    ins = inserter(5, 5, Direction.WEST)
    state = make_state([ins])
    grid, _ = build_occupancy(state)
    results = resolve_inserters(grid, state.entities)
    _, pickup, drop = results[0]
    assert pickup == (6, 5)
    assert drop == (4, 5)


def test_non_inserter_ignored():
    state = make_state([belt(0, 0, Direction.EAST)])
    grid, _ = build_occupancy(state)
    results = resolve_inserters(grid, state.entities)
    assert results == []


def test_drill_south():
    d = drill(5, 5, Direction.SOUTH)
    out = resolve_drill_output(d)
    # 2×2 drill at (5,5), footprint (5,5)-(6,6), output 1 below bottom
    assert out == (5, 7)


def test_drill_north():
    d = drill(5, 5, Direction.NORTH)
    out = resolve_drill_output(d)
    assert out == (5, 4)


def test_drill_east():
    d = drill(5, 5, Direction.EAST)
    out = resolve_drill_output(d)
    assert out == (7, 5)


def test_drill_west():
    d = drill(5, 5, Direction.WEST)
    out = resolve_drill_output(d)
    assert out == (4, 5)


def test_electric_drill_output():
    d = drill(5, 5, Direction.SOUTH, kind="electric-mining-drill")
    out = resolve_drill_output(d)
    # 3×3 footprint (5,5)-(7,7), output 1 below
    assert out == (5, 8)
