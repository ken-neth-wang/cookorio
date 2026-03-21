"""Tests for occupancy grid construction."""

from spatial_puzzle_eval.graph.occupancy import build_occupancy
from .conftest import make_state, belt, furnace, chest, Direction


def test_empty_grid():
    state = make_state([])
    grid, collisions = build_occupancy(state)
    assert grid == {}
    assert collisions == []


def test_single_1x1_entity():
    state = make_state([belt(3, 4, Direction.EAST)])
    grid, collisions = build_occupancy(state)
    assert (3, 4) in grid
    assert grid[(3, 4)].name == "transport-belt"
    assert collisions == []


def test_2x2_entity_occupies_four_tiles():
    state = make_state([furnace(5, 5)])
    grid, collisions = build_occupancy(state)
    assert (5, 5) in grid
    assert (6, 5) in grid
    assert (5, 6) in grid
    assert (6, 6) in grid
    assert len(grid) == 4
    assert collisions == []


def test_collision_detected():
    b = belt(5, 5, Direction.EAST)
    c = chest(5, 5)
    state = make_state([b, c])
    grid, collisions = build_occupancy(state)
    assert len(collisions) == 1
    tile, entities = collisions[0]
    assert tile == (5, 5)
    assert len(entities) == 2


def test_no_collision_adjacent():
    state = make_state([chest(3, 3), chest(4, 3)])
    grid, collisions = build_occupancy(state)
    assert len(grid) == 2
    assert collisions == []
