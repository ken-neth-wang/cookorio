"""Puzzle definitions and generator."""

from .base import Puzzle, PuzzleResult
from .generator import PuzzleGenerator
from .categories import (
    PuzzleCategory,
    READING_PUZZLES,
    ADJACENCY_PUZZLES,
    PATH_PUZZLES,
    LAYOUT_PUZZLES,
    DEBUGGING_PUZZLES,
    PATTERN_PUZZLES,
    MULTISTEP_PUZZLES,
    IO_PUZZLES,
    ALL_PUZZLE_TEMPLATES,
)
from .graph_puzzles import GRAPH_PUZZLES

__all__ = [
    "Puzzle",
    "PuzzleResult",
    "PuzzleGenerator",
    "PuzzleCategory",
    "READING_PUZZLES",
    "ADJACENCY_PUZZLES",
    "PATH_PUZZLES",
    "LAYOUT_PUZZLES",
    "DEBUGGING_PUZZLES",
    "PATTERN_PUZZLES",
    "MULTISTEP_PUZZLES",
    "IO_PUZZLES",
    "ALL_PUZZLE_TEMPLATES",
    "GRAPH_PUZZLES",
]
