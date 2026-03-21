"""Migration verification tests.

Run these tests to verify the standalone package works correctly after
being extracted from factorio-learning-environment.

Usage:
    cd spatial-puzzle-eval
    pytest tests/test_migration.py -v
"""

import pytest
import sys
from pathlib import Path


class TestPackageStructure:
    """Verify the package has all required files."""

    def test_package_dir_exists(self):
        """Package directory exists."""
        pkg_dir = Path(__file__).parent.parent / "spatial_puzzle_eval"
        assert pkg_dir.exists(), f"Package directory not found: {pkg_dir}"
        assert pkg_dir.is_dir()

    def test_required_files_exist(self):
        """All required Python files exist."""
        pkg_dir = Path(__file__).parent.parent / "spatial_puzzle_eval"
        required = [
            "__init__.py",
            "__main__.py",
            "cli.py",
            "server.py",
            "runner.py",
            "formatters.py",
            "visualize.py",
            "llm.py",
            "puzzles/__init__.py",
            "puzzles/base.py",
            "puzzles/categories.py",
            "puzzles/generator.py",
        ]
        for f in required:
            path = pkg_dir / f
            assert path.exists(), f"Required file missing: {f}"

    def test_no_fle_imports(self):
        """No files import from fle.* (the old package path)."""
        pkg_dir = Path(__file__).parent.parent / "spatial_puzzle_eval"
        for py_file in pkg_dir.rglob("*.py"):
            content = py_file.read_text()
            # Check for old imports (but allow mentions in comments/strings)
            for line in content.split("\n"):
                # Skip comments
                line_stripped = line.strip()
                if line_stripped.startswith("#"):
                    continue
                # Check for actual imports
                if "from fle." in line and "import" in line:
                    pytest.fail(f"Found old import in {py_file}: {line}")
                if "import fle." in line:
                    pytest.fail(f"Found old import in {py_file}: {line}")


class TestImports:
    """Verify all imports work."""

    def test_import_main_package(self):
        """Can import the main package."""
        import spatial_puzzle_eval
        assert hasattr(spatial_puzzle_eval, "Puzzle")
        assert hasattr(spatial_puzzle_eval, "PuzzleGenerator")
        assert hasattr(spatial_puzzle_eval, "ALL_FORMATTERS")

    def test_import_formatters(self):
        """Can import formatters."""
        from spatial_puzzle_eval.formatters import (
            GameState, Entity, Direction,
            ALL_FORMATTERS, format_list, format_bounding_box,
        )
        assert len(ALL_FORMATTERS) > 0

    def test_import_puzzles(self):
        """Can import puzzle components."""
        from spatial_puzzle_eval.puzzles import (
            Puzzle, PuzzleResult, PuzzleGenerator,
            PuzzleCategory, ALL_PUZZLE_TEMPLATES,
        )
        assert len(ALL_PUZZLE_TEMPLATES) > 0

    def test_import_runner(self):
        """Can import the runner."""
        from spatial_puzzle_eval.runner import SpatialEvalRunner
        assert SpatialEvalRunner is not None

    def test_import_cli(self):
        """Can import the CLI."""
        from spatial_puzzle_eval.cli import main
        assert callable(main)

    def test_import_server(self):
        """Can import the server."""
        from spatial_puzzle_eval.server import PuzzleServer
        assert PuzzleServer is not None

    def test_import_llm(self):
        """Can import the LLM module."""
        from spatial_puzzle_eval.llm import call_llm, get_llm_caller
        assert callable(call_llm)
        assert callable(get_llm_caller)


class TestPuzzleGeneration:
    """Verify puzzle generation works."""

    def test_generate_puzzles(self):
        """Can generate puzzles."""
        from spatial_puzzle_eval.puzzles import PuzzleGenerator
        
        generator = PuzzleGenerator(seed=42)
        puzzles = generator.generate_balanced_set(count_per_category=2)
        
        assert len(puzzles) > 0
        assert all(p.id for p in puzzles)
        assert all(p.task for p in puzzles)

    def test_puzzle_categories(self):
        """Puzzles have valid categories."""
        from spatial_puzzle_eval.puzzles import PuzzleGenerator, PuzzleCategory
        
        generator = PuzzleGenerator(seed=42)
        puzzles = generator.generate_balanced_set(count_per_category=1)
        
        for p in puzzles:
            assert isinstance(p.category, PuzzleCategory)

    def test_puzzle_state(self):
        """Puzzles have valid initial states."""
        from spatial_puzzle_eval.puzzles import PuzzleGenerator
        
        generator = PuzzleGenerator(seed=42)
        puzzles = generator.generate_balanced_set(count_per_category=1)
        
        for p in puzzles:
            assert p.initial_state is not None
            assert p.initial_state.width > 0
            assert p.initial_state.height > 0


class TestFormatters:
    """Verify formatters work."""

    def test_list_formatter(self):
        """List formatter produces output."""
        from spatial_puzzle_eval.formatters import format_list, GameState, Entity
        
        state = GameState(
            width=10, height=10,
            entities=[Entity(name="iron-chest", x=5, y=5)]
        )
        output = format_list(state)
        assert "iron-chest" in output
        assert "5" in output

    def test_all_formatters_work(self):
        """All formatters produce output without errors."""
        from spatial_puzzle_eval.formatters import (
            ALL_FORMATTERS, GameState, Entity, Direction
        )
        
        state = GameState(
            width=10, height=10,
            entities=[
                Entity(name="burner-mining-drill", x=2, y=2, width=2, height=2, direction=Direction.SOUTH),
                Entity(name="transport-belt", x=5, y=5, direction=Direction.EAST),
            ]
        )
        
        for name, formatter in ALL_FORMATTERS.items():
            output = formatter(state)
            assert isinstance(output, str), f"Formatter {name} did not return string"
            assert len(output) > 0, f"Formatter {name} returned empty string"


class TestRunner:
    """Verify runner works (without LLM)."""

    def test_runner_creation(self):
        """Can create a runner."""
        from spatial_puzzle_eval.runner import SpatialEvalRunner
        
        runner = SpatialEvalRunner()
        assert runner is not None

    def test_format_puzzle(self):
        """Runner can format puzzles."""
        from spatial_puzzle_eval.runner import SpatialEvalRunner
        from spatial_puzzle_eval.puzzles import PuzzleGenerator
        
        runner = SpatialEvalRunner()
        generator = PuzzleGenerator(seed=42)
        puzzles = generator.generate_balanced_set(count_per_category=1)
        
        for p in puzzles:
            formatted = runner.format_puzzle(p, "list")
            assert p.task in formatted
            assert "Instructions" in formatted


class TestVisualization:
    """Verify visualization works."""

    def test_render_human_map(self):
        """Can render human-readable map."""
        from spatial_puzzle_eval.visualize import render_human_map
        from spatial_puzzle_eval.formatters import GameState, Entity, Direction
        
        state = GameState(
            width=10, height=10,
            entities=[
                Entity(name="burner-mining-drill", x=2, y=2, width=2, height=2, direction=Direction.SOUTH),
            ]
        )
        
        output = render_human_map(state)
        assert isinstance(output, str)
        assert "burner-mining-drill" in output


class TestSerialization:
    """Verify puzzle/result serialization works."""

    def test_puzzle_to_dict(self):
        """Puzzles can be serialized."""
        from spatial_puzzle_eval.puzzles import PuzzleGenerator
        
        generator = PuzzleGenerator(seed=42)
        puzzles = generator.generate_balanced_set(count_per_category=1)
        
        for p in puzzles:
            d = p.to_dict()
            assert isinstance(d, dict)
            assert d["id"] == p.id
            assert d["category"] == p.category.value

    def test_result_to_dict(self):
        """Results can be serialized."""
        from spatial_puzzle_eval.puzzles import PuzzleResult
        from spatial_puzzle_eval.formatters import GameState
        
        result = PuzzleResult(
            puzzle_id="test_001",
            representation="list",
            success=True,
            iterations=2,
            tokens_used=100,
            time_seconds=1.5,
        )
        
        d = result.to_dict()
        assert isinstance(d, dict)
        assert d["puzzle_id"] == "test_001"
        assert d["success"] is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
