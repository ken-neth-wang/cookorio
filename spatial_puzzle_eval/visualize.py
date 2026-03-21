"""Visualize puzzles for human debugging.

Shows puzzles in human-readable format before and after solving.
"""

from pathlib import Path
from typing import List, Optional

from .formatters import (
    GameState, Entity, Direction, ENTITY_SYMBOLS, DIRECTION_SYMBOLS
)
from .puzzles import Puzzle, PuzzleResult, PuzzleGenerator


def render_human_map(state: GameState, width: int = 80) -> str:
    """Render a human-readable ASCII map with colors and legend."""
    grid = state.get_entity_grid()
    
    # Determine bounds
    if state.entities:
        all_x = [int(e.x) for e in state.entities] + [int(e.x + e.width - 1) for e in state.entities]
        all_y = [int(e.y) for e in state.entities] + [int(e.y + e.height - 1) for e in state.entities]
        min_x, max_x = max(0, min(all_x)), min(state.width - 1, max(all_x))
        min_y, max_y = max(0, min(all_y)), min(state.height - 1, max(all_y))
    else:
        min_x, max_x = 0, min(20, state.width - 1)
        min_y, max_y = 0, min(20, state.height - 1)
    
    # Add padding
    min_x = max(0, min_x - 2)
    min_y = max(0, min_y - 2)
    max_x = min(state.width - 1, max_x + 2)
    max_y = min(state.height - 1, max_y + 2)
    
    # Build symbol mapping
    used_symbols = {}
    
    lines = []
    
    # Title
    lines.append("┌" + "─" * (4 + (max_x - min_x + 1) * 3) + "┐")
    
    # Header with x coordinates
    header = "│    "
    for x in range(min_x, max_x + 1):
        header += f"{x:3}"
    lines.append(header + " │")
    
    # Separator
    lines.append("│    " + "─" * ((max_x - min_x + 1) * 3) + " │")
    
    # Grid rows
    for y in range(min_y, max_y + 1):
        row = f"│ {y:2} │"
        for x in range(min_x, max_x + 1):
            entities = grid.get((x, y), [])
            if entities:
                e = entities[0]
                if e.name == "transport-belt" and e.direction:
                    sym = DIRECTION_SYMBOLS.get(e.direction, ">")
                else:
                    sym = ENTITY_SYMBOLS.get(e.name, "?")
                used_symbols[e.name] = sym
                row += f" {sym}{sym}"
            else:
                row += "  ."
        lines.append(row + " │")
    
    # Footer
    lines.append("└" + "─" * (4 + (max_x - min_x + 1) * 3) + "┘")
    
    # Legend
    if used_symbols:
        lines.append("")
        lines.append("Legend:")
        for name, sym in sorted(used_symbols.items()):
            lines.append(f"  {sym}{sym} = {name}")
    
    # Entity list
    lines.append("")
    lines.append("Entities:")
    for e in sorted(state.entities, key=lambda e: (e.y, e.x)):
        dir_str = f" facing {e.direction.value}" if e.direction else ""
        bx1, by1, bx2, by2 = e.bounds
        if bx1 == bx2 and by1 == by2:
            pos = f"({bx1}, {by1})"
        else:
            pos = f"({bx1}, {by1}) to ({bx2}, {by2})"
        lines.append(f"  - {e.name}: {pos}{dir_str}")
    
    return "\n".join(lines)


def render_comparison(
    puzzle: Puzzle,
    initial_state: GameState,
    final_state: Optional[GameState] = None,
) -> str:
    """Render puzzle with before/after comparison."""
    lines = []
    
    # Header
    lines.append("=" * 70)
    lines.append(f"PUZZLE: {puzzle.id}")
    lines.append(f"Category: {puzzle.category.value}")
    lines.append(f"Difficulty: {puzzle.difficulty.value}")
    lines.append("=" * 70)
    lines.append("")
    
    # Task
    lines.append("TASK:")
    lines.append(f"  {puzzle.task}")
    lines.append("")
    
    # Initial state
    lines.append("-" * 70)
    lines.append("INITIAL STATE:")
    lines.append("-" * 70)
    lines.append(render_human_map(initial_state))
    
    # Final state (if provided)
    if final_state:
        lines.append("")
        lines.append("-" * 70)
        lines.append("FINAL STATE:")
        lines.append("-" * 70)
        lines.append(render_human_map(final_state))
        
        # Show what changed
        lines.append("")
        lines.append("CHANGES:")
        
        initial_entities = {(e.name, int(e.x), int(e.y)) for e in initial_state.entities}
        final_entities = {(e.name, int(e.x), int(e.y)) for e in final_state.entities}
        
        added = final_entities - initial_entities
        removed = initial_entities - final_entities
        
        if added:
            lines.append("  Added:")
            for name, x, y in sorted(added):
                lines.append(f"    + {name} at ({x}, {y})")
        
        if removed:
            lines.append("  Removed:")
            for name, x, y in sorted(removed):
                lines.append(f"    - {name} at ({x}, {y})")
        
        if not added and not removed:
            lines.append("  (no changes)")
    
    lines.append("")
    lines.append("=" * 70)
    
    return "\n".join(lines)


def render_result(result: PuzzleResult, puzzle: Puzzle) -> str:
    """Render a puzzle result with full details."""
    lines = []
    
    lines.append("=" * 70)
    lines.append(f"RESULT: {result.puzzle_id} with {result.representation}")
    lines.append("=" * 70)
    lines.append("")
    
    # Outcome
    status = "✅ SUCCESS" if result.success else "❌ FAILED"
    lines.append(f"Status: {status}")
    lines.append(f"Iterations: {result.iterations}")
    lines.append(f"Tokens used: {result.tokens_used}")
    lines.append(f"Time: {result.time_seconds:.2f}s")
    
    if result.error_type:
        lines.append(f"Error type: {result.error_type}")
        lines.append(f"Error message: {result.error_message}")
    
    lines.append("")
    
    # Actions taken
    if result.actions_taken:
        lines.append("-" * 70)
        lines.append("ACTIONS TAKEN:")
        lines.append("-" * 70)
        for i, action in enumerate(result.actions_taken, 1):
            status = "✓" if action["success"] else "✗"
            lines.append(f"  {i}. [{status}] {action['type']}: {action['result']}")
        lines.append("")
    
    # Initial vs Final state
    lines.append(render_comparison(
        puzzle,
        puzzle.initial_state,
        result.final_state,
    ))
    
    return "\n".join(lines)


def print_puzzle(puzzle: Puzzle):
    """Pretty print a puzzle for human viewing."""
    print(render_comparison(puzzle, puzzle.initial_state))


def print_result(result: PuzzleResult, puzzle: Puzzle):
    """Pretty print a result for human viewing."""
    print(render_result(result, puzzle))


def save_puzzle_html(
    puzzles: List[Puzzle],
    output_path: str = "puzzles_viewer.html",
):
    """Generate an HTML file to view all puzzles."""
    html_parts = [
        "<!DOCTYPE html>",
        "<html>",
        "<head>",
        "  <title>Spatial Puzzles Viewer</title>",
        "  <style>",
        "    body { font-family: monospace; margin: 20px; background: #1a1a1a; color: #ddd; }",
        "    .puzzle { border: 1px solid #444; margin: 20px 0; padding: 15px; background: #222; }",
        "    .puzzle h2 { color: #4a9eff; }",
        "    .task { background: #333; padding: 10px; margin: 10px 0; }",
        "    .state { white-space: pre; font-size: 12px; }",
        "    .legend { color: #888; }",
        "    .success { color: #4caf50; }",
        "    .fail { color: #f44336; }",
        "    .difficulty-1 { border-left: 4px solid #4caf50; }",
        "    .difficulty-2 { border-left: 4px solid #8bc34a; }",
        "    .difficulty-3 { border-left: 4px solid #ffeb3b; }",
        "    .difficulty-4 { border-left: 4px solid #ff9800; }",
        "    .difficulty-5 { border-left: 4px solid #f44336; }",
        "  </style>",
        "</head>",
        "<body>",
        "  <h1>Spatial Representation Puzzles</h1>",
    ]
    
    for puzzle in puzzles:
        diff_class = f"difficulty-{puzzle.difficulty.value}"
        html_parts.append(f'  <div class="puzzle {diff_class}">')
        html_parts.append(f'    <h2>{puzzle.id}</h2>')
        html_parts.append(f'    <p>Category: {puzzle.category.value} | Difficulty: {puzzle.difficulty.value}</p>')
        html_parts.append(f'    <div class="task"><strong>Task:</strong> {puzzle.task}</div>')
        html_parts.append(f'    <pre class="state">{render_human_map(puzzle.initial_state)}</pre>')
        html_parts.append('  </div>')
    
    html_parts.append("</body>")
    html_parts.append("</html>")
    
    with open(output_path, "w") as f:
        f.write("\n".join(html_parts))
    
    print(f"HTML viewer saved to {output_path}")


def demo():
    """Demo visualization."""
    print("Generating puzzles for visualization...")
    generator = PuzzleGenerator(seed=42)
    puzzles = generator.generate_balanced_set(count_per_category=1)
    
    print(f"\nGenerated {len(puzzles)} puzzles\n")
    
    # Show a few puzzles
    for puzzle in puzzles[:3]:
        print_puzzle(puzzle)
    
    # Generate HTML viewer
    output_path = Path(".fle/spatial_eval/puzzles_viewer.html")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    save_puzzle_html(puzzles, str(output_path))


if __name__ == "__main__":
    demo()
