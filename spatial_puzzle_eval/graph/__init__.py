"""Graph-based factory validator.

Builds a directed graph of item flow from a GameState and validates
connectivity — "would this factory actually work?"
"""

from .graph import build_graph
from .validation import validate_flow, make_graph_validator
from .types import FactoryGraph, NodeId, BeltSegment, GraphEdge

__all__ = [
    "build_graph",
    "validate_flow",
    "make_graph_validator",
    "FactoryGraph",
    "NodeId",
    "BeltSegment",
    "GraphEdge",
]
