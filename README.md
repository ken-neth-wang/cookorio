# Cookorio — Spatial Puzzle Eval

A toolkit for evaluating LLM spatial reasoning using Factorio-style puzzle tasks.

## What This Tests

This project tests whether different spatial representations help LLMs reason about placing entities (drills, belts, furnaces, etc.) on a 2D grid. The core question: **if you show an LLM the game state as an ASCII grid vs. an entity list vs. bounding boxes, does it place entities more correctly?**

## Installation

```bash
pip install -e .
# or with uv:
uv pip install -e .
```

## Quick Start

### View Puzzles (No LLM needed)

```bash
uv run python -m spatial_puzzle_eval.cli view

# Start web server to browse puzzles
uv run python -m spatial_puzzle_eval.server
# Then open http://localhost:8420
```

### Run Evaluation with LLM

```bash
export ZAI_API_KEY=xxx  # or OPENAI_API_KEY, etc.

uv run python -m spatial_puzzle_eval.cli run --model zai-glm-4.7

# Specific puzzles or categories
uv run python -m spatial_puzzle_eval.cli run --model zai-glm-4.7 --puzzle-id reading_000 io_001
uv run python -m spatial_puzzle_eval.cli run --model zai-glm-4.7 --category reading io

# Parallel LLM calls
uv run python -m spatial_puzzle_eval.cli run --model zai-glm-4.7 --parallel 4
```

### Run Tests

```bash
uv run pytest tests/ -v
```

## Puzzle Categories

| Category | What it tests |
|----------|---------------|
| `reading` | Extract info from representation (count entities, find position) |
| `adjacency` | Reason about nearby tiles, place adjacent |
| `path` | Build connections, avoid obstacles |
| `layout` | Design layouts with constraints |
| `debugging` | Identify problems in existing setups |
| `io` | Understand drill output, furnace I/O, inserter reach |
| `underground` | Underground belt distance rules |
| `power` | Power pole coverage and wire reach |
| `multistep` | Combine multiple skills |
| `graph` | Full item-flow connectivity validation (Easy → Expert) |

## Representations Tested

- `list` — Simple list of entities with positions
- `bounding_box` — Entities with bounding box coordinates
- `row_based` — Grid rows with entity symbols
- `ascii_symbol` — ASCII art map
- `hybrid` — List + spatial hints
- `chunked` — Chunked grid representation

## Project Structure

```
cookorio/
├── spatial_puzzle_eval/       # Main Python package
│   ├── cli.py                 # Command-line interface
│   ├── server.py              # Web server for browsing puzzles
│   ├── runner.py              # Evaluation runner
│   ├── formatters.py          # State → text formatters
│   ├── graph/                 # Item-flow graph validator
│   └── puzzles/               # Puzzle templates & generator
├── tests/                     # Test suite (90 tests)
├── docs/                      # Design docs & learnings
├── pyproject.toml
└── ROADMAP.md                 # Project plan
```

## Model Configuration

The LLM caller supports multiple providers via prefixes:

- `zai-*` → Z.ai API (requires `ZAI_API_KEY`)
- `openai-*` → OpenAI API (requires `OPENAI_API_KEY`)
- `deepseek-*` → DeepSeek API (requires `DEEPSEEK_API_KEY`)

## License

MIT
