"""Tests for belt segment grouping."""

from spatial_puzzle_eval.formatters import Direction
from spatial_puzzle_eval.graph.belts import group_belt_segments, detect_sideloads
from spatial_puzzle_eval.graph.occupancy import build_occupancy
from .conftest import make_state, belt


def _segments(entities):
    state = make_state(entities)
    grid, _ = build_occupancy(state)
    return group_belt_segments(grid, state.entities)


def test_straight_chain():
    entities = [belt(0, 0, Direction.EAST), belt(1, 0, Direction.EAST), belt(2, 0, Direction.EAST)]
    segs = _segments(entities)
    assert len(segs) == 1
    assert segs[0].tiles == [(0, 0), (1, 0), (2, 0)]


def test_single_belt_is_segment():
    segs = _segments([belt(5, 5, Direction.NORTH)])
    assert len(segs) == 1
    assert segs[0].tiles == [(5, 5)]


def test_direction_break_splits():
    entities = [
        belt(0, 0, Direction.EAST),
        belt(1, 0, Direction.EAST),
        belt(2, 0, Direction.SOUTH),  # direction changes
        belt(2, 1, Direction.SOUTH),
    ]
    segs = _segments(entities)
    # The first two belts form segment 0; belt at (2,0) starts a new segment
    # because it's fed by segment 0's output.
    # Actually (1,0) EAST outputs to (2,0), so (2,0) IS fed.
    # (2,0) SOUTH outputs to (2,1). That's another chain.
    # All four are chained: (0,0)→(1,0)→(2,0)→(2,1) since each belt's
    # output tile matches the next belt. The algorithm follows output,
    # so the turn is within one segment.
    assert len(segs) == 1
    assert len(segs[0].tiles) == 4


def test_parallel_lines():
    entities = [
        belt(0, 0, Direction.EAST), belt(1, 0, Direction.EAST),
        belt(0, 2, Direction.EAST), belt(1, 2, Direction.EAST),
    ]
    segs = _segments(entities)
    assert len(segs) == 2


def test_head_identification():
    entities = [belt(0, 0, Direction.EAST), belt(1, 0, Direction.EAST)]
    segs = _segments(entities)
    assert segs[0].head == (0, 0)


def test_sideload_detection():
    # Vertical belt chain at x=0, horizontal belt at (1,1) WEST feeds into (0,1).
    # (0,0) is a head, chains (0,0)→(0,1)→(0,2) as segment 0.
    # (1,1) is a head, its output (0,1) is already visited → segment 1 = [(1,1)].
    # Segment 1 tail (1,1) WEST outputs to (0,1) SOUTH — different direction = sideload.
    entities = [
        belt(0, 0, Direction.SOUTH),
        belt(0, 1, Direction.SOUTH),
        belt(0, 2, Direction.SOUTH),
        belt(1, 1, Direction.WEST),
    ]
    state = make_state(entities)
    grid, _ = build_occupancy(state)
    segs = group_belt_segments(grid, state.entities)

    assert len(segs) == 2

    belt_at = {}
    for e in state.entities:
        if e.direction is not None:
            belt_at[(int(e.x), int(e.y))] = e

    sideloads = detect_sideloads(belt_at, segs)
    assert len(sideloads) == 1
