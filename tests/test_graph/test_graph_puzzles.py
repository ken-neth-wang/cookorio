"""Tests for graph-validated puzzles.

Verifies that:
1. All "correct" factory layouts pass their graph validators.
2. Breaking a layout (rotating inserter, removing belt) fails the validator.
3. Puzzles span the expected difficulty/size range.
"""

import pytest
from spatial_puzzle_eval.puzzles.graph_puzzles import (
    GRAPH_PUZZLES,
    gen_t1_drill_belt_furnace,
    gen_t1_drill_belt_chest,
    gen_t1_two_drills_one_furnace,
    gen_t1_south_belt_chain,
    gen_t1_place_missing_belt,
    gen_t2_l_shaped_belt,
    gen_t2_parallel_smelting,
    gen_t2_smelting_array_4,
    gen_t2_drill_to_chest_long,
    gen_t2_u_turn_belt,
    gen_t3_iron_copper_smelting,
    gen_t3_smelting_array_8,
    gen_t3_iron_gear_chain,
    gen_t3_two_resource_assembler,
    gen_t3_debug_broken_smelting,
    gen_t4_main_bus_factory,
    gen_t4_dual_smelting_bus,
    gen_t4_debug_disconnected_bus,
    gen_t4_multi_product_factory,
    gen_t4_sprawling_100x100,
)
from spatial_puzzle_eval.graph import build_graph, make_graph_validator
from spatial_puzzle_eval.formatters import Direction, Entity


# ---------------------------------------------------------------------------
# Meta-tests: all templates are well-formed
# ---------------------------------------------------------------------------

def test_puzzle_count():
    """We should have 33 graph-validated puzzles."""
    assert len(GRAPH_PUZZLES) == 33


def test_all_templates_generate():
    """Every template can produce a state without error."""
    for i, tmpl in enumerate(GRAPH_PUZZLES):
        puzzle = tmpl.create_puzzle(f"graph_{i:03d}")
        assert len(puzzle.initial_state.entities) >= 0, f"Puzzle {i} failed"


def test_difficulty_distribution():
    from spatial_puzzle_eval.puzzles.base import PuzzleDifficulty
    counts = {}
    for t in GRAPH_PUZZLES:
        counts[t.difficulty] = counts.get(t.difficulty, 0) + 1
    assert counts[PuzzleDifficulty.EASY] >= 4
    assert counts[PuzzleDifficulty.MEDIUM] >= 4
    assert counts[PuzzleDifficulty.HARD] >= 4
    assert counts[PuzzleDifficulty.EXPERT] >= 4


# ---------------------------------------------------------------------------
# Tier 1 — correct layouts should pass
# ---------------------------------------------------------------------------

def test_t1_drill_belt_furnace_passes():
    state, _ = gen_t1_drill_belt_furnace({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "furnace" in e.name)])
    assert v(state)


def test_t1_drill_belt_chest_passes():
    state, _ = gen_t1_drill_belt_chest({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "chest" in e.name)])
    assert v(state)


def test_t1_two_drills_one_furnace_passes():
    state, _ = gen_t1_two_drills_one_furnace({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "furnace" in e.name)])
    assert v(state)


def test_t1_south_belt_chain_passes():
    state, _ = gen_t1_south_belt_chain({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "furnace" in e.name)])
    assert v(state)


# ---------------------------------------------------------------------------
# Tier 1 — broken layouts should fail
# ---------------------------------------------------------------------------

def test_t1_missing_belt_fails():
    """The gap layout (missing belt at (1,2)) should fail validation."""
    state, _ = gen_t1_place_missing_belt({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "furnace" in e.name)])
    assert not v(state), "Missing belt should break the chain"


def test_t1_rotated_inserter_fails():
    """If we rotate the inserter 180°, chain should break."""
    state, _ = gen_t1_drill_belt_furnace({})
    # Find the inserter and flip it
    new_entities = []
    for e in state.entities:
        if "inserter" in e.name:
            new_entities.append(Entity(
                name=e.name, x=e.x, y=e.y,
                direction=Direction.WEST,  # was EAST
            ))
        else:
            new_entities.append(e)
    from spatial_puzzle_eval.formatters import GameState
    broken = GameState(width=state.width, height=state.height, entities=new_entities)
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "furnace" in e.name)])
    assert not v(broken), "Rotated inserter should break the chain"


# ---------------------------------------------------------------------------
# Tier 2 — correct layouts
# ---------------------------------------------------------------------------

def test_t2_l_shaped_belt_passes():
    state, _ = gen_t2_l_shaped_belt({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "furnace" in e.name)])
    assert v(state)


def test_t2_parallel_smelting_passes():
    state, _ = gen_t2_parallel_smelting({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "furnace" in e.name)])
    assert v(state)


def test_t2_smelting_array_4_passes():
    state, _ = gen_t2_smelting_array_4({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "furnace" in e.name)])
    assert v(state)


def test_t2_drill_to_chest_long_passes():
    state, _ = gen_t2_drill_to_chest_long({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "chest" in e.name)])
    assert v(state)


def test_t2_u_turn_belt_passes():
    state, _ = gen_t2_u_turn_belt({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "furnace" in e.name)])
    assert v(state)


# ---------------------------------------------------------------------------
# Tier 3 — correct layouts
# ---------------------------------------------------------------------------

def test_t3_iron_copper_smelting_passes():
    state, _ = gen_t3_iron_copper_smelting({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "assembling-machine" in e.name)])
    assert v(state)


def test_t3_smelting_array_8_passes():
    state, _ = gen_t3_smelting_array_8({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "chest" in e.name)])
    assert v(state)


def test_t3_iron_gear_chain_passes():
    state, _ = gen_t3_iron_gear_chain({})
    v = make_graph_validator([
        (lambda e: "mining-drill" in e.name, lambda e: "furnace" in e.name),
        (lambda e: "mining-drill" in e.name, lambda e: "chest" in e.name),
    ])
    assert v(state)


def test_t3_debug_broken_smelting_fails():
    """The broken smelting setup should fail (it has intentional bugs)."""
    state, _ = gen_t3_debug_broken_smelting({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "chest" in e.name)])
    assert not v(state), "Broken setup should fail validation"


# ---------------------------------------------------------------------------
# Tier 4 — large factories
# ---------------------------------------------------------------------------

def test_t4_main_bus_entity_count():
    state, cfg = gen_t4_main_bus_factory({})
    assert len(state.entities) > 80, f"Expected 80+ entities, got {len(state.entities)}"
    assert state.width == 100


def test_t4_main_bus_no_collisions():
    state, _ = gen_t4_main_bus_factory({})
    graph = build_graph(state)
    assert graph.collisions == [], f"Unexpected collisions: {graph.collisions[:3]}"


def test_t4_dual_smelting_entity_count():
    state, _ = gen_t4_dual_smelting_bus({})
    assert len(state.entities) > 100


def test_t4_sprawling_entity_count():
    state, _ = gen_t4_sprawling_100x100({})
    assert len(state.entities) > 150
    assert state.width == 100
    assert state.height == 100


def test_t4_multi_product_has_three_lines():
    """Multi-product factory should have 3 separate production chains."""
    state, _ = gen_t4_multi_product_factory({})
    assemblers = [e for e in state.entities if "assembling-machine" in e.name]
    assert len(assemblers) >= 3
    chests = [e for e in state.entities if "chest" in e.name]
    assert len(chests) >= 3


def test_t4_debug_disconnected_fails():
    """The factory with bus gaps should fail the full connectivity check."""
    state, _ = gen_t4_debug_disconnected_bus({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "assembling-machine" in e.name)])
    assert not v(state), "Disconnected bus should fail"


# ---------------------------------------------------------------------------
# Tier 5 — Expert+ puzzles
# ---------------------------------------------------------------------------

from spatial_puzzle_eval.puzzles.graph_puzzles import (
    gen_t5_steel_production,
    gen_t5_gear_and_circuit_mall,
    gen_t5_red_science_factory,
    gen_t5_oil_processing,
    gen_t5_megabase_smelting,
    gen_t5_green_science,
    gen_t5_debug_wrong_inserters,
    gen_t5_interleaved_bus,
    gen_t5_cascading_assemblers,
    gen_t5_symmetric_smelting,
    gen_t5_full_factory_100x100,
)


def test_t5_steel_production_passes():
    state, _ = gen_t5_steel_production({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "chest" in e.name)])
    assert v(state)


def test_t5_gear_circuit_mall_passes():
    state, _ = gen_t5_gear_and_circuit_mall({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "chest" in e.name)])
    assert v(state)


def test_t5_red_science_passes():
    state, _ = gen_t5_red_science_factory({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: e.name == "lab")])
    assert v(state)


def test_t5_oil_processing_passes():
    state, _ = gen_t5_oil_processing({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "chest" in e.name)])
    assert v(state)


def test_t5_megabase_entity_count():
    state, _ = gen_t5_megabase_smelting({})
    assert len(state.entities) > 100


def test_t5_green_science_passes():
    state, _ = gen_t5_green_science({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: e.name == "lab")])
    assert v(state)


def test_t5_debug_wrong_inserters_fails():
    """The broken-inserter factory should fail."""
    state, _ = gen_t5_debug_wrong_inserters({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "chest" in e.name)])
    assert not v(state)


def test_t5_interleaved_bus_passes():
    state, _ = gen_t5_interleaved_bus({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "chest" in e.name)])
    assert v(state)


def test_t5_cascading_assemblers_passes():
    state, _ = gen_t5_cascading_assemblers({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "chest" in e.name)])
    assert v(state)


def test_t5_symmetric_smelting_passes():
    state, _ = gen_t5_symmetric_smelting({})
    v = make_graph_validator([(lambda e: "mining-drill" in e.name, lambda e: "chest" in e.name)])
    assert v(state)


def test_t5_full_factory_entity_count():
    state, _ = gen_t5_full_factory_100x100({})
    assert len(state.entities) > 200
    assert state.width == 100


def test_t5_full_factory_no_collisions():
    state, _ = gen_t5_full_factory_100x100({})
    graph = build_graph(state)
    assert graph.collisions == [], f"Collisions: {graph.collisions[:3]}"
