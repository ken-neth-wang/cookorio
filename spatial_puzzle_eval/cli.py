#!/usr/bin/env python
"""CLI for running spatial representation evaluation.

Usage:
    # Generate and view puzzles (no LLM needed)
    uv run python -m spatial_puzzle_eval.cli view

    # Run eval with LLM (requires model config)
    uv run python -m spatial_puzzle_eval.cli run --model zai-glm-4.7

    # Start web server to view puzzles
    uv run python -m spatial_puzzle_eval.server

    # Analyze existing results
    uv run python -m spatial_puzzle_eval.cli analyze --results results.json
"""

import argparse
import asyncio
import json
import sys
import time
from pathlib import Path
from typing import Optional

from .formatters import ALL_FORMATTERS
from .puzzles import PuzzleGenerator, PuzzleCategory, ALL_PUZZLE_TEMPLATES
from .runner import SpatialEvalRunner
from .visualize import (
    print_puzzle, print_result, save_puzzle_html, render_human_map
)


def cmd_view(args):
    """Generate and view puzzles without running LLM."""
    print("Generating puzzles...")
    
    generator = PuzzleGenerator(seed=args.seed)
    
    if args.category:
        categories = [PuzzleCategory(c) for c in args.category]
        puzzles = generator.generate_balanced_set(
            count_per_category=args.count,
            categories=categories,
        )
    else:
        puzzles = generator.generate_balanced_set(count_per_category=args.count)
    
    print(f"\nGenerated {len(puzzles)} puzzles\n")
    
    # View specific puzzle
    if args.puzzle_id:
        puzzle = next((p for p in puzzles if p.id == args.puzzle_id), None)
        if puzzle:
            print_puzzle(puzzle)
        else:
            print(f"Puzzle {args.puzzle_id} not found")
        return
    
    # Show all puzzles
    if args.verbose:
        for puzzle in puzzles:
            print_puzzle(puzzle)
    else:
        # Summary
        print(f"{'ID':<30} {'Category':<15} {'Difficulty':<10} {'Entities'}")
        print("-" * 70)
        for p in puzzles:
            print(f"{p.id:<30} {p.category.value:<15} {p.difficulty.value:<10} {len(p.initial_state.entities)}")
    
    # Generate HTML viewer
    output_path = Path(args.output_dir) / "puzzles_viewer.html"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    save_puzzle_html(puzzles, str(output_path))
    
    # Show representations
    if args.show_formats:
        puzzle = puzzles[0]
        print(f"\n{'='*70}")
        print(f"REPRESENTATION COMPARISON for {puzzle.id}")
        print(f"{'='*70}")
        
        for rep_name in args.representations:
            formatter = ALL_FORMATTERS.get(rep_name)
            if formatter:
                print(f"\n--- {rep_name} ---")
                print(formatter(puzzle.initial_state))
    
    print(f"\nHTML viewer: file://{output_path.absolute()}")


def cmd_run(args):
    """Run evaluation with LLM."""
    from .llm import get_llm_caller
    
    print(f"Running spatial eval with model: {args.model}")
    
    # Generate puzzles
    generator = PuzzleGenerator(seed=args.seed)
    
    # Handle puzzle ID filter (can be comma-separated or repeated)
    if args.puzzle_id:
        # Generate the full balanced set, then filter by ID(s)
        all_puzzles = generator.generate_balanced_set(count_per_category=args.count)
        puzzle_ids = set()
        for pid in args.puzzle_id:
            for p in pid.split(","):
                puzzle_ids.add(p.strip())
        puzzles = [p for p in all_puzzles if p.id in puzzle_ids]
        if not puzzles:
            available = [p.id for p in all_puzzles]
            print(f"No puzzles matched IDs: {puzzle_ids}")
            print(f"Available: {available}")
            return
        print(f"Running {len(puzzles)} puzzle(s): {[p.id for p in puzzles]}")
    elif args.category:
        categories = [PuzzleCategory(c) for c in args.category]
        puzzles = generator.generate_balanced_set(
            count_per_category=args.count,
            categories=categories,
        )
    else:
        puzzles = generator.generate_balanced_set(count_per_category=args.count)
    
    print(f"Generated {len(puzzles)} puzzles")
    print(f"Testing representations: {args.representations}")
    print(f"Total runs: {len(puzzles) * len(args.representations)}")
    
    # Create LLM caller using standalone adapter
    llm_call = get_llm_caller(args.model, timeout=args.timeout)
    
    # Run eval
    runner = SpatialEvalRunner(
        llm_call=llm_call,
        output_dir=args.output_dir,
    )
    
    async def run_async():
        results = await runner.run_eval(
            puzzles=puzzles,
            representations=args.representations,
            verbose=args.verbose,
            parallel=args.parallel,
        )
        
        # Save results
        runner.save_results(results, filename=args.output_file)
        
        # Analyze
        analysis = runner.analyze_results(results)
        runner.print_summary(analysis)
        
        # Save analysis
        analysis_path = Path(args.output_dir) / "analysis.json"
        with open(analysis_path, "w") as f:
            json.dump(analysis, f, indent=2)
        print(f"Analysis saved to {analysis_path}")
        
        # Show individual results if verbose
        if args.verbose:
            for rep, rep_results in results.items():
                for result, puzzle in zip(rep_results, puzzles):
                    if not result.success or args.show_all:
                        print_result(result, puzzle)
    
    asyncio.run(run_async())


def cmd_analyze(args):
    """Analyze existing results."""
    results_path = Path(args.results_file)
    if not results_path.exists():
        print(f"Results file not found: {results_path}")
        return
    
    with open(results_path) as f:
        data = json.load(f)
    
    # Convert to PuzzleResult objects
    from .puzzles import PuzzleResult
    
    results = {}
    for rep, rep_data in data.items():
        results[rep] = [PuzzleResult(**r) for r in rep_data]
    
    runner = SpatialEvalRunner()
    analysis = runner.analyze_results(results)
    runner.print_summary(analysis)
    
    # Per-category breakdown
    if args.by_category:
        print("\nBreakdown by category:")
        # This would need category info from puzzle IDs
        # Simplified version here
        for rep, rep_results in results.items():
            print(f"\n{rep}:")
            categories = {}
            for r in rep_results:
                cat = r.puzzle_id.split("_")[0]
                categories.setdefault(cat, {"success": 0, "total": 0})
                categories[cat]["total"] += 1
                if r.success:
                    categories[cat]["success"] += 1
            
            for cat, stats in sorted(categories.items()):
                rate = stats["success"] / stats["total"] * 100 if stats["total"] > 0 else 0
                print(f"  {cat}: {stats['success']}/{stats['total']} ({rate:.0f}%)")


def cmd_compare(args):
    """Compare two representation formats side by side."""
    print("Generating comparison...")
    
    generator = PuzzleGenerator(seed=args.seed)
    puzzles = generator.generate_balanced_set(count_per_category=1)
    
    puzzle = puzzles[0]
    
    print(f"Puzzle: {puzzle.id}")
    print(f"Task: {puzzle.task}")
    print()
    
    for rep in args.representations:
        formatter = ALL_FORMATTERS.get(rep)
        if formatter:
            print("=" * 70)
            print(f"REPRESENTATION: {rep}")
            print("=" * 70)
            print(formatter(puzzle.initial_state))
            print()


def main():
    parser = argparse.ArgumentParser(
        description="Spatial representation evaluation CLI"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # View command
    view_parser = subparsers.add_parser("view", help="View puzzles without LLM")
    view_parser.add_argument("--count", type=int, default=3, help="Puzzles per category")
    view_parser.add_argument("--category", nargs="+", help="Filter categories")
    view_parser.add_argument("--seed", type=int, default=42, help="Random seed")
    view_parser.add_argument("--verbose", "-v", action="store_true", help="Show all puzzles")
    view_parser.add_argument("--puzzle-id", help="Show specific puzzle")
    view_parser.add_argument("--show-formats", action="store_true", help="Show all formats")
    view_parser.add_argument("--representations", nargs="+", 
        default=list(ALL_FORMATTERS.keys()),
        help="Representations to show")
    view_parser.add_argument("--output-dir", default=".spatial_eval")
    
    # Run command
    run_parser = subparsers.add_parser("run", help="Run eval with LLM")
    run_parser.add_argument("--model", required=True, help="Model to use (e.g., zai-glm-4.7, openai-gpt-4o)")
    run_parser.add_argument("--count", type=int, default=2, help="Puzzles per category")
    run_parser.add_argument("--category", nargs="+", help="Filter categories")
    run_parser.add_argument("--puzzle-id", nargs="+", help="Run specific puzzle(s) by ID (e.g., reading_000 io_001). Comma-separated also works.")
    run_parser.add_argument("--seed", type=int, default=42, help="Random seed")
    run_parser.add_argument("--representations", nargs="+",
        default=["list", "bounding_box", "row_based", "hybrid"],
        help="Representations to test")
    run_parser.add_argument("--output-dir", default=".spatial_eval")
    run_parser.add_argument("--output-file", default="results.json")
    run_parser.add_argument("--parallel", "-p", type=int, default=0,
        help="Max concurrent LLM calls (0=sequential, try 4-8 for speed)")
    run_parser.add_argument("--timeout", type=float, default=300.0, help="LLM call timeout in seconds")
    run_parser.add_argument("--verbose", "-v", action="store_true")
    run_parser.add_argument("--show-all", action="store_true", help="Show all results, not just failures")
    
    # Analyze command
    analyze_parser = subparsers.add_parser("analyze", help="Analyze existing results")
    analyze_parser.add_argument("--results-file", default=".spatial_eval/results.json")
    analyze_parser.add_argument("--by-category", action="store_true")
    
    # Compare command
    compare_parser = subparsers.add_parser("compare", help="Compare representations")
    compare_parser.add_argument("--seed", type=int, default=42)
    compare_parser.add_argument("--representations", nargs="+",
        default=["list", "bounding_box", "row_based", "ascii_symbol"],
        help="Representations to compare")
    
    args = parser.parse_args()
    
    if args.command == "view":
        cmd_view(args)
    elif args.command == "run":
        cmd_run(args)
    elif args.command == "analyze":
        cmd_analyze(args)
    elif args.command == "compare":
        cmd_compare(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
