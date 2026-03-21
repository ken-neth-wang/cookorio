"""Spatial representation evaluation suite.

Tests different ways of representing Factorio game state to LLMs.
"""

from .formatters import (
    format_list,
    format_ascii_symbol,
    format_inline_name_grid,
    format_row_based,
    format_bounding_box,
    format_hybrid,
    format_chunked,
    format_coordinate_only,
    ALL_FORMATTERS,
)
from .puzzles import Puzzle, PuzzleResult, PuzzleGenerator
from .runner import SpatialEvalRunner

__all__ = [
    "format_list",
    "format_ascii_symbol", 
    "format_inline_name_grid",
    "format_row_based",
    "format_bounding_box",
    "format_hybrid",
    "format_chunked",
    "format_coordinate_only",
    "ALL_FORMATTERS",
    "Puzzle",
    "PuzzleResult",
    "PuzzleGenerator",
    "SpatialEvalRunner",
]
