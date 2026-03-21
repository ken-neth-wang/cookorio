# Cookorio — Spatial Puzzle Eval

A diagnostic framework for spatial reasoning in LLM agents, using Factorio as the testbed.

## Quick Start

```bash
# Run tests
uv run pytest tests/ -v

# View puzzles (no LLM needed)
uv run python -m spatial_puzzle_eval.cli view

# Start web server
uv run python -m spatial_puzzle_eval.server
# Open http://localhost:8420

# Run eval with LLM
export ZAI_API_KEY=xxx
uv run python -m spatial_puzzle_eval.cli run --model zai-glm-4.7
```

## Key Files

| File | Purpose |
|------|---------|
| `spatial_puzzle_eval/cli.py` | Command-line interface |
| `spatial_puzzle_eval/server.py` | Web UI for viewing puzzles/results |
| `spatial_puzzle_eval/runner.py` | Eval runner with mock environment |
| `spatial_puzzle_eval/formatters.py` | State → text representations |
| `spatial_puzzle_eval/puzzles/` | Puzzle templates & generator |
| `spatial_puzzle_eval/graph/` | Item-flow graph validator |
| `spatial_puzzle_eval/llm.py` | Standalone LLM caller |
| `tests/` | Test suite (90 tests) |

## Puzzle Categories

| Category | What it tests | Difficulty |
|----------|---------------|------------|
| `reading` | Extract info from representation | Easy |
| `adjacency` | Place entities adjacent to others | Easy |
| `io` | Drill output, furnace I/O, inserter reach | Easy-Medium |
| `underground` | Underground belt distance rules | Medium |
| `power` | Pole coverage & wire reach | Medium |
| `path` | Build connections, avoid obstacles | Medium |
| `layout` | Design with constraints | Medium-Hard |
| `debugging` | Identify problems in setups | Medium-Hard |
| `multistep` | Combine multiple skills | Hard |
| `graph` | Full item-flow connectivity validation | Easy-Expert |

## Representations Tested

| Format | Description | Token Efficiency |
|--------|-------------|------------------|
| `list` | Simple entity list | High |
| `bounding_box` | Entities with bbox coords | Medium |
| `row_based` | Grid rows with symbols | Medium |
| `ascii_symbol` | ASCII art map | Low |
| `hybrid` | List + spatial hints | Medium |
| `chunked` | Chunked grid | Variable |

## Graph Validator

The `spatial_puzzle_eval/graph/` package builds a directed item-flow graph
from factory layouts and validates connectivity. Used by graph puzzles to
check "would this factory actually work?" rather than just checking entity
existence.

```python
from spatial_puzzle_eval.graph import make_graph_validator

validator = make_graph_validator([
    (lambda e: "mining-drill" in e.name, lambda e: "furnace" in e.name),
])
assert validator(game_state)
```

## Running Evaluations

```bash
# Specific puzzles
uv run python -m spatial_puzzle_eval.cli run --model zai-glm-4.7 --puzzle-id reading_000

# Specific categories
uv run python -m spatial_puzzle_eval.cli run --model zai-glm-4.7 --category reading io

# Parallel
uv run python -m spatial_puzzle_eval.cli run --model zai-glm-4.7 --parallel 4
```

## Verification

```bash
uv run pytest tests/ -v
```

All 90 tests should pass.

## Roadmap

See [ROADMAP.md](ROADMAP.md) for the full project plan.
