"""Local web server for viewing spatial puzzles and eval results.

Usage:
    uv run python -m spatial_puzzle_eval.server
    uv run python -m spatial_puzzle_eval.server --port 8080
    uv run python -m spatial_puzzle_eval.server --seed 42 --count 5
"""

import argparse
import html
import json
import subprocess
import sys
import threading
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from typing import Dict, List, Optional
from urllib.parse import urlparse, parse_qs

from .formatters import (
    ALL_FORMATTERS, GameState, Entity, Direction,
    ENTITY_SYMBOLS, DIRECTION_SYMBOLS,
)
from .puzzles import (
    PuzzleGenerator, PuzzleCategory, Puzzle, PuzzleResult,
)
from .puzzles.base import PuzzleDifficulty
from .visualize import render_human_map

# Color palette for entities on the canvas
ENTITY_COLORS = {
    "burner-mining-drill": "#e67e22",
    "electric-mining-drill": "#d35400",
    "stone-furnace": "#c0392b",
    "steel-furnace": "#a93226",
    "transport-belt": "#3498db",
    "fast-transport-belt": "#2980b9",
    "express-transport-belt": "#1f618d",
    "inserter": "#27ae60",
    "fast-inserter": "#229954",
    "stack-inserter": "#1e8449",
    "iron-chest": "#7f8c8d",
    "steel-chest": "#95a5a6",
    "iron-ore": "#aab7b8",
    "copper-ore": "#e59866",
    "coal": "#2c3e50",
    "stone": "#bdc3c7",
    "water": "#2471a3",
    "player": "#f1c40f",
}

DIFFICULTY_COLORS = {
    1: "#2ecc71",
    2: "#82e0aa",
    3: "#f4d03f",
    4: "#e67e22",
    5: "#e74c3c",
}


def render_svg(state: GameState, cell_size: int = 28, padding: int = 30) -> str:
    """Render a GameState as an SVG element."""
    grid = state.get_entity_grid()

    if state.entities:
        all_x = [int(e.x) for e in state.entities] + [int(e.x + e.width - 1) for e in state.entities]
        all_y = [int(e.y) for e in state.entities] + [int(e.y + e.height - 1) for e in state.entities]
        min_x, max_x = max(0, min(all_x) - 1), min(state.width - 1, max(all_x) + 1)
        min_y, max_y = max(0, min(all_y) - 1), min(state.height - 1, max(all_y) + 1)
    else:
        min_x, max_x = 0, min(15, state.width - 1)
        min_y, max_y = 0, min(15, state.height - 1)

    cols = max_x - min_x + 1
    rows = max_y - min_y + 1
    svg_w = cols * cell_size + padding * 2
    svg_h = rows * cell_size + padding * 2

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {svg_w} {svg_h}" '
        f'width="{svg_w}" height="{svg_h}" style="background:#1a1a2e;border-radius:6px">'
    ]

    # Grid lines
    for c in range(cols + 1):
        x = padding + c * cell_size
        parts.append(f'<line x1="{x}" y1="{padding}" x2="{x}" y2="{padding + rows * cell_size}" stroke="#2d2d44" stroke-width="0.5"/>')
    for r in range(rows + 1):
        y = padding + r * cell_size
        parts.append(f'<line x1="{padding}" y1="{y}" x2="{padding + cols * cell_size}" y2="{y}" stroke="#2d2d44" stroke-width="0.5"/>')

    # Axis labels
    for c in range(cols):
        x = padding + c * cell_size + cell_size // 2
        parts.append(f'<text x="{x}" y="{padding - 8}" text-anchor="middle" fill="#666" font-size="10" font-family="monospace">{min_x + c}</text>')
    for r in range(rows):
        y = padding + r * cell_size + cell_size // 2 + 4
        parts.append(f'<text x="{padding - 8}" y="{y}" text-anchor="middle" fill="#666" font-size="10" font-family="monospace">{min_y + r}</text>')

    # Entities
    rendered_entities = set()
    for e in state.entities:
        eid = id(e)
        if eid in rendered_entities:
            continue
        rendered_entities.add(eid)

        ex = padding + (int(e.x) - min_x) * cell_size
        ey = padding + (int(e.y) - min_y) * cell_size
        ew = e.width * cell_size
        eh = e.height * cell_size
        color = ENTITY_COLORS.get(e.name, "#9b59b6")

        # Fill rect
        parts.append(
            f'<rect x="{ex + 1}" y="{ey + 1}" width="{ew - 2}" height="{eh - 2}" '
            f'fill="{color}" fill-opacity="0.7" rx="3" ry="3"/>'
        )
        parts.append(
            f'<rect x="{ex + 1}" y="{ey + 1}" width="{ew - 2}" height="{eh - 2}" '
            f'fill="none" stroke="{color}" stroke-width="1.5" rx="3" ry="3"/>'
        )

        # Symbol/label
        sym = ENTITY_SYMBOLS.get(e.name, "?")
        if e.name == "transport-belt" and e.direction:
            sym = DIRECTION_SYMBOLS.get(e.direction, ">")
        tx = ex + ew // 2
        ty = ey + eh // 2 + 5
        parts.append(
            f'<text x="{tx}" y="{ty}" text-anchor="middle" fill="white" '
            f'font-size="{min(14, cell_size - 4)}" font-weight="bold" font-family="monospace">{html.escape(sym)}</text>'
        )

        # Direction arrow
        if e.direction and e.name != "transport-belt":
            arrow_map = {
                Direction.NORTH: (0, -8),
                Direction.SOUTH: (0, 8),
                Direction.EAST: (8, 0),
                Direction.WEST: (-8, 0),
            }
            dx, dy = arrow_map.get(e.direction, (0, 0))
            ax = ex + ew // 2 + dx
            ay = ey + eh // 2 + dy - 1
            parts.append(
                f'<circle cx="{ax}" cy="{ay}" r="2" fill="#f1c40f"/>'
            )

    parts.append("</svg>")
    return "\n".join(parts)


def build_page_head(title: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
:root {{
    --bg: #0f0f1a;
    --surface: #1a1a2e;
    --surface2: #222240;
    --border: #2d2d50;
    --text: #e0e0e0;
    --text-dim: #888;
    --accent: #4a9eff;
    --success: #2ecc71;
    --fail: #e74c3c;
    --warn: #f4d03f;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, monospace;
    background: var(--bg);
    color: var(--text);
    line-height: 1.6;
}}
.container {{ max-width: 1400px; margin: 0 auto; padding: 20px; }}
header {{
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    padding: 16px 0;
    margin-bottom: 24px;
}}
header .container {{ display: flex; align-items: center; justify-content: space-between; }}
header h1 {{ font-size: 1.4em; color: var(--accent); }}
nav a {{
    color: var(--text-dim);
    text-decoration: none;
    margin-left: 24px;
    font-size: 0.9em;
    transition: color 0.2s;
}}
nav a:hover, nav a.active {{ color: var(--accent); }}
.filters {{
    display: flex;
    gap: 12px;
    flex-wrap: wrap;
    margin-bottom: 20px;
    padding: 12px;
    background: var(--surface);
    border-radius: 8px;
    border: 1px solid var(--border);
}}
.filters label {{ color: var(--text-dim); font-size: 0.85em; }}
.filters select, .filters input {{
    background: var(--surface2);
    color: var(--text);
    border: 1px solid var(--border);
    padding: 6px 10px;
    border-radius: 4px;
    font-size: 0.85em;
}}
.card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    margin-bottom: 16px;
    overflow: hidden;
    transition: border-color 0.2s;
}}
.card:hover {{ border-color: var(--accent); }}
.card-header {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 16px;
    background: var(--surface2);
    border-bottom: 1px solid var(--border);
    cursor: pointer;
}}
.card-header h3 {{ font-size: 0.95em; color: var(--accent); }}
.badge {{
    display: inline-block;
    padding: 2px 8px;
    border-radius: 10px;
    font-size: 0.75em;
    font-weight: bold;
}}
.badge-category {{ background: #2d2d50; color: #8e8eff; }}
.badge-difficulty {{
    color: #000;
    font-weight: bold;
}}
.card-body {{ padding: 16px; }}
.card-body.collapsed {{ display: none; }}
.task-text {{
    background: var(--surface2);
    padding: 10px 14px;
    border-radius: 6px;
    margin-bottom: 12px;
    font-size: 0.9em;
    border-left: 3px solid var(--accent);
}}
.grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }}
.grid-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 16px; }}
.grid-3-wide {{ display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 20px; }}
@media (max-width: 900px) {{
    .grid-2, .grid-3, .grid-3-wide {{ grid-template-columns: 1fr; }}
}}
pre {{
    background: var(--bg);
    padding: 12px;
    border-radius: 6px;
    font-size: 0.8em;
    overflow-x: auto;
    border: 1px solid var(--border);
    white-space: pre-wrap;
    word-break: break-all;
}}
.repr-label {{
    font-size: 0.75em;
    color: var(--text-dim);
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 6px;
}}
.svg-container {{
    display: flex;
    justify-content: center;
    margin-bottom: 12px;
}}
.stats-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 12px;
    margin-bottom: 24px;
}}
.stat-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 16px;
    text-align: center;
}}
.stat-value {{
    font-size: 2em;
    font-weight: bold;
    color: var(--accent);
}}
.stat-label {{
    font-size: 0.8em;
    color: var(--text-dim);
    margin-top: 4px;
}}
table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 0.85em;
}}
th, td {{
    padding: 10px 14px;
    text-align: left;
    border-bottom: 1px solid var(--border);
}}
th {{ color: var(--text-dim); text-transform: uppercase; font-size: 0.75em; letter-spacing: 1px; }}
.success {{ color: var(--success); }}
.fail {{ color: var(--fail); }}
.bar {{
    height: 6px;
    border-radius: 3px;
    background: var(--surface2);
    overflow: hidden;
}}
.bar-fill {{
    height: 100%;
    border-radius: 3px;
    transition: width 0.3s;
}}
.entity-list {{
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin-top: 8px;
}}
.entity-tag {{
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 3px 8px;
    border-radius: 4px;
    font-size: 0.75em;
    background: var(--surface2);
    border: 1px solid var(--border);
}}
.entity-dot {{
    width: 8px;
    height: 8px;
    border-radius: 50%;
}}
.toggle-btn {{
    background: var(--surface2);
    color: var(--text-dim);
    border: 1px solid var(--border);
    padding: 4px 10px;
    border-radius: 4px;
    cursor: pointer;
    font-size: 0.8em;
}}
.toggle-btn:hover {{ color: var(--accent); border-color: var(--accent); }}
</style>
</head>
<body>
"""


def build_nav(active: str) -> str:
    links = [("puzzles", "/", "Puzzles"), ("dispatch", "/dispatch", "Run Eval"), ("results", "/results", "Results")]
    nav_items = ""
    for key, href, label in links:
        cls = ' class="active"' if key == active else ""
        nav_items += f'<a href="{href}"{cls}>{label}</a>'
    return f"""<header>
<div class="container">
<h1>FLE Spatial Eval</h1>
<nav>{nav_items}</nav>
</div>
</header>"""


def _state_from_dict(d: dict) -> Optional[GameState]:
    """Reconstruct a GameState from its serialized dict."""
    if not d:
        return None
    from .formatters import Entity, Direction
    entities = []
    for e in d.get("entities", []):
        dir_val = e.get("direction")
        direction = Direction[dir_val] if dir_val else None
        entities.append(Entity(
            name=e["name"],
            x=e["x"],
            y=e["y"],
            width=e.get("width", 1),
            height=e.get("height", 1),
            direction=direction,
        ))
    return GameState(
        width=d.get("width", 32),
        height=d.get("height", 32),
        entities=entities,
    )


def build_puzzle_card(puzzle: Puzzle, formatters: Dict, expanded: bool = False) -> str:
    diff_color = DIFFICULTY_COLORS.get(puzzle.difficulty.value, "#888")
    svg = render_svg(puzzle.initial_state)
    collapsed = "" if expanded else " collapsed"

    # Entity tags
    entity_types = {}
    for e in puzzle.initial_state.entities:
        entity_types.setdefault(e.name, 0)
        entity_types[e.name] += 1
    tags_html = ""
    for name, count in sorted(entity_types.items()):
        color = ENTITY_COLORS.get(name, "#9b59b6")
        tags_html += (
            f'<span class="entity-tag">'
            f'<span class="entity-dot" style="background:{color}"></span>'
            f'{html.escape(name)} x{count}</span>'
        )

    # Representations
    repr_html = ""
    for rname in ["list", "ascii_symbol", "bounding_box", "row_based", "hybrid", "coord_only"]:
        fn = formatters.get(rname)
        if fn:
            formatted = fn(puzzle.initial_state)
            repr_html += (
                f'<div>'
                f'<div class="repr-label">{html.escape(rname)}</div>'
                f'<pre>{html.escape(formatted)}</pre>'
                f'</div>'
            )

    # Get grid size
    grid_size = f"{puzzle.initial_state.width}×{puzzle.initial_state.height}"
    
    return f"""<div class="card" data-category="{puzzle.category.value}" data-difficulty="{puzzle.difficulty.value}">
    <div class="card-header" onclick="this.nextElementSibling.classList.toggle('collapsed')">
        <h3>{html.escape(puzzle.id)}</h3>
        <div>
            <span class="badge badge-category">{html.escape(puzzle.category.value)}</span>
            <span class="badge badge-difficulty" style="background:{diff_color}">Diff {puzzle.difficulty.value}</span>
            <span class="badge" style="background:#5c6bc0">Grid {grid_size}</span>
        </div>
    </div>
    <div class="card-body{collapsed}">
        <div class="task-text">{html.escape(puzzle.task)}</div>
        <div class="entity-list">{tags_html}</div>
        <div class="grid-2" style="margin-top:12px">
            <div>
                <div class="repr-label">Visual Map</div>
                <div class="svg-container">{svg}</div>
            </div>
            <div>
                <div class="repr-label">ASCII Map</div>
                <pre>{html.escape(render_human_map(puzzle.initial_state))}</pre>
            </div>
        </div>
        <details style="margin-top:12px">
            <summary style="cursor:pointer;color:var(--text-dim);font-size:0.85em">All representations</summary>
            <div class="grid-3" style="margin-top:8px">
                {repr_html}
            </div>
        </details>
        {f'<div style="margin-top:8px;font-size:0.8em;color:var(--text-dim)">Expected: {html.escape(str(puzzle.expected_answer))}</div>' if puzzle.expected_answer else ''}
    </div>
</div>"""


def build_puzzles_page(puzzles: List[Puzzle], formatters: Dict) -> str:
    categories = sorted(set(p.category.value for p in puzzles))
    difficulties = sorted(set(p.difficulty.value for p in puzzles))

    cat_options = '<option value="all">All Categories</option>'
    for c in categories:
        cat_options += f'<option value="{c}">{c}</option>'
    diff_options = '<option value="all">All Difficulties</option>'
    for d in difficulties:
        diff_options += f'<option value="{d}">Difficulty {d}</option>'

    cards = ""
    for p in puzzles:
        cards += build_puzzle_card(p, formatters)

    return (
        build_page_head("FLE Spatial Puzzles")
        + build_nav("puzzles")
        + f"""<div class="container">
    <div class="stats-grid">
        <div class="stat-card"><div class="stat-value">{len(puzzles)}</div><div class="stat-label">Total Puzzles</div></div>
        <div class="stat-card"><div class="stat-value">{len(categories)}</div><div class="stat-label">Categories</div></div>
        <div class="stat-card"><div class="stat-value">{len(difficulties)}</div><div class="stat-label">Difficulty Levels</div></div>
    </div>
    <div class="filters">
        <div>
            <label>Category</label><br>
            <select id="filterCategory" onchange="filterCards()">{cat_options}</select>
        </div>
        <div>
            <label>Difficulty</label><br>
            <select id="filterDifficulty" onchange="filterCards()">{diff_options}</select>
        </div>
        <div style="margin-left:auto;align-self:flex-end">
            <button class="toggle-btn" onclick="toggleAll(true)">Expand All</button>
            <button class="toggle-btn" onclick="toggleAll(false)">Collapse All</button>
        </div>
    </div>
    {cards}
</div>
<script>
function filterCards() {{
    const cat = document.getElementById('filterCategory').value;
    const diff = document.getElementById('filterDifficulty').value;
    document.querySelectorAll('.card').forEach(card => {{
        const matchCat = cat === 'all' || card.dataset.category === cat;
        const matchDiff = diff === 'all' || card.dataset.difficulty === diff;
        card.style.display = (matchCat && matchDiff) ? '' : 'none';
    }});
}}
function toggleAll(expand) {{
    document.querySelectorAll('.card-body').forEach(body => {{
        if (expand) body.classList.remove('collapsed');
        else body.classList.add('collapsed');
    }});
}}
</script>
</body></html>"""
    )


def _load_results(results_dir: Path) -> dict:
    """Load results from individual files in results/ dir, falling back to results.json."""
    ind_dir = results_dir / "results"
    results_data = {}

    if ind_dir.exists():
        for f in sorted(ind_dir.glob("*.json")):
            try:
                with open(f) as fh:
                    r = json.load(fh)
                rep = r.get("representation", "unknown")
                results_data.setdefault(rep, []).append(r)
            except (json.JSONDecodeError, KeyError):
                continue

    if not results_data:
        results_path = results_dir / "results.json"
        if results_path.exists():
            with open(results_path) as fh:
                results_data = json.load(fh)

    return results_data


def _discover_result_dirs(base_dir: Path) -> list:
    """Find all spatial_eval* dirs under base_dir, sorted newest first."""
    parent = base_dir.parent
    dirs = []
    for d in parent.glob("spatial_eval*"):
        if d.is_dir() and (d / "eval_log.jsonl").exists() or (d / "results.json").exists():
            mtime = d.stat().st_mtime
            dirs.append((mtime, d))
    dirs.sort(reverse=True)
    return [d for _, d in dirs]


def build_results_page(results_dir: Path, all_dirs: list = None, puzzle_map: dict = None) -> str:
    results_data = _load_results(results_dir)

    body = build_page_head("FLE Eval Results") + build_nav("results")
    body += '<div class="container">'

    # Run selector dropdown
    if all_dirs and len(all_dirs) > 1:
        import time as _time
        options = ""
        for d in all_dirs:
            mtime = d.stat().st_mtime
            ts = _time.strftime("%Y-%m-%d %H:%M", _time.localtime(mtime))
            selected = "selected" if d == results_dir else ""
            options += f'<option value="{html.escape(str(d))}" {selected}>{html.escape(d.name)} ({ts})</option>'
        body += f'''<div style="margin-bottom:20px;display:flex;align-items:center;gap:12px">
            <label style="color:var(--text-dim)">Run:</label>
            <select onchange="window.location='/results?dir='+encodeURIComponent(this.value)"
                style="background:var(--surface2);color:var(--text);border:1px solid var(--border);
                       padding:6px 12px;border-radius:4px;font-size:0.9em">
                {options}
            </select>
            <span style="color:var(--text-dim);font-size:0.8em">{html.escape(results_dir.name)}</span>
        </div>'''

    if not results_data:
        body += '<div class="card"><div class="card-body"><p>No results found. Run an eval first:</p><pre>uv run python -m spatial_puzzle_eval.cli run --model zai-glm-4.7</pre></div></div>'
        body += "</div></body></html>"
        return body

    # Compute stats live from results_data
    analysis = {}
    for rep, rep_results in results_data.items():
        total = len(rep_results)
        successes = sum(1 for r in rep_results if r.get("success"))
        analysis[rep] = {
            "total": total,
            "successes": successes,
            "success_rate": successes / total if total > 0 else 0,
            "avg_tokens": sum(r.get("tokens_used", 0) for r in rep_results) / total if total > 0 else 0,
            "avg_time": sum(r.get("time_seconds", 0) for r in rep_results) / total if total > 0 else 0,
        }

    # Summary stats
    if analysis:
        stats_html = ""
        for rep, stats in sorted(analysis.items(), key=lambda x: -x[1].get("success_rate", 0)):
            rate = stats.get("success_rate", 0) * 100
            total = stats.get("total", 0)
            successes = stats.get("successes", 0)
            avg_tokens = stats.get("avg_tokens", 0)
            avg_time = stats.get("avg_time", 0)
            color = "#2ecc71" if rate >= 70 else "#f4d03f" if rate >= 40 else "#e74c3c"

            stats_html += f"""<div class="stat-card">
                <div class="stat-value" style="color:{color}">{rate:.0f}%</div>
                <div class="stat-label">{html.escape(rep)}</div>
                <div style="font-size:0.75em;color:var(--text-dim);margin-top:4px">
                    {successes}/{total} passed | {avg_tokens:.0f} avg tokens | {avg_time:.1f}s avg
                </div>
                <div class="bar" style="margin-top:6px"><div class="bar-fill" style="width:{rate}%;background:{color}"></div></div>
            </div>"""

        body += f'<h2 style="margin-bottom:16px">Representation Comparison</h2>'
        body += f'<div class="stats-grid">{stats_html}</div>'

    # Results table
    body += '<h2 style="margin-bottom:16px">Individual Results</h2>'

    for rep, rep_results in results_data.items():
        body += f"""<div class="card">
            <div class="card-header" onclick="this.nextElementSibling.classList.toggle('collapsed')">
                <h3>{html.escape(rep)}</h3>
                <span class="badge badge-category">{len(rep_results)} puzzles</span>
            </div>
            <div class="card-body">
                <table>
                    <thead><tr>
                        <th>Puzzle</th><th>Status</th><th>Iterations</th><th>Tokens</th><th>Time</th><th>Response</th>
                    </tr></thead>
                    <tbody>"""

        for r in rep_results:
            status_cls = "success" if r.get("success") else "fail"
            status_txt = "PASS" if r.get("success") else "FAIL"
            all_responses = r.get("agent_responses", [])
            all_reasoning = r.get("agent_reasoning", [])
            resp_preview = all_responses[0][:120] if all_responses else ""

            pid = r.get('puzzle_id', '')
            row_id = f"{rep}_{pid}".replace(" ", "_").replace("-", "_")

            # Build expandable response content showing all iterations
            resp_full_html = ""
            for i, resp in enumerate(all_responses):
                label = f"Turn {i+1}" if len(all_responses) > 1 else "Response"
                reasoning = all_reasoning[i] if i < len(all_reasoning) else ""
                reasoning_html = ""
                if reasoning:
                    reasoning_html = f'''<details style="margin-top:4px">
                        <summary style="cursor:pointer;color:var(--text-dim);font-size:0.8em">reasoning ({len(reasoning)} chars)</summary>
                        <pre style="max-height:200px;overflow-y:auto;white-space:pre-wrap;font-size:0.75em;margin-top:4px;background:var(--bg);padding:8px;border-radius:4px">{html.escape(reasoning)}</pre>
                    </details>'''
                resp_full_html += f'''<div style="margin-bottom:8px">
                    <div style="color:var(--text-dim);font-size:0.75em;margin-bottom:2px">{label}</div>
                    <pre style="white-space:pre-wrap;font-size:0.8em;background:var(--bg);padding:8px;border-radius:4px;max-height:300px;overflow-y:auto">{html.escape(resp)}</pre>
                    {reasoning_html}
                </div>'''

            # Build 3-panel comparison: input | expected | model answer
            comparison_html = ""

            # Panel 1: Initial state
            puzzle_obj = (puzzle_map or {}).get(pid)
            init_state = puzzle_obj.initial_state if puzzle_obj else None
            if init_state:
                init_svg = render_svg(init_state, cell_size=22, padding=22)
                init_ascii = html.escape(render_human_map(init_state))
                panel_input = f'''<div>
                    <div class="repr-label" style="color:var(--accent)">Input State</div>
                    <div class="svg-container">{init_svg}</div>
                    <details style="margin-top:4px">
                        <summary style="cursor:pointer;color:var(--text-dim);font-size:0.75em">ASCII</summary>
                        <pre style="font-size:0.7em;margin-top:4px">{init_ascii}</pre>
                    </details>
                </div>'''
            else:
                panel_input = '<div><div class="repr-label" style="color:var(--accent)">Input State</div><span style="color:var(--text-dim);font-size:0.8em">Not available</span></div>'

            # Panel 2: Expected answer / correct output
            expected_answer = r.get("expected_answer") or (puzzle_obj.expected_answer if puzzle_obj else None)
            validator_desc = puzzle_obj.validator_description if puzzle_obj else None
            if expected_answer:
                panel_expected = f'''<div>
                    <div class="repr-label" style="color:var(--success)">Expected Answer</div>
                    <pre style="font-size:0.85em;background:var(--bg);padding:10px;border-radius:4px;border-left:3px solid var(--success)">{html.escape(str(expected_answer))}</pre>
                    {f'<div style="color:var(--text-dim);font-size:0.75em;margin-top:4px">{html.escape(validator_desc)}</div>' if validator_desc else ''}
                </div>'''
            elif validator_desc:
                panel_expected = f'''<div>
                    <div class="repr-label" style="color:var(--success)">Success Criteria</div>
                    <div style="background:var(--bg);padding:10px;border-radius:4px;border-left:3px solid var(--success);font-size:0.85em">{html.escape(validator_desc)}</div>
                </div>'''
            else:
                panel_expected = '<div><div class="repr-label" style="color:var(--success)">Expected</div><span style="color:var(--text-dim);font-size:0.8em">N/A</span></div>'

            # Panel 3: Model's answer (final state + text response)
            final_state_dict = r.get("final_state")
            final_state = _state_from_dict(final_state_dict) if final_state_dict else None
            if final_state:
                final_svg = render_svg(final_state, cell_size=22, padding=22)
                final_ascii = html.escape(render_human_map(final_state))
                model_state_html = f'''<div class="svg-container">{final_svg}</div>
                    <details style="margin-top:4px">
                        <summary style="cursor:pointer;color:var(--text-dim);font-size:0.75em">ASCII</summary>
                        <pre style="font-size:0.7em;margin-top:4px">{final_ascii}</pre>
                    </details>'''
            else:
                model_state_html = ""

            status_border = "var(--success)" if r.get("success") else "var(--fail)"
            last_response = all_responses[-1] if all_responses else ""
            panel_model = f'''<div>
                <div class="repr-label" style="color:{status_border}">Model Answer ({status_txt})</div>
                {model_state_html}
                <pre style="font-size:0.8em;background:var(--bg);padding:8px;border-radius:4px;max-height:200px;overflow-y:auto;margin-top:6px;border-left:3px solid {status_border}">{html.escape(last_response)}</pre>
            </div>'''

            comparison_html = f'''<details style="margin-top:6px">
                <summary style="cursor:pointer;color:var(--text-dim);font-size:0.8em">&#128269; Compare: Input / Expected / Model Answer</summary>
                <div class="grid-3" style="margin-top:8px">{panel_input}{panel_expected}{panel_model}</div>
            </details>'''

            body += f"""<tr>
                <td>{html.escape(pid)}</td>
                <td class="{status_cls}">{status_txt}</td>
                <td>{r.get('iterations', 0)}</td>
                <td>{r.get('tokens_used', 0)}</td>
                <td>{r.get('time_seconds', 0):.1f}s</td>
                <td style="font-size:0.8em;max-width:500px">
                    {comparison_html}
                    <details style="margin-top:4px">
                        <summary style="cursor:pointer;color:var(--text-dim)">All turns ({len(all_responses)})</summary>
                        <div style="margin-top:8px">{resp_full_html}</div>
                    </details>
                </td>
            </tr>"""

        body += "</tbody></table></div></div>"

    body += "</div></body></html>"
    return body


def build_puzzle_detail_page(puzzle: Puzzle, formatters: Dict) -> str:
    body = build_page_head(f"Puzzle: {puzzle.id}") + build_nav("puzzles")
    body += '<div class="container">'
    body += f'<p style="margin-bottom:12px"><a href="/" style="color:var(--accent)">&larr; Back to all puzzles</a></p>'
    body += build_puzzle_card(puzzle, formatters, expanded=True)
    body += "</div></body></html>"
    return body


def build_dispatch_page(puzzles: List[Puzzle], default_model: str, jobs: Dict) -> str:
    """Build the dispatch/run eval page."""
    body = build_page_head("FLE Dispatch Eval") + build_nav("dispatch")
    body += '<div class="container">'

    # Dispatch form
    puzzle_checkboxes = ""
    categories = sorted(set(p.category.value for p in puzzles))
    for cat in categories:
        cat_puzzles = [p for p in puzzles if p.category.value == cat]
        puzzle_checkboxes += f'<div style="margin-bottom:8px"><strong style="color:var(--accent)">{html.escape(cat)}</strong>'
        puzzle_checkboxes += f' <a href="#" onclick="toggleCategory(\'{cat}\');return false" style="color:var(--text-dim);font-size:0.75em">[toggle]</a><br>'
        for p in cat_puzzles:
            diff_color = DIFFICULTY_COLORS.get(p.difficulty.value, "#888")
            puzzle_checkboxes += (
                f'<label style="display:inline-block;margin:2px 12px 2px 0;font-size:0.85em">'
                f'<input type="checkbox" class="puzzle-cb" data-category="{p.category.value}" value="{html.escape(p.id)}"> '
                f'{html.escape(p.id)} '
                f'<span style="color:{diff_color};font-size:0.75em">D{p.difficulty.value}</span>'
                f'</label>'
            )
        puzzle_checkboxes += '</div>'

    repr_checkboxes = ""
    for rname in ["list", "ascii_symbol", "bounding_box", "row_based", "hybrid", "coord_only", "chunked"]:
        checked = "checked" if rname in ("list", "bounding_box", "row_based", "hybrid") else ""
        repr_checkboxes += (
            f'<label style="display:inline-block;margin-right:12px;font-size:0.85em">'
            f'<input type="checkbox" class="repr-cb" value="{rname}" {checked}> {rname}'
            f'</label>'
        )

    body += f"""
    <h2 style="margin-bottom:16px">Dispatch Eval Run</h2>
    <div class="card">
        <div class="card-body">
            <div style="margin-bottom:12px">
                <label style="color:var(--text-dim)">Model</label><br>
                <input type="text" id="modelInput" value="{html.escape(default_model)}"
                    placeholder="e.g. zai-glm-4.7"
                    style="background:var(--surface2);color:var(--text);border:1px solid var(--border);padding:8px 12px;border-radius:4px;width:300px;font-size:0.9em">
            </div>
            <div style="margin-bottom:12px">
                <label style="color:var(--text-dim)">Puzzles</label>
                <span style="margin-left:12px">
                    <a href="#" onclick="selectAll(true);return false" style="color:var(--accent);font-size:0.8em">Select All</a> |
                    <a href="#" onclick="selectAll(false);return false" style="color:var(--accent);font-size:0.8em">Deselect All</a>
                </span>
                <div style="margin-top:6px;max-height:300px;overflow-y:auto;padding:8px;background:var(--surface2);border-radius:6px">
                    {puzzle_checkboxes}
                </div>
            </div>
            <div style="margin-bottom:12px">
                <label style="color:var(--text-dim)">Representations</label><br>
                <div style="margin-top:4px">{repr_checkboxes}</div>
            </div>
            <button onclick="dispatchEval()" style="background:var(--accent);color:#000;border:none;padding:10px 24px;border-radius:6px;font-weight:bold;cursor:pointer;font-size:0.9em">
                Run Eval
            </button>
            <span id="dispatchStatus" style="margin-left:12px;font-size:0.85em"></span>
        </div>
    </div>
    """

    # Active/recent jobs
    if jobs:
        body += '<h2 style="margin:24px 0 16px">Jobs</h2>'
        for jid, job in sorted(jobs.items(), key=lambda x: -x[1].started_at):
            status_color = {"running": "var(--accent)", "completed": "var(--success)", "failed": "var(--fail)"}.get(job.status, "var(--text-dim)")
            body += f"""<div class="card">
                <div class="card-header" onclick="this.nextElementSibling.classList.toggle('collapsed')">
                    <h3>{html.escape(jid)} &mdash; {', '.join(job.puzzle_ids[:5])}{'...' if len(job.puzzle_ids) > 5 else ''}</h3>
                    <div>
                        <span class="badge" style="background:{status_color};color:#000">{job.status}</span>
                        <span style="font-size:0.8em;color:var(--text-dim);margin-left:8px">{job.elapsed:.0f}s</span>
                    </div>
                </div>
                <div class="card-body{'collapsed' if job.status == 'completed' else ''}">
                    <div style="font-size:0.8em;color:var(--text-dim);margin-bottom:4px">
                        Model: {html.escape(job.model)} | Reps: {', '.join(job.representations)}
                    </div>
                    <pre id="job-output-{html.escape(jid)}" style="max-height:400px;overflow-y:auto">{html.escape(chr(10).join(job.output_lines[-50:]))}</pre>
                </div>
            </div>"""

    body += """
<script>
function selectAll(checked) {
    document.querySelectorAll('.puzzle-cb').forEach(cb => cb.checked = checked);
}
function toggleCategory(cat) {
    const cbs = document.querySelectorAll(`.puzzle-cb[data-category="${cat}"]`);
    const allChecked = Array.from(cbs).every(cb => cb.checked);
    cbs.forEach(cb => cb.checked = !allChecked);
}
function dispatchEval() {
    const model = document.getElementById('modelInput').value.trim();
    const puzzleIds = Array.from(document.querySelectorAll('.puzzle-cb:checked')).map(cb => cb.value);
    const representations = Array.from(document.querySelectorAll('.repr-cb:checked')).map(cb => cb.value);
    const status = document.getElementById('dispatchStatus');

    if (!model) { status.textContent = 'Please enter a model name'; status.style.color = 'var(--fail)'; return; }
    if (!puzzleIds.length) { status.textContent = 'Select at least one puzzle'; status.style.color = 'var(--fail)'; return; }
    if (!representations.length) { status.textContent = 'Select at least one representation'; status.style.color = 'var(--fail)'; return; }

    status.textContent = 'Dispatching...';
    status.style.color = 'var(--accent)';

    fetch('/api/dispatch', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({puzzle_ids: puzzleIds, model: model, representations: representations}),
    })
    .then(r => r.json())
    .then(data => {
        if (data.error) {
            status.textContent = 'Error: ' + data.error;
            status.style.color = 'var(--fail)';
        } else {
            status.textContent = 'Dispatched: ' + data.job_id;
            status.style.color = 'var(--success)';
            // Reload after short delay to show the job
            setTimeout(() => location.reload(), 1500);
        }
    })
    .catch(e => {
        status.textContent = 'Request failed: ' + e;
        status.style.color = 'var(--fail)';
    });
}
// Auto-refresh running jobs
setInterval(() => {
    fetch('/api/jobs').then(r => r.json()).then(jobs => {
        for (const [jid, job] of Object.entries(jobs)) {
            const el = document.getElementById('job-output-' + jid);
            if (el && job.status === 'running') {
                el.textContent = job.output;
                el.scrollTop = el.scrollHeight;
            }
        }
    }).catch(() => {});
}, 3000);
</script>
</div></body></html>"""
    return body


class EvalJob:
    """Tracks a dispatched eval run."""
    def __init__(self, job_id: str, puzzle_ids: List[str], model: str, representations: List[str]):
        self.job_id = job_id
        self.puzzle_ids = puzzle_ids
        self.model = model
        self.representations = representations
        self.status = "running"  # running, completed, failed
        self.started_at = time.time()
        self.finished_at: Optional[float] = None
        self.output_lines: List[str] = []
        self.process: Optional[subprocess.Popen] = None

    @property
    def elapsed(self) -> float:
        end = self.finished_at or time.time()
        return end - self.started_at

    def to_dict(self) -> dict:
        return {
            "job_id": self.job_id,
            "puzzle_ids": self.puzzle_ids,
            "model": self.model,
            "representations": self.representations,
            "status": self.status,
            "elapsed": round(self.elapsed, 1),
            "output": "\n".join(self.output_lines[-100:]),
        }


class PuzzleServer:
    """Holds puzzle state and serves pages."""

    def __init__(self, seed: int = 42, count: int = 3, results_dir: str = ".fle/spatial_eval",
                 default_model: str = ""):
        self.generator = PuzzleGenerator(seed=seed)
        self.seed = seed
        self.count = count
        self.puzzles = self.generator.generate_balanced_set(count_per_category=count)
        self.formatters = ALL_FORMATTERS
        self.results_dir = Path(results_dir)
        self.puzzle_map = {p.id: p for p in self.puzzles}
        self.default_model = default_model
        self.jobs: Dict[str, EvalJob] = {}
        self._job_counter = 0

    def dispatch_eval(self, puzzle_ids: List[str], model: str, representations: List[str]) -> EvalJob:
        """Dispatch an eval run as a subprocess."""
        self._job_counter += 1
        job_id = f"job_{self._job_counter:03d}"

        job = EvalJob(
            job_id=job_id,
            puzzle_ids=puzzle_ids,
            model=model,
            representations=representations,
        )
        self.jobs[job_id] = job

        cmd = [
            sys.executable, "-m", "spatial_puzzle_eval.cli", "run",
            "--model", model,
            "--seed", str(self.seed),
            "--count", str(self.count),
            "--puzzle-id", *puzzle_ids,
            "--representations", *representations,
            "--output-dir", str(self.results_dir),
            "--output-file", f"results_{job_id}.json",
            "-v",
        ]

        def run_process():
            try:
                job.output_lines.append(f"$ {' '.join(cmd)}")
                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    bufsize=1,
                )
                job.process = proc
                for line in proc.stdout:
                    job.output_lines.append(line.rstrip())
                proc.wait()
                if proc.returncode == 0:
                    job.status = "completed"
                else:
                    job.status = "failed"
                    job.output_lines.append(f"Process exited with code {proc.returncode}")
            except Exception as e:
                job.status = "failed"
                job.output_lines.append(f"Error: {e}")
            finally:
                job.finished_at = time.time()

        thread = threading.Thread(target=run_process, daemon=True)
        thread.start()
        return job

    def handle(self, path: str, query: Dict) -> tuple[int, str, str]:
        """Returns (status_code, content_type, body)."""
        if path == "/" or path == "/puzzles":
            return 200, "text/html", build_puzzles_page(self.puzzles, self.formatters)
        elif path == "/results":
            all_dirs = _discover_result_dirs(self.results_dir)
            # Allow ?dir= to switch runs
            chosen_dir = query.get("dir", [None])[0]
            active_dir = Path(chosen_dir) if chosen_dir else (all_dirs[0] if all_dirs else self.results_dir)
            return 200, "text/html", build_results_page(active_dir, all_dirs=all_dirs, puzzle_map=self.puzzle_map)
        elif path.startswith("/puzzle/"):
            pid = path[len("/puzzle/"):]
            puzzle = self.puzzle_map.get(pid)
            if puzzle:
                return 200, "text/html", build_puzzle_detail_page(puzzle, self.formatters)
            return 404, "text/html", "<h1>Puzzle not found</h1>"
        elif path == "/dispatch":
            return 200, "text/html", build_dispatch_page(
                self.puzzles, self.default_model, self.jobs
            )
        elif path == "/api/puzzles":
            data = [p.to_dict() for p in self.puzzles]
            return 200, "application/json", json.dumps(data, indent=2)
        elif path == "/api/results":
            results_path = self.results_dir / "results.json"
            if results_path.exists():
                return 200, "application/json", results_path.read_text()
            return 404, "application/json", '{"error": "no results"}'
        elif path == "/api/jobs":
            data = {jid: j.to_dict() for jid, j in self.jobs.items()}
            return 200, "application/json", json.dumps(data, indent=2)
        elif path.startswith("/api/job/"):
            jid = path[len("/api/job/"):]
            job = self.jobs.get(jid)
            if job:
                return 200, "application/json", json.dumps(job.to_dict(), indent=2)
            return 404, "application/json", '{"error": "job not found"}'
        return 404, "text/html", "<h1>404 Not Found</h1>"

    def handle_post(self, path: str, body: dict) -> tuple[int, str, str]:
        """Handle POST requests."""
        if path == "/api/dispatch":
            puzzle_ids = body.get("puzzle_ids", [])
            model = body.get("model", self.default_model)
            representations = body.get("representations", ["list", "bounding_box", "row_based", "hybrid"])

            if not model:
                return 400, "application/json", '{"error": "no model specified"}'
            if not puzzle_ids:
                return 400, "application/json", '{"error": "no puzzle_ids specified"}'

            # Validate puzzle IDs
            invalid = [pid for pid in puzzle_ids if pid not in self.puzzle_map]
            if invalid:
                return 400, "application/json", json.dumps({
                    "error": f"unknown puzzle IDs: {invalid}",
                    "available": list(self.puzzle_map.keys()),
                })

            job = self.dispatch_eval(puzzle_ids, model, representations)
            return 200, "application/json", json.dumps({"job_id": job.job_id, "status": "running"})

        return 404, "application/json", '{"error": "not found"}'


_server_instance: Optional[PuzzleServer] = None


class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        status, content_type, body = _server_instance.handle(parsed.path, query)
        self.send_response(status)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode("utf-8"))

    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(content_length).decode("utf-8") if content_length else "{}"
        try:
            body = json.loads(raw)
        except json.JSONDecodeError:
            body = {}
        parsed = urlparse(self.path)
        status, content_type, resp = _server_instance.handle_post(parsed.path, body)
        self.send_response(status)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.end_headers()
        self.wfile.write(resp.encode("utf-8"))

    def log_message(self, fmt, *args):
        # Quieter logging
        pass


def main():
    global _server_instance

    import os
    from dotenv import load_dotenv
    load_dotenv()

    parser = argparse.ArgumentParser(description="Spatial puzzle viewer server")
    parser.add_argument("--port", type=int, default=8420, help="Port to serve on")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for puzzle generation")
    parser.add_argument("--count", type=int, default=3, help="Puzzles per category")
    parser.add_argument("--results-dir", default=".fle/spatial_eval", help="Directory with results.json")
    parser.add_argument("--model", default="", help="Default model for eval dispatch (or set FLE_DEFAULT_MODEL env)")
    args = parser.parse_args()

    default_model = args.model or os.getenv("FLE_DEFAULT_MODEL", "")

    _server_instance = PuzzleServer(
        seed=args.seed,
        count=args.count,
        results_dir=args.results_dir,
        default_model=default_model,
    )

    print(f"Generated {len(_server_instance.puzzles)} puzzles")
    print(f"Results dir: {args.results_dir}")
    print(f"\nServing at http://localhost:{args.port}")
    print(f"  Puzzles:  http://localhost:{args.port}/")
    print(f"  Results:  http://localhost:{args.port}/results")
    print(f"\nPress Ctrl+C to stop")

    server = HTTPServer(("0.0.0.0", args.port), RequestHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down")
        server.shutdown()


if __name__ == "__main__":
    main()
