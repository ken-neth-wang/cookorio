"""Base puzzle classes."""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Callable
from enum import Enum

from ..formatters import GameState, Entity, Direction


class PuzzleCategory(Enum):
    READING = "reading"
    ADJACENCY = "adjacency"
    PATH = "path"
    LAYOUT = "layout"
    DEBUGGING = "debugging"
    PATTERN = "pattern"
    MULTISTEP = "multistep"
    IO = "io"  # Input/Output mechanics (drill output, furnace I/O, inserter reach)
    UNDERGROUND = "underground"  # Underground belt distance & routing
    POWER = "power"             # Power pole coverage & wire reach
    BELT_LANE = "belt_lane"     # Inserter lane logic on belts
    SMELTING = "smelting"       # Smelting array layout
    # NEW HARDER CATEGORIES
    PRODUCTION_CHAIN = "production_chain"  # Multi-step: ore → plate → component → science
    BALANCER = "balancer"        # Belt balancing logic (1->2, 2->2, 4->4)
    BOTTLENECK = "bottleneck"    # Find and fix throughput issues
    MULTI_ZONE = "multi_zone"    # Coordinate between multiple areas
    CIRCUIT = "circuit"          # Circuit network logic (wires, conditions)
    FLUID = "fluid"              # Pipe networks, fluid processing


class PuzzleDifficulty(Enum):
    TRIVIAL = 1
    EASY = 2
    MEDIUM = 3
    HARD = 4
    EXPERT = 5


@dataclass
class Puzzle:
    """A puzzle for testing spatial representation."""
    id: str
    category: PuzzleCategory
    difficulty: PuzzleDifficulty
    task: str  # Natural language instruction for the agent
    
    # Initial state
    initial_state: GameState
    
    # Validation
    validator: Callable[[GameState], bool]  # Check if solved
    validator_description: str  # Human-readable success criteria
    
    # Constraints
    max_iterations: int = 10
    time_limit_seconds: int = 60
    
    # Metadata
    expected_answer: Optional[str] = None  # For reading puzzles
    hints: List[str] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        """Serialize puzzle for logging."""
        return {
            "id": self.id,
            "category": self.category.value,
            "difficulty": self.difficulty.value,
            "task": self.task,
            "validator_description": self.validator_description,
            "max_iterations": self.max_iterations,
            "time_limit_seconds": self.time_limit_seconds,
            "expected_answer": self.expected_answer,
            "initial_state": {
                "width": self.initial_state.width,
                "height": self.initial_state.height,
                "entities": [
                    {
                        "name": e.name,
                        "x": e.x,
                        "y": e.y,
                        "width": e.width,
                        "height": e.height,
                        "direction": e.direction.value if e.direction else None,
                    }
                    for e in self.initial_state.entities
                ],
            },
        }


@dataclass
class PuzzleResult:
    """Result of running a puzzle."""
    puzzle_id: str
    representation: str
    
    # Outcome
    success: bool
    iterations: int
    tokens_used: int
    time_seconds: float
    
    # Error analysis
    error_type: Optional[str] = None  # "spatial", "syntax", "logic", "timeout"
    error_message: Optional[str] = None
    
    # Trace
    agent_responses: List[str] = field(default_factory=list)
    agent_reasoning: List[str] = field(default_factory=list)
    actions_taken: List[dict] = field(default_factory=list)
    final_state: Optional[GameState] = None

    def to_dict(self) -> dict:
        """Serialize result for logging."""
        def _serialize_state(state):
            if state is None:
                return None
            return {
                "width": state.width,
                "height": state.height,
                "entities": [
                    {
                        "name": e.name,
                        "x": e.x,
                        "y": e.y,
                        "width": e.width,
                        "height": e.height,
                        "direction": e.direction.value if e.direction else None,
                    }
                    for e in state.entities
                ],
            }

        return {
            "puzzle_id": self.puzzle_id,
            "representation": self.representation,
            "success": self.success,
            "iterations": self.iterations,
            "tokens_used": self.tokens_used,
            "time_seconds": self.time_seconds,
            "error_type": self.error_type,
            "error_message": self.error_message,
            "agent_responses": self.agent_responses,
            "agent_reasoning": self.agent_reasoning,
            "actions_taken": self.actions_taken,
            "final_state": _serialize_state(self.final_state),
        }


@dataclass
class PuzzleTemplate:
    """Template for generating puzzle instances."""
    category: PuzzleCategory
    difficulty: PuzzleDifficulty
    task_template: str  # May include {placeholders}
    
    # State generator - returns (GameState, populated_config)
    generate_state: Callable[[dict], tuple]  # Returns (state, config_with_values)
    
    # Validator generator  
    generate_validator: Callable[[GameState, dict], Callable[[GameState], bool]]
    validator_description: str
    
    # Config ranges for randomization
    config_schema: Dict[str, Any] = field(default_factory=dict)
    
    def create_puzzle(self, instance_id: str, base_config: dict = None) -> Puzzle:
        """Create a puzzle instance from this template."""
        config = base_config or {}
        
        # Generate state - generator returns (state, full_config)
        result = self.generate_state(config)
        if isinstance(result, tuple):
            state, full_config = result
        else:
            # Backward compatibility: generator just returns state
            state = result
            full_config = config
        
        # Format task with full config
        try:
            task = self.task_template.format(**full_config)
        except KeyError as e:
            # If placeholder missing, use template as-is
            task = self.task_template
        
        validator = self.generate_validator(state, full_config)
        
        return Puzzle(
            id=instance_id,
            category=self.category,
            difficulty=self.difficulty,
            task=task,
            initial_state=state,
            validator=validator,
            validator_description=self.validator_description,
            max_iterations=full_config.get("max_iterations", 10),
            time_limit_seconds=full_config.get("time_limit_seconds", 60),
            expected_answer=full_config.get("expected_answer"),
        )
