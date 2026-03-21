"""Shared fixtures for graph tests."""

import pytest
from spatial_puzzle_eval.formatters import Direction, Entity, GameState


def make_state(entities, width=20, height=20):
    """Create a GameState with the given entities on a 20×20 grid."""
    return GameState(width=width, height=height, entities=entities)


def belt(x, y, d):
    """Shorthand for a transport-belt entity."""
    return Entity(name="transport-belt", x=x, y=y, direction=d)


def inserter(x, y, d):
    """Shorthand for an inserter entity."""
    return Entity(name="inserter", x=x, y=y, direction=d)


def drill(x, y, d, kind="burner-mining-drill"):
    """Shorthand for a mining drill (2×2 burner by default)."""
    size = 2 if "burner" in kind else 3
    return Entity(name=kind, x=x, y=y, width=size, height=size, direction=d)


def furnace(x, y):
    """Shorthand for a stone furnace (2×2, no direction)."""
    return Entity(name="stone-furnace", x=x, y=y, width=2, height=2)


def chest(x, y):
    """Shorthand for an iron chest (1×1)."""
    return Entity(name="iron-chest", x=x, y=y)
