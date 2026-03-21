"""Puzzle generator for creating puzzle instances."""

import random
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

from .base import (
    Puzzle, PuzzleTemplate, PuzzleCategory, PuzzleDifficulty
)
from .categories import ALL_PUZZLE_TEMPLATES


@dataclass
class GeneratorConfig:
    """Configuration for puzzle generation."""
    seed: Optional[int] = None
    categories: Optional[List[PuzzleCategory]] = None
    difficulties: Optional[List[PuzzleDifficulty]] = None
    count_per_category: int = 5
    map_sizes: List[tuple] = None
    
    def __post_init__(self):
        if self.map_sizes is None:
            self.map_sizes = [(20, 20), (30, 30), (50, 50)]


class PuzzleGenerator:
    """Generates puzzle instances from templates."""
    
    def __init__(self, templates: List[PuzzleTemplate] = None, seed: Optional[int] = None):
        self.templates = templates or list(ALL_PUZZLE_TEMPLATES)
        self.seed = seed
        if seed is not None:
            random.seed(seed)
    
    def get_templates_by_category(
        self, 
        category: PuzzleCategory
    ) -> List[PuzzleTemplate]:
        """Get all templates for a category."""
        return [t for t in self.templates if t.category == category]
    
    def get_templates_by_difficulty(
        self,
        difficulty: PuzzleDifficulty
    ) -> List[PuzzleTemplate]:
        """Get all templates for a difficulty level."""
        return [t for t in self.templates if t.difficulty == difficulty]
    
    def generate_config(self, template: PuzzleTemplate, base_config: dict = None) -> dict:
        """Generate random config for a template."""
        config = base_config or {}
        
        # Add common config
        if "width" not in config:
            config["width"] = random.choice([20, 30])
        if "height" not in config:
            config["height"] = config["width"]
        
        # Category-specific defaults are handled by the generators themselves
        
        return config
    
    def generate_puzzle(
        self,
        template: PuzzleTemplate,
        instance_id: str,
        config: dict = None,
    ) -> Puzzle:
        """Generate a single puzzle instance."""
        config = self.generate_config(template, config)
        return template.create_puzzle(instance_id, config)
    
    def generate_batch(
        self,
        count: int = 10,
        categories: List[PuzzleCategory] = None,
        difficulties: List[PuzzleDifficulty] = None,
        prefix: str = "puzzle",
    ) -> List[Puzzle]:
        """Generate a batch of puzzles."""
        puzzles = []
        
        # Filter templates
        templates = self.templates
        if categories:
            templates = [t for t in templates if t.category in categories]
        if difficulties:
            templates = [t for t in templates if t.difficulty in difficulties]
        
        if not templates:
            return puzzles
        
        for i in range(count):
            template = random.choice(templates)
            instance_id = f"{prefix}_{i:03d}"
            puzzle = self.generate_puzzle(template, instance_id)
            puzzles.append(puzzle)
        
        return puzzles
    
    def generate_balanced_set(
        self,
        count_per_category: int = 5,
        categories: List[PuzzleCategory] = None,
    ) -> List[Puzzle]:
        """Generate a balanced set with equal representation per category."""
        categories = categories or list(PuzzleCategory)
        puzzles = []
        
        for category in categories:
            templates = self.get_templates_by_category(category)
            if not templates:
                continue
            
            for i in range(count_per_category):
                template = random.choice(templates)
                instance_id = f"{category.value}_{i:03d}"
                puzzle = self.generate_puzzle(template, instance_id)
                puzzles.append(puzzle)
        
        return puzzles
    
    def generate_curriculum(self) -> List[Puzzle]:
        """Generate a curriculum from easy to hard."""
        puzzles = []
        
        for difficulty in [
            PuzzleDifficulty.TRIVIAL,
            PuzzleDifficulty.EASY,
            PuzzleDifficulty.MEDIUM,
            PuzzleDifficulty.HARD,
            PuzzleDifficulty.EXPERT,
        ]:
            templates = self.get_templates_by_difficulty(difficulty)
            for i, template in enumerate(templates):
                instance_id = f"curriculum_{difficulty.value}_{i:02d}"
                puzzle = self.generate_puzzle(template, instance_id)
                puzzles.append(puzzle)
        
        return puzzles


def generate_eval_set(seed: int = 42) -> List[Puzzle]:
    """Generate the standard evaluation set."""
    generator = PuzzleGenerator(seed=seed)
    return generator.generate_balanced_set(count_per_category=5)


if __name__ == "__main__":
    # Demo: generate and print some puzzles
    generator = PuzzleGenerator(seed=42)
    puzzles = generator.generate_balanced_set(count_per_category=2)
    
    for puzzle in puzzles:
        print(f"\n{'='*60}")
        print(f"Puzzle: {puzzle.id}")
        print(f"Category: {puzzle.category.value}")
        print(f"Difficulty: {puzzle.difficulty.value}")
        print(f"Task: {puzzle.task}")
        print(f"\nInitial state has {len(puzzle.initial_state.entities)} entities")
