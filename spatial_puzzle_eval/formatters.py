"""Spatial representation formatters.

Each formatter takes a GameState and produces a text representation
for the LLM to reason about.
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional, Callable
from enum import Enum


class Direction(Enum):
    NORTH = "NORTH"
    SOUTH = "SOUTH"
    EAST = "EAST"
    WEST = "WEST"


@dataclass
class Entity:
    """Simplified entity representation for puzzles."""
    name: str
    x: float
    y: float
    width: int = 1
    height: int = 1
    direction: Optional[Direction] = None
    
    @property
    def bounds(self) -> tuple:
        """Return (min_x, min_y, max_x, max_y) of entity bounds."""
        return (int(self.x), int(self.y), 
                int(self.x) + self.width - 1, 
                int(self.y) + self.height - 1)
    
    def occupies(self, x: int, y: int) -> bool:
        """Check if entity occupies tile (x, y)."""
        bx1, by1, bx2, by2 = self.bounds
        return bx1 <= x <= bx2 and by1 <= y <= by2


@dataclass  
class GameState:
    """Simplified game state for puzzles."""
    width: int
    height: int
    entities: List[Entity]
    player_x: float = 0.0
    player_y: float = 0.0
    
    def get_entities_at(self, x: int, y: int) -> List[Entity]:
        """Get all entities occupying tile (x, y)."""
        return [e for e in self.entities if e.occupies(x, y)]
    
    def get_entity_grid(self) -> Dict[tuple, List[Entity]]:
        """Get mapping from (x, y) to entities at that position."""
        grid = {}
        for e in self.entities:
            for x in range(int(e.x), int(e.x) + e.width):
                for y in range(int(e.y), int(e.y) + e.height):
                    key = (x, y)
                    if key not in grid:
                        grid[key] = []
                    grid[key].append(e)
        return grid


# Symbol mappings for Option B (symbol ASCII)
ENTITY_SYMBOLS = {
    "burner-mining-drill": "D",
    "electric-mining-drill": "D",
    "stone-furnace": "F",
    "steel-furnace": "F",
    "transport-belt": ">",
    "fast-transport-belt": ">",
    "express-transport-belt": ">",
    "underground-belt": "U",
    "fast-underground-belt": "U",
    "express-underground-belt": "U",
    "inserter": "i",
    "fast-inserter": "i",
    "stack-inserter": "i",
    "iron-chest": "C",
    "steel-chest": "C",
    "small-electric-pole": "P",
    "medium-electric-pole": "P",
    "big-electric-pole": "P",
    "substation": "P",
    "assembling-machine-1": "A",
    "assembling-machine-2": "A",
    "assembling-machine-3": "A",
    "pipe": "-",
    "pipe-to-ground": "U",
    "iron-ore": "I",
    "copper-ore": "C",
    "coal": "O",
    "stone": "S",
    "water": "~",
    "player": "@",
}

# Power pole supply radius (in tiles from center)
POLE_SUPPLY_RADIUS = {
    "small-electric-pole": 2,   # 5×5 area
    "medium-electric-pole": 3,  # 7×7 area
    "big-electric-pole": 2,     # 4×4 area
    "substation": 9,            # 18×18 area
}

# Power pole wire reach (max distance for wire connection)
POLE_WIRE_REACH = {
    "small-electric-pole": 9,
    "medium-electric-pole": 9,
    "big-electric-pole": 30,
    "substation": 18,
}

# Underground belt max interior gap (not counting entrance/exit tiles)
UNDERGROUND_BELT_MAX_DISTANCE = {
    "underground-belt": 4,
    "fast-underground-belt": 6,
    "express-underground-belt": 8,
}

# Direction symbols for belts
DIRECTION_SYMBOLS = {
    Direction.NORTH: "^",
    Direction.SOUTH: "v", 
    Direction.EAST: ">",
    Direction.WEST: "<",
}


def format_list(state: GameState) -> str:
    """Option A: Current list format (baseline).
    
    ### Entities
    - burner-mining-drill: 2
      - name='burner-mining-drill', position=(15.5, 70.5), direction=Direction.DOWN
    """
    # Group by type
    groups: Dict[str, List[Entity]] = {}
    for e in state.entities:
        if e.name not in groups:
            groups[e.name] = []
        groups[e.name].append(e)
    
    lines = ["### Entities"]
    for name, entities in sorted(groups.items()):
        lines.append(f"- {name}: {len(entities)}")
        for e in entities:
            dir_str = f", direction={e.direction.value}" if e.direction else ""
            lines.append(f"  - position=({e.x}, {e.y}){dir_str}")
    
    return "\n".join(lines)


def format_ascii_symbol(state: GameState, legend: bool = True) -> str:
    """Option B: Symbol ASCII + legend.
    
    Legend: D=drill, F=furnace, >=belt-east, I=iron-ore
         10   11   12   13   14   15
      5   .    .    III  III  III  .
    """
    grid = state.get_entity_grid()
    
    # Determine bounds
    all_x = [x for x, y in grid.keys()] + [0, state.width - 1]
    all_y = [y for x, y in grid.keys()] + [0, state.height - 1]
    min_x, max_x = max(0, min(all_x)), min(state.width - 1, max(all_x))
    min_y, max_y = max(0, min(all_y)), min(state.height - 1, max(all_y))
    
    # Build symbol set used
    used_symbols: Dict[str, str] = {}
    
    lines = []
    
    # Header row with x coordinates
    header = "     "
    for x in range(min_x, max_x + 1):
        header += f"{x:4}"
    lines.append(header)
    
    # Grid rows
    for y in range(min_y, max_y + 1):
        row = f"{y:4} "
        for x in range(min_x, max_x + 1):
            entities = grid.get((x, y), [])
            if entities:
                e = entities[0]  # Take first entity
                if e.name == "transport-belt" and e.direction:
                    sym = DIRECTION_SYMBOLS.get(e.direction, ">")
                else:
                    sym = ENTITY_SYMBOLS.get(e.name, "?")
                used_symbols[e.name] = sym
                row += f" {sym}{sym} "
            else:
                row += "  . "
        lines.append(row)
    
    # Legend
    result = "\n".join(lines)
    if legend and used_symbols:
        legend_lines = ["### Legend"]
        for name, sym in sorted(used_symbols.items()):
            legend_lines.append(f"  {sym} = {name}")
        result = "\n".join(legend_lines) + "\n\n" + result
    
    return "### Map\n" + result


def format_inline_name_grid(state: GameState) -> str:
    """Option C: Inline name grid (no legend).
    
         10        11        12        13
    5    .         .         iron-ore  iron-ore
    """
    grid = state.get_entity_grid()
    
    # Determine bounds
    all_x = [x for x, y in grid.keys()] + [0, state.width - 1]
    all_y = [y for x, y in grid.keys()] + [0, state.height - 1]
    min_x, max_x = max(0, min(all_x)), min(state.width - 1, max(all_x))
    min_y, max_y = max(0, min(all_y)), min(state.height - 1, max(all_y))
    
    # Calculate column widths
    col_width = 12  # Fixed width for alignment
    
    lines = ["### Map"]
    
    # Header row
    header = "     "
    for x in range(min_x, max_x + 1):
        header += f"{x:^{col_width}}"
    lines.append(header)
    
    # Grid rows
    for y in range(min_y, max_y + 1):
        row = f"{y:4} "
        for x in range(min_x, max_x + 1):
            entities = grid.get((x, y), [])
            if entities:
                e = entities[0]
                name = e.name
                if e.direction:
                    name += f"-{e.direction.value.lower()}"
                # Truncate or pad to fit col_width
                name = name[:col_width].center(col_width)
                row += name
            else:
                row += f"{'.'.center(col_width)}"
        lines.append(row)
    
    return "\n".join(lines)


def format_row_based(state: GameState) -> str:
    """Option D: Row-based text (no visual grid).
    
    ### Entity Rows
    Row 5:  [12-14] = iron-ore
    Row 8:  [10-11] = burner-mining-drill  [13-14] = stone-furnace
    """
    grid = state.get_entity_grid()
    
    # Group by row
    rows: Dict[int, List[tuple]] = {}  # y -> [(x_range, entity), ...]
    
    processed = set()
    for y in range(state.height):
        for x in range(state.width):
            if (x, y) in processed:
                continue
            entities = grid.get((x, y), [])
            if entities:
                e = entities[0]
                # Find contiguous x range for this entity
                ex1, ey1, ex2, ey2 = e.bounds
                if y >= ey1 and y <= ey2:
                    rows.setdefault(y, []).append((ex1, ex2, e))
                    for xx in range(ex1, ex2 + 1):
                        processed.add((xx, y))
    
    lines = ["### Entity Rows"]
    for y in sorted(rows.keys()):
        spans = rows[y]
        parts = []
        for x1, x2, e in sorted(spans, key=lambda s: s[0]):
            x_range = f"[{x1}]" if x1 == x2 else f"[{x1}-{x2}]"
            dir_str = f" ({e.direction.value})" if e.direction else ""
            parts.append(f"{x_range} = {e.name}{dir_str}")
        lines.append(f"Row {y}:  " + "  ".join(parts))
    
    if not rows:
        lines.append("(no entities)")
    
    return "\n".join(lines)


def format_bounding_box(state: GameState) -> str:
    """Option E: Bounding box format.
    
    ### Entities (with bounds)
    iron-ore              (12,5) to (14,6)   [3×2 tiles]
    burner-mining-drill   (10,8) to (11,9)   [2×2 tiles] facing=DOWN
    """
    lines = ["### Entities (with bounds)"]
    
    for e in sorted(state.entities, key=lambda e: (e.y, e.x)):
        bx1, by1, bx2, by2 = e.bounds
        pos_str = f"({bx1},{by1})" if bx1 == bx2 and by1 == by2 else f"({bx1},{by1}) to ({bx2},{by2})"
        size_str = f"[{e.width}×{e.height} tiles]"
        dir_str = f" facing={e.direction.value}" if e.direction else ""
        lines.append(f"{e.name:<22} {pos_str:<18} {size_str}{dir_str}")
    
    if not state.entities:
        lines.append("(no entities)")
    
    return "\n".join(lines)


def format_hybrid(state: GameState, map_size: int = 10) -> str:
    """Option F: Hybrid (list + mini-map).
    
    ### Entity Overview
    ┌─────────────────┐
    │  .....III.....  │  I=iron at (12,10)-(14,12)
    │  ......DF.....  │  D=drill at (14,14)
    └─────────────────┘
    
    ### Entity Details
    - burner-mining-drill: (14,14), facing DOWN
    """
    grid = state.get_entity_grid()
    
    # Build mini-map (centered on entities or origin)
    if state.entities:
        cx = sum(int(e.x) for e in state.entities) // len(state.entities)
        cy = sum(int(e.y) for e in state.entities) // len(state.entities)
    else:
        cx, cy = 0, 0
    
    half = map_size // 2
    min_x, max_x = cx - half, cx + half
    min_y, max_y = cy - half, cy + half
    
    # Build mini-map
    used_symbols: Dict[str, str] = {}
    map_lines = ["### Entity Overview", "```"]
    for y in range(min_y, max_y + 1):
        row = ""
        for x in range(min_x, max_x + 1):
            entities = grid.get((x, y), [])
            if entities:
                e = entities[0]
                if e.name == "transport-belt" and e.direction:
                    sym = DIRECTION_SYMBOLS.get(e.direction, ">")
                else:
                    sym = ENTITY_SYMBOLS.get(e.name, "?")
                used_symbols[e.name] = sym
                row += sym
            else:
                row += "."
        map_lines.append(row)
    map_lines.append("```")
    
    # Legend inline
    if used_symbols:
        legend_parts = [f"{sym}={name}" for name, sym in sorted(used_symbols.items())]
        map_lines.append("Legend: " + ", ".join(legend_parts))
    
    # Details
    detail_lines = ["", "### Entity Details"]
    for e in sorted(state.entities, key=lambda e: (e.y, e.x)):
        dir_str = f", facing {e.direction.value}" if e.direction else ""
        detail_lines.append(f"- {e.name}: ({int(e.x)},{int(e.y)}){dir_str}")
    
    return "\n".join(map_lines + detail_lines)


def format_chunked(state: GameState, chunk_size: int = 32) -> str:
    """Option G: Chunked grid (Factorio-style).
    
    ### Chunk (0,0) - tiles (0,0) to (31,31)
    ................................
    ...........IIII................
    """
    grid = state.get_entity_grid()
    
    # Determine which chunks have entities
    chunks_with_entities = set()
    for (x, y) in grid.keys():
        cx, cy = x // chunk_size, y // chunk_size
        chunks_with_entities.add((cx, cy))
    
    if not chunks_with_entities:
        chunks_with_entities = {(0, 0)}
    
    lines = []
    for cx, cy in sorted(chunks_with_entities):
        x_start = cx * chunk_size
        y_start = cy * chunk_size
        
        lines.append(f"### Chunk ({cx},{cy}) - tiles ({x_start},{y_start}) to ({x_start + chunk_size - 1},{y_start + chunk_size - 1})")
        
        for y in range(y_start, min(y_start + chunk_size, state.height)):
            row = ""
            for x in range(x_start, min(x_start + chunk_size, state.width)):
                entities = grid.get((x, y), [])
                if entities:
                    e = entities[0]
                    if e.name == "transport-belt" and e.direction:
                        row += DIRECTION_SYMBOLS.get(e.direction, ">")
                    else:
                        row += ENTITY_SYMBOLS.get(e.name, "?")
                else:
                    row += "."
            lines.append(row)
        lines.append("")
    
    return "\n".join(lines).rstrip()


def format_coordinate_only(state: GameState) -> str:
    """Option H: Coordinate-only (minified).
    
    ### Entities
    iron-ore: (12,5)-(14,6)
    drill: (10,8)-(11,9) down
    furnace: (13,8)-(14,9)
    belts: (10,10)-(13,10) east
    """
    # Group contiguous belts by direction
    groups: Dict[str, List[Entity]] = {}
    for e in state.entities:
        groups.setdefault(e.name, []).append(e)
    
    lines = ["### Entities"]
    
    for name, entities in sorted(groups.items()):
        if name == "transport-belt":
            # Group belts by direction and contiguous runs
            by_dir: Dict[Optional[Direction], List[Entity]] = {}
            for e in entities:
                by_dir.setdefault(e.direction, []).append(e)
            
            for direction, belts in by_dir.items():
                if not belts:
                    continue
                # Sort by position
                sorted_belts = sorted(belts, key=lambda b: (b.y, b.x))
                
                # Find contiguous runs
                runs = []
                current_run = [sorted_belts[0]]
                for b in sorted_belts[1:]:
                    last = current_run[-1]
                    # Check if contiguous (same row or column)
                    if (abs(b.x - last.x) <= 1 and b.y == last.y) or \
                       (abs(b.y - last.y) <= 1 and b.x == last.x):
                        current_run.append(b)
                    else:
                        runs.append(current_run)
                        current_run = [b]
                runs.append(current_run)
                
                # Format runs
                for run in runs:
                    xs = [int(b.x) for b in run]
                    ys = [int(b.y) for b in run]
                    if len(run) == 1:
                        pos = f"({xs[0]},{ys[0]})"
                    else:
                        pos = f"({min(xs)},{min(ys)})-({max(xs)},{max(ys)})"
                    dir_str = f" {direction.value.lower()}" if direction else ""
                    lines.append(f"{name}: {pos}{dir_str}")
        else:
            for e in sorted(entities, key=lambda e: (e.y, e.x)):
                bx1, by1, bx2, by2 = e.bounds
                if bx1 == bx2 and by1 == by2:
                    pos = f"({bx1},{by1})"
                else:
                    pos = f"({bx1},{by1})-({bx2},{by2})"
                dir_str = f" {e.direction.value.lower()}" if e.direction else ""
                lines.append(f"{name}: {pos}{dir_str}")
    
    if not state.entities:
        lines.append("(none)")
    
    return "\n".join(lines)


# Registry of all formatters
ALL_FORMATTERS: Dict[str, Callable[[GameState], str]] = {
    "list": format_list,
    "ascii_symbol": format_ascii_symbol,
    "inline_name": format_inline_name_grid,
    "row_based": format_row_based,
    "bounding_box": format_bounding_box,
    "hybrid": format_hybrid,
    "chunked": format_chunked,
    "coord_only": format_coordinate_only,
}
