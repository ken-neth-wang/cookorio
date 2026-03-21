"""Graph-validated puzzles — from simple drill→furnace to 100×100 multi-zone factories.

Every puzzle here uses `make_graph_validator` so the validator checks actual
item-flow connectivity, not just "does the entity exist."

Progression:
  Tier 1 (EASY)      — 20×20, single chain, 5-10 entities
  Tier 2 (MEDIUM)    — 30×30, turns + sideloads, 10-20 entities
  Tier 3 (HARD)      — 50×50, multi-resource, 30-60 entities
  Tier 4 (EXPERT)    — 100×100, full factory, 80-200 entities
  Debugging variants — broken factories the agent must fix
"""

from typing import Tuple
from ..formatters import GameState, Entity, Direction
from .base import PuzzleTemplate, PuzzleCategory, PuzzleDifficulty
from ..graph import make_graph_validator


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _belt_line(x_start, y, length, direction=Direction.EAST):
    """Create a horizontal belt line."""
    dx, dy = {
        Direction.EAST: (1, 0), Direction.WEST: (-1, 0),
        Direction.SOUTH: (0, 1), Direction.NORTH: (0, -1),
    }[direction]
    return [
        Entity(name="transport-belt", x=x_start + i * dx, y=y + i * dy, direction=direction)
        for i in range(length)
    ]


def _drill(x, y, d, kind="burner-mining-drill"):
    size = 2 if "burner" in kind else 3
    return Entity(name=kind, x=x, y=y, width=size, height=size, direction=d)


def _furnace(x, y, kind="stone-furnace"):
    return Entity(name=kind, x=x, y=y, width=2, height=2)


def _inserter(x, y, d):
    return Entity(name="inserter", x=x, y=y, direction=d)


def _chest(x, y, kind="iron-chest"):
    return Entity(name=kind, x=x, y=y)


def _assembler(x, y):
    return Entity(name="assembling-machine-1", x=x, y=y, width=3, height=3)


def _ore(x, y, w, h, kind="iron-ore"):
    return Entity(name=kind, x=x, y=y, width=w, height=h)


# ═══════════════════════════════════════════════════════════════════════════
# TIER 1 — EASY (20×20, single chain)
# ═══════════════════════════════════════════════════════════════════════════

def gen_t1_drill_belt_furnace(config: dict) -> Tuple[GameState, dict]:
    """Minimal: drill → 3 belts → inserter → furnace (already built, verify flow)."""
    entities = [
        _ore(0, 0, 4, 3),
        _drill(0, 0, Direction.SOUTH),
        *_belt_line(0, 2, 3),
        _inserter(3, 2, Direction.EAST),
        _furnace(4, 2),
    ]
    return GameState(width=20, height=20, entities=entities), config


def gen_t1_drill_belt_chest(config: dict) -> Tuple[GameState, dict]:
    """Drill → belt → inserter → chest."""
    entities = [
        _ore(2, 0, 4, 3),
        _drill(2, 0, Direction.SOUTH),
        *_belt_line(2, 2, 4),
        _inserter(6, 2, Direction.EAST),
        _chest(7, 2),
    ]
    return GameState(width=20, height=20, entities=entities), config


def gen_t1_two_drills_one_furnace(config: dict) -> Tuple[GameState, dict]:
    """Two drills feed the same belt line into one furnace."""
    entities = [
        _ore(0, 0, 8, 5),
        _drill(0, 0, Direction.SOUTH),  # output at (0,2)
        _drill(3, 0, Direction.SOUTH),  # output at (3,2)
        # Continuous belt from (0,2) to (5,2)
        *_belt_line(0, 2, 6),
        _inserter(6, 2, Direction.EAST),
        _furnace(7, 2),
    ]
    return GameState(width=20, height=20, entities=entities), config


def gen_t1_south_belt_chain(config: dict) -> Tuple[GameState, dict]:
    """Drill facing east, belt goes south, inserter feeds furnace."""
    entities = [
        _ore(3, 0, 4, 3),
        _drill(3, 0, Direction.EAST),
        # drill output at (5, 0)
        Entity(name="transport-belt", x=5, y=0, direction=Direction.SOUTH),
        Entity(name="transport-belt", x=5, y=1, direction=Direction.SOUTH),
        Entity(name="transport-belt", x=5, y=2, direction=Direction.SOUTH),
        Entity(name="transport-belt", x=5, y=3, direction=Direction.SOUTH),
        _inserter(5, 4, Direction.SOUTH),
        _furnace(5, 5),
    ]
    return GameState(width=20, height=20, entities=entities), config


def gen_t1_place_missing_belt(config: dict) -> Tuple[GameState, dict]:
    """Everything built except a gap — agent must place one belt."""
    entities = [
        _ore(0, 0, 4, 3),
        _drill(0, 0, Direction.SOUTH),
        Entity(name="transport-belt", x=0, y=2, direction=Direction.EAST),
        # GAP at (1, 2)
        Entity(name="transport-belt", x=2, y=2, direction=Direction.EAST),
        Entity(name="transport-belt", x=3, y=2, direction=Direction.EAST),
        _inserter(4, 2, Direction.EAST),
        _furnace(5, 2),
    ]
    return GameState(width=20, height=20, entities=entities), {
        **config,
        "gap_x": 1, "gap_y": 2,
    }


def gen_t1_place_inserter(config: dict) -> Tuple[GameState, dict]:
    """Belt line ends at furnace but inserter is missing."""
    entities = [
        _ore(0, 0, 4, 3),
        _drill(0, 0, Direction.SOUTH),
        *_belt_line(0, 2, 5),
        # no inserter at (5, 2)
        _furnace(6, 2),
    ]
    return GameState(width=20, height=20, entities=entities), {
        **config,
        "inserter_x": 5, "inserter_y": 2,
    }


# ═══════════════════════════════════════════════════════════════════════════
# TIER 2 — MEDIUM (30×30, turns and multiple chains)
# ═══════════════════════════════════════════════════════════════════════════

def gen_t2_l_shaped_belt(config: dict) -> Tuple[GameState, dict]:
    """Drill → east belts → turn south → inserter → furnace."""
    entities = [
        _ore(0, 0, 4, 3),
        _drill(0, 0, Direction.SOUTH),
        *_belt_line(0, 2, 5),
        # turn south at (4,2)
        Entity(name="transport-belt", x=5, y=2, direction=Direction.SOUTH),
        Entity(name="transport-belt", x=5, y=3, direction=Direction.SOUTH),
        Entity(name="transport-belt", x=5, y=4, direction=Direction.SOUTH),
        _inserter(5, 5, Direction.SOUTH),
        _furnace(5, 6),
    ]
    return GameState(width=30, height=30, entities=entities), config


def gen_t2_parallel_smelting(config: dict) -> Tuple[GameState, dict]:
    """Two parallel drill→belt→furnace lines side by side."""
    entities = [
        _ore(0, 0, 6, 8),
        # Line 1
        _drill(0, 0, Direction.SOUTH),
        *_belt_line(0, 2, 4),
        _inserter(4, 2, Direction.EAST),
        _furnace(5, 2),
        # Line 2
        _drill(0, 5, Direction.SOUTH),
        *_belt_line(0, 7, 4),
        _inserter(4, 7, Direction.EAST),
        _furnace(5, 7),
    ]
    return GameState(width=30, height=30, entities=entities), config


def gen_t2_smelting_array_4(config: dict) -> Tuple[GameState, dict]:
    """4 furnaces fed by a single belt bus with inserters."""
    entities = [
        _ore(0, 0, 4, 3),
        _drill(0, 0, Direction.SOUTH),
        # main belt bus going south at x=0
        *[Entity(name="transport-belt", x=0, y=y, direction=Direction.SOUTH)
          for y in range(2, 14)],
        # 4 inserters at x=1 pulling from belt (pickup x=0) into furnaces (drop x=2)
        _inserter(1, 3, Direction.EAST), _furnace(2, 3),
        _inserter(1, 6, Direction.EAST), _furnace(2, 6),
        _inserter(1, 9, Direction.EAST), _furnace(2, 9),
        _inserter(1, 12, Direction.EAST), _furnace(2, 12),
    ]
    return GameState(width=30, height=30, entities=entities), config


def gen_t2_drill_to_chest_long(config: dict) -> Tuple[GameState, dict]:
    """Long belt run (15 tiles) drill→belt→inserter→chest."""
    entities = [
        _ore(0, 0, 4, 3),
        _drill(0, 0, Direction.SOUTH),
        *_belt_line(0, 2, 15),
        _inserter(15, 2, Direction.EAST),
        _chest(16, 2),
    ]
    return GameState(width=30, height=30, entities=entities), config


def gen_t2_u_turn_belt(config: dict) -> Tuple[GameState, dict]:
    """Belt makes a U-turn: east → south → west → inserter → furnace."""
    entities = [
        _ore(0, 0, 4, 3),
        _drill(0, 0, Direction.SOUTH),
        *_belt_line(0, 2, 8),
        # turn south at x=8
        *[Entity(name="transport-belt", x=8, y=y, direction=Direction.SOUTH)
          for y in range(2, 7)],
        # turn west at y=7
        *[Entity(name="transport-belt", x=x, y=7, direction=Direction.WEST)
          for x in range(8, 3, -1)],
        Entity(name="transport-belt", x=3, y=7, direction=Direction.WEST),
        # inserter at (2,7) picks from (3,7), drops at (1,7)
        _inserter(2, 7, Direction.WEST),
        # furnace at (0,6) is 2×2 → covers (0,6)-(1,7), drop tile (1,7) is inside
        _furnace(0, 6),
    ]
    return GameState(width=30, height=30, entities=entities), config


def gen_t2_build_smelting_line(config: dict) -> Tuple[GameState, dict]:
    """Ore patch and empty space — agent must build drill→belt→furnace."""
    entities = [
        _ore(2, 2, 6, 5),
    ]
    return GameState(width=30, height=30, entities=entities), config


# ═══════════════════════════════════════════════════════════════════════════
# TIER 3 — HARD (50×50, multi-resource + main bus)
# ═══════════════════════════════════════════════════════════════════════════

def gen_t3_iron_copper_smelting(config: dict) -> Tuple[GameState, dict]:
    """Separate iron and copper lines merging onto a main bus."""
    entities = [
        # Iron line (top)
        _ore(0, 0, 6, 4, "iron-ore"),
        _drill(0, 0, Direction.SOUTH),
        _drill(3, 0, Direction.SOUTH),
        *_belt_line(0, 2, 6),
        _inserter(6, 2, Direction.EAST),
        _furnace(7, 2),
        _inserter(9, 2, Direction.EAST),
        *_belt_line(10, 2, 5),

        # Copper line (bottom)
        _ore(0, 10, 6, 4, "copper-ore"),
        _drill(0, 10, Direction.SOUTH),
        _drill(3, 10, Direction.SOUTH),
        *_belt_line(0, 12, 6),
        _inserter(6, 12, Direction.EAST),
        _furnace(7, 12),
        _inserter(9, 12, Direction.EAST),
        *_belt_line(10, 12, 5),

        # Main bus (vertical)
        *[Entity(name="transport-belt", x=15, y=y, direction=Direction.SOUTH)
          for y in range(2, 20)],

        # Assembler
        _inserter(15, 20, Direction.SOUTH),
        _assembler(15, 21),
    ]
    return GameState(width=50, height=50, entities=entities), config


def gen_t3_smelting_array_8(config: dict) -> Tuple[GameState, dict]:
    """8-furnace smelting array with input belt, output belt, inserters.
    Layout per row:  belt(x=0) | inserter(x=1) | furnace(x=2,3) | inserter(x=4) | belt(x=5)
    """
    entities = [
        _ore(0, 0, 4, 3),
        _drill(0, 0, Direction.SOUTH),  # output at (0,2)
    ]
    # Input belt on left (going south) at x=0
    for y in range(2, 20):
        entities.append(Entity(name="transport-belt", x=0, y=y, direction=Direction.SOUTH))
    # 8 furnaces with inserters, spaced every 2 rows
    for i in range(8):
        row_y = 3 + i * 2
        entities.append(_inserter(1, row_y, Direction.EAST))   # picks from (0,row_y), drops at (2,row_y)
        entities.append(_furnace(2, row_y))                     # 2×2 at (2,row_y)-(3,row_y+1)
        entities.append(_inserter(4, row_y, Direction.EAST))   # picks from (3,row_y) inside furnace, drops at (5,row_y)
    # Output belt on right (going south) at x=5
    for y in range(3, 20):
        entities.append(Entity(name="transport-belt", x=5, y=y, direction=Direction.SOUTH))
    # Chest at end
    entities.append(_inserter(5, 20, Direction.SOUTH))
    entities.append(_chest(5, 21))

    return GameState(width=50, height=50, entities=entities), config


def gen_t3_iron_gear_chain(config: dict) -> Tuple[GameState, dict]:
    """Full chain: drill → furnace → assembler (gear wheels) → chest."""
    entities = [
        _ore(0, 0, 6, 4),
        _drill(0, 0, Direction.SOUTH),
        *_belt_line(0, 2, 5),
        _inserter(5, 2, Direction.EAST),
        _furnace(6, 2),
        _inserter(8, 2, Direction.EAST),
        *_belt_line(9, 2, 5),
        _inserter(14, 2, Direction.EAST),
        _assembler(15, 1),   # 3×3 at (15,1)-(17,3)
        _inserter(18, 2, Direction.EAST),
        *_belt_line(19, 2, 4),
        _inserter(23, 2, Direction.EAST),
        _chest(24, 2),
    ]
    return GameState(width=50, height=50, entities=entities), config


def gen_t3_two_resource_assembler(config: dict) -> Tuple[GameState, dict]:
    """Iron + copper plates feed into an assembler from two sides."""
    entities = [
        # Iron (from left)
        _ore(0, 8, 4, 3),
        _drill(0, 8, Direction.SOUTH),
        *_belt_line(0, 10, 8),
        _inserter(8, 10, Direction.EAST),
        _furnace(9, 10),
        _inserter(11, 10, Direction.EAST),
        *_belt_line(12, 10, 3),
        _inserter(15, 10, Direction.SOUTH),

        # Copper (from top)
        _ore(17, 0, 4, 3, "copper-ore"),
        _drill(17, 0, Direction.SOUTH),
        *[Entity(name="transport-belt", x=17, y=y, direction=Direction.SOUTH)
          for y in range(2, 8)],
        _inserter(17, 8, Direction.SOUTH),
        _furnace(17, 9),  # furnace at (17,9)-(18,10)
        _inserter(17, 11, Direction.SOUTH),  # picks from furnace, drops south
        *[Entity(name="transport-belt", x=17, y=y, direction=Direction.SOUTH)
          for y in range(12, 15)],
        # inserter from the right into assembler
        _inserter(17, 15, Direction.WEST),

        # Assembler at (15, 14), picking up from south and right
        _assembler(14, 14),

        # Output
        _inserter(14, 17, Direction.SOUTH),
        *[Entity(name="transport-belt", x=14, y=y, direction=Direction.SOUTH)
          for y in range(18, 22)],
        _inserter(14, 22, Direction.SOUTH),
        _chest(14, 23),
    ]
    return GameState(width=50, height=50, entities=entities), config


def gen_t3_debug_broken_smelting(config: dict) -> Tuple[GameState, dict]:
    """Smelting array with 3 bugs: wrong inserter direction, missing belt, collision."""
    entities = [
        _ore(0, 0, 6, 4),
        _drill(0, 0, Direction.SOUTH),
        *_belt_line(0, 2, 3),
        # BUG 1: gap at (3,2)
        Entity(name="transport-belt", x=4, y=2, direction=Direction.EAST),
        # BUG 2: inserter faces wrong way
        _inserter(5, 2, Direction.WEST),
        _furnace(6, 2),
        _inserter(8, 2, Direction.EAST),
        *_belt_line(9, 2, 3),
        _inserter(12, 2, Direction.EAST),
        _chest(13, 2),
    ]
    return GameState(width=50, height=50, entities=entities), {
        **config,
        "bugs": ["missing belt at (3,2)", "inserter at (5,2) faces WEST instead of EAST"],
    }


# ═══════════════════════════════════════════════════════════════════════════
# TIER 4 — EXPERT (100×100, full factories)
# ═══════════════════════════════════════════════════════════════════════════

def gen_t4_main_bus_factory(config: dict) -> Tuple[GameState, dict]:
    """Full main-bus factory: 4 drills → smelting → bus → 2 assemblers → chests."""
    entities = []

    # === Mining zone (top, y=0-8) ===
    entities.append(_ore(0, 0, 20, 6))
    for i in range(4):
        entities.append(_drill(i * 5, 0, Direction.SOUTH))

    # === Feeder belts from drills to smelting ===
    for i in range(4):
        dx = i * 5
        for y in range(2, 10):
            entities.append(Entity(name="transport-belt", x=dx, y=y, direction=Direction.SOUTH))

    # === Smelting zone (y=10-14) — 8 furnaces per line ===
    # Iron smelting on left
    for y_off in range(4):
        fx = 0
        fy = 10 + y_off * 3
        entities.append(_inserter(fx, fy, Direction.EAST))
        entities.append(_furnace(fx + 1, fy))
        entities.append(_inserter(fx + 3, fy, Direction.EAST))

    # Copper smelting on right
    entities.append(_ore(40, 0, 15, 6, "copper-ore"))
    for i in range(3):
        entities.append(_drill(40 + i * 5, 0, Direction.SOUTH))
    for i in range(3):
        dx = 40 + i * 5
        for y in range(2, 10):
            entities.append(Entity(name="transport-belt", x=dx, y=y, direction=Direction.SOUTH))
    for y_off in range(3):
        fx = 40
        fy = 10 + y_off * 3
        entities.append(_inserter(fx, fy, Direction.EAST))
        entities.append(_furnace(fx + 1, fy))
        entities.append(_inserter(fx + 3, fy, Direction.EAST))

    # === Main bus (y=25, going east, 80 tiles wide) ===
    for bus_lane in range(2):  # 2-lane bus
        for x in range(0, 80):
            entities.append(Entity(
                name="transport-belt", x=x, y=25 + bus_lane,
                direction=Direction.EAST,
            ))

    # === Smelter output → bus feeders ===
    # Iron drops onto bus (feeder stops 1 tile before bus, sideloads in)
    for y in range(22, 25):
        entities.append(Entity(name="transport-belt", x=4, y=y, direction=Direction.SOUTH))
    # Copper drops onto bus
    for y in range(19, 25):
        entities.append(Entity(name="transport-belt", x=44, y=y, direction=Direction.SOUTH))

    # === Production zone (y=30-50) ===
    # Assembler 1 — iron gear
    entities.append(_inserter(20, 27, Direction.SOUTH))
    entities.append(_assembler(19, 28))
    entities.append(_inserter(19, 31, Direction.SOUTH))
    for y in range(32, 36):
        entities.append(Entity(name="transport-belt", x=19, y=y, direction=Direction.SOUTH))
    entities.append(_inserter(19, 36, Direction.SOUTH))
    entities.append(_chest(19, 37))

    # Assembler 2 — uses both iron and copper
    entities.append(_inserter(50, 27, Direction.SOUTH))
    entities.append(_inserter(52, 27, Direction.SOUTH))
    entities.append(_assembler(50, 28))
    entities.append(_inserter(50, 31, Direction.SOUTH))
    entities.append(_chest(50, 32))

    state = GameState(width=100, height=100, entities=entities)
    return state, {**config, "entity_count": len(entities)}


def gen_t4_dual_smelting_bus(config: dict) -> Tuple[GameState, dict]:
    """Two independent smelting columns feeding a 4-lane main bus."""
    entities = []

    # Iron column (x=5)
    entities.append(_ore(2, 0, 8, 5))
    for i in range(3):
        entities.append(_drill(2 + i * 3, 0, Direction.SOUTH))
    for y in range(5, 15):
        entities.append(Entity(name="transport-belt", x=5, y=y, direction=Direction.SOUTH))
    for row in range(4):
        fy = 15 + row * 3
        entities.append(_inserter(5, fy, Direction.EAST))
        entities.append(_furnace(6, fy))
        entities.append(_inserter(8, fy, Direction.EAST))
    for y in range(15, 30):
        entities.append(Entity(name="transport-belt", x=9, y=y, direction=Direction.SOUTH))

    # Copper column (x=30)
    entities.append(_ore(28, 0, 8, 5, "copper-ore"))
    for i in range(3):
        entities.append(_drill(28 + i * 3, 0, Direction.SOUTH))
    for y in range(5, 15):
        entities.append(Entity(name="transport-belt", x=30, y=y, direction=Direction.SOUTH))
    for row in range(4):
        fy = 15 + row * 3
        entities.append(_inserter(30, fy, Direction.EAST))
        entities.append(_furnace(31, fy))
        entities.append(_inserter(33, fy, Direction.EAST))
    for y in range(15, 30):
        entities.append(Entity(name="transport-belt", x=34, y=y, direction=Direction.SOUTH))

    # 4-lane main bus at y=35
    for lane in range(4):
        for x in range(0, 80):
            entities.append(Entity(
                name="transport-belt", x=x, y=35 + lane,
                direction=Direction.EAST,
            ))

    # Feeders to bus
    for y in range(30, 35):
        entities.append(Entity(name="transport-belt", x=9, y=y, direction=Direction.SOUTH))
        entities.append(Entity(name="transport-belt", x=34, y=y, direction=Direction.SOUTH))

    # Production: 3 assemblers pulling from bus
    for i, ax in enumerate([15, 35, 55]):
        entities.append(_inserter(ax, 39, Direction.SOUTH))
        entities.append(_assembler(ax - 1, 40))
        entities.append(_inserter(ax - 1, 43, Direction.SOUTH))
        entities.append(_chest(ax - 1, 44))

    state = GameState(width=100, height=100, entities=entities)
    return state, {**config, "entity_count": len(entities)}


def gen_t4_debug_disconnected_bus(config: dict) -> Tuple[GameState, dict]:
    """100×100 factory with intentional breaks in the main bus.
    Agent must identify and fix the disconnected segments."""
    entities = []

    entities.append(_ore(0, 0, 10, 5))
    for i in range(4):
        entities.append(_drill(i * 3, 0, Direction.SOUTH))

    # Feeder
    for y in range(2, 10):
        entities.append(Entity(name="transport-belt", x=2, y=y, direction=Direction.SOUTH))

    # Smelting
    entities.append(_inserter(2, 10, Direction.EAST))
    entities.append(_furnace(3, 10))
    entities.append(_inserter(5, 10, Direction.EAST))

    # Main bus with GAPS
    for x in range(6, 30):
        entities.append(Entity(name="transport-belt", x=x, y=10, direction=Direction.EAST))
    # GAP at x=30-32
    for x in range(33, 60):
        entities.append(Entity(name="transport-belt", x=x, y=10, direction=Direction.EAST))
    # GAP at x=60-61
    for x in range(62, 90):
        entities.append(Entity(name="transport-belt", x=x, y=10, direction=Direction.EAST))

    # Assemblers pulling from bus
    entities.append(_inserter(45, 10, Direction.SOUTH))
    entities.append(_assembler(44, 11))
    entities.append(_inserter(75, 10, Direction.SOUTH))
    entities.append(_assembler(74, 11))

    state = GameState(width=100, height=100, entities=entities)
    return state, {
        **config,
        "entity_count": len(entities),
        "gaps": [(30, 10), (31, 10), (32, 10), (60, 10), (61, 10)],
    }


def gen_t4_multi_product_factory(config: dict) -> Tuple[GameState, dict]:
    """Three production lines: gears, circuits, science packs.
    Each has its own mining → smelting → assembly chain."""
    entities = []

    # === LINE 1: Iron gears (y=0-15) ===
    entities.append(_ore(0, 0, 8, 4))
    entities.append(_drill(0, 0, Direction.SOUTH))
    entities.append(_drill(3, 0, Direction.SOUTH))
    for y in range(4, 8):
        entities.append(Entity(name="transport-belt", x=0, y=y, direction=Direction.SOUTH))
    entities.append(_inserter(0, 8, Direction.EAST))
    entities.append(_furnace(1, 8))
    entities.append(_inserter(3, 8, Direction.EAST))
    entities.extend(_belt_line(4, 8, 6))
    entities.append(_inserter(10, 8, Direction.EAST))
    entities.append(_assembler(11, 7))
    entities.append(_inserter(14, 8, Direction.EAST))
    entities.append(_chest(15, 8))

    # === LINE 2: Copper cables (y=20-35) ===
    entities.append(_ore(0, 20, 8, 4, "copper-ore"))
    entities.append(_drill(0, 20, Direction.SOUTH))
    entities.append(_drill(3, 20, Direction.SOUTH))
    for y in range(24, 28):
        entities.append(Entity(name="transport-belt", x=0, y=y, direction=Direction.SOUTH))
    entities.append(_inserter(0, 28, Direction.EAST))
    entities.append(_furnace(1, 28))
    entities.append(_inserter(3, 28, Direction.EAST))
    entities.extend(_belt_line(4, 28, 6))
    entities.append(_inserter(10, 28, Direction.EAST))
    entities.append(_assembler(11, 27))
    entities.append(_inserter(14, 28, Direction.EAST))
    entities.append(_chest(15, 28))

    # === LINE 3: Science packs (y=40-55) — needs both iron + copper ===
    # Iron feed
    entities.append(_ore(0, 40, 8, 4))
    entities.append(_drill(0, 40, Direction.SOUTH))
    for y in range(44, 48):
        entities.append(Entity(name="transport-belt", x=0, y=y, direction=Direction.SOUTH))
    entities.append(_inserter(0, 48, Direction.EAST))
    entities.append(_furnace(1, 48))
    entities.append(_inserter(3, 48, Direction.EAST))
    entities.extend(_belt_line(4, 48, 6))
    entities.append(_inserter(10, 48, Direction.SOUTH))

    # Copper feed
    entities.append(_ore(20, 40, 8, 4, "copper-ore"))
    entities.append(_drill(20, 40, Direction.SOUTH))
    for y in range(44, 48):
        entities.append(Entity(name="transport-belt", x=20, y=y, direction=Direction.SOUTH))
    entities.append(_inserter(20, 48, Direction.EAST))
    entities.append(_furnace(21, 48))
    entities.append(_inserter(23, 48, Direction.EAST))
    entities.extend(_belt_line(24, 48, 3))
    # Belt turns south to assembler
    for y in range(49, 52):
        entities.append(Entity(name="transport-belt", x=27, y=y, direction=Direction.SOUTH))
    entities.append(_inserter(27, 52, Direction.WEST))

    # Science assembler
    entities.append(_assembler(10, 49))
    entities.append(_inserter(10, 52, Direction.SOUTH))
    entities.append(_chest(10, 53))

    state = GameState(width=100, height=100, entities=entities)
    return state, {**config, "entity_count": len(entities)}


def gen_t4_sprawling_100x100(config: dict) -> Tuple[GameState, dict]:
    """Sprawling factory across the full 100×100 grid.
    Mining at corners, smelting mid-edges, production center."""
    entities = []

    # === NW mining (iron) ===
    entities.append(_ore(0, 0, 12, 8))
    for i in range(4):
        entities.append(_drill(i * 3, 0, Direction.SOUTH))
    # Belt south
    for y in range(2, 20):
        entities.append(Entity(name="transport-belt", x=5, y=y, direction=Direction.SOUTH))

    # === NE mining (copper) ===
    entities.append(_ore(85, 0, 12, 8, "copper-ore"))
    for i in range(4):
        entities.append(_drill(85 + i * 3, 0, Direction.SOUTH))
    for y in range(2, 20):
        entities.append(Entity(name="transport-belt", x=90, y=y, direction=Direction.SOUTH))

    # === West smelting (iron, y=20-40) ===
    for row in range(6):
        fy = 20 + row * 3
        entities.append(_inserter(5, fy, Direction.EAST))
        entities.append(_furnace(6, fy))
        entities.append(_inserter(8, fy, Direction.EAST))
    for y in range(20, 40):
        entities.append(Entity(name="transport-belt", x=9, y=y, direction=Direction.SOUTH))

    # === East smelting (copper, y=20-40) ===
    for row in range(6):
        fy = 20 + row * 3
        entities.append(_inserter(90, fy, Direction.WEST))
        entities.append(_furnace(88, fy))
        entities.append(_inserter(87, fy, Direction.WEST))
    for y in range(20, 40):
        entities.append(Entity(name="transport-belt", x=86, y=y, direction=Direction.SOUTH))

    # === Main bus (y=45, east, full width) ===
    for lane in range(2):
        for x in range(0, 98):
            entities.append(Entity(
                name="transport-belt", x=x, y=45 + lane,
                direction=Direction.EAST,
            ))

    # Feeders to bus
    for y in range(40, 45):
        entities.append(Entity(name="transport-belt", x=9, y=y, direction=Direction.SOUTH))
        entities.append(Entity(name="transport-belt", x=86, y=y, direction=Direction.SOUTH))

    # === Center production (y=50-70) ===
    for i, ax in enumerate([20, 40, 60]):
        entities.append(_inserter(ax, 47, Direction.SOUTH))
        entities.append(_assembler(ax - 1, 48))
        entities.append(_inserter(ax - 1, 51, Direction.SOUTH))
        entities.extend(_belt_line(ax - 1, 52, 5))
        entities.append(_inserter(ax + 4, 52, Direction.EAST))
        entities.append(_chest(ax + 5, 52))

    # === SE storage depot ===
    for i in range(5):
        for j in range(5):
            entities.append(_chest(85 + i * 2, 85 + j * 2))

    state = GameState(width=100, height=100, entities=entities)
    return state, {**config, "entity_count": len(entities)}


# ═══════════════════════════════════════════════════════════════════════════
# MORE HELPERS for advanced buildings
# ═══════════════════════════════════════════════════════════════════════════

def _refinery(x, y):
    """Oil refinery — 5×5."""
    return Entity(name="oil-refinery", x=x, y=y, width=5, height=5)


def _chemplant(x, y):
    """Chemical plant — 3×3."""
    return Entity(name="chemical-plant", x=x, y=y, width=3, height=3)


def _lab(x, y):
    """Lab — 3×3."""
    return Entity(name="lab", x=x, y=y, width=3, height=3)


def _assembler2(x, y):
    """Assembling machine 2 — 3×3."""
    return Entity(name="assembling-machine-2", x=x, y=y, width=3, height=3)


def _assembler3(x, y):
    """Assembling machine 3 — 3×3."""
    return Entity(name="assembling-machine-3", x=x, y=y, width=3, height=3)


def _electric_drill(x, y, d):
    """Electric mining drill — 3×3."""
    return Entity(name="electric-mining-drill", x=x, y=y, width=3, height=3, direction=d)


def _steel_furnace(x, y):
    return Entity(name="steel-furnace", x=x, y=y, width=2, height=2)


def _fast_inserter(x, y, d):
    return Entity(name="fast-inserter", x=x, y=y, direction=d)


def _fast_belt(x, y, d):
    return Entity(name="fast-transport-belt", x=x, y=y, direction=d)


def _fast_belt_line(x_start, y, length, direction=Direction.EAST):
    dx, dy = {
        Direction.EAST: (1, 0), Direction.WEST: (-1, 0),
        Direction.SOUTH: (0, 1), Direction.NORTH: (0, -1),
    }[direction]
    return [
        Entity(name="fast-transport-belt", x=x_start + i * dx, y=y + i * dy, direction=direction)
        for i in range(length)
    ]


def _smelting_column(x, y_start, count, ore_belt_x, plate_belt_x):
    """Generate a vertical smelting column.

    Returns (entities, y_end) — entities for the column + the y after the last row.
    Layout per row: ore_belt | inserter | furnace(2w) | inserter | plate_belt
    """
    ents = []
    for i in range(count):
        fy = y_start + i * 3
        ents.append(_inserter(ore_belt_x + 1, fy, Direction.EAST))
        ents.append(_furnace(ore_belt_x + 2, fy))
        ents.append(_inserter(ore_belt_x + 4, fy, Direction.EAST))
    return ents


def _production_line(x_start, y, belt_len, assembler_x):
    """Belt line → inserter → assembler → inserter → output belt → inserter → chest."""
    ents = _belt_line(x_start, y, belt_len)
    ents.append(_inserter(assembler_x, y, Direction.EAST))
    ents.append(_assembler(assembler_x + 1, y - 1))
    ents.append(_inserter(assembler_x + 4, y, Direction.EAST))
    ents.extend(_belt_line(assembler_x + 5, y, 3))
    ents.append(_inserter(assembler_x + 8, y, Direction.EAST))
    ents.append(_chest(assembler_x + 9, y))
    return ents


# ═══════════════════════════════════════════════════════════════════════════
# TIER 5 — EXPERT+ (large, complex factories)
# ═══════════════════════════════════════════════════════════════════════════

def gen_t5_steel_production(config: dict) -> Tuple[GameState, dict]:
    """Iron ore → iron plate → steel plate (double smelting).
    Requires two stages of furnaces in series."""
    entities = []

    # Mining
    entities.append(_ore(0, 0, 10, 5))
    for i in range(3):
        entities.append(_drill(i * 3, 0, Direction.SOUTH))

    # Connector belts from left drill (0,0) output (0,2) → main belt at x=3
    for cx in range(0, 3):
        entities.append(Entity(name="transport-belt", x=cx, y=2, direction=Direction.EAST))
    # Connector belts from right drill (6,0) output (6,2) → main belt at x=3
    for cx in range(6, 3, -1):
        entities.append(Entity(name="transport-belt", x=cx, y=2, direction=Direction.WEST))

    # Ore belt south (extends past all furnaces)
    for y in range(2, 22):
        entities.append(Entity(name="transport-belt", x=3, y=y, direction=Direction.SOUTH))

    # Stage 1: iron ore → iron plate (4 furnaces)
    # Inserters at x=4 pick from belt at x=3, furnaces at (5,fy), output inserters at (7,fy)
    for i in range(4):
        fy = 10 + i * 3
        entities.append(_inserter(4, fy, Direction.EAST))
        entities.append(_furnace(5, fy))
        entities.append(_inserter(7, fy, Direction.EAST))
    # Iron plate belt
    for y in range(10, 22):
        entities.append(Entity(name="transport-belt", x=8, y=y, direction=Direction.SOUTH))

    # Stage 2: iron plate → steel plate (4 steel furnaces)
    # Inserters at x=9 pick from belt at x=8, furnaces at (10,fy), output inserters at (12,fy)
    for i in range(4):
        fy = 10 + i * 3
        entities.append(_inserter(9, fy, Direction.EAST))
        entities.append(_steel_furnace(10, fy))
        entities.append(_inserter(12, fy, Direction.EAST))
    # Steel plate output belt
    for y in range(10, 22):
        entities.append(Entity(name="transport-belt", x=13, y=y, direction=Direction.SOUTH))

    # Output to chest
    entities.append(_inserter(13, 22, Direction.SOUTH))
    entities.append(_chest(13, 23))

    return GameState(width=50, height=50, entities=entities), {
        **config, "entity_count": len(entities)
    }


def gen_t5_gear_and_circuit_mall(config: dict) -> Tuple[GameState, dict]:
    """Mall producing gears + electronic circuits from iron + copper.
    Two smelting lines → bus → 3 assemblers."""
    entities = []

    # === Iron mining + smelting ===
    entities.append(_ore(0, 0, 8, 5))
    entities.append(_drill(0, 0, Direction.SOUTH))
    entities.append(_drill(3, 0, Direction.SOUTH))
    # Connector belts: drill(0,0) output (0,2) E -> belt x=2; drill(3,0) output (3,2) W -> belt x=2
    entities.append(Entity(name="transport-belt", x=0, y=2, direction=Direction.EAST))
    entities.append(Entity(name="transport-belt", x=1, y=2, direction=Direction.EAST))
    entities.append(Entity(name="transport-belt", x=3, y=2, direction=Direction.WEST))
    # Ore belt at x=2 extends through furnace area
    for y in range(2, 22):
        entities.append(Entity(name="transport-belt", x=2, y=y, direction=Direction.SOUTH))
    # Furnaces: inserter at x=3 picks from belt x=2, furnace at (4,fy), output inserter at (6,fy)
    for i in range(3):
        fy = 12 + i * 3
        entities.append(_inserter(3, fy, Direction.EAST))
        entities.append(_furnace(4, fy))
        entities.append(_inserter(6, fy, Direction.EAST))
    # Iron plate belt
    for y in range(12, 22):
        entities.append(Entity(name="transport-belt", x=7, y=y, direction=Direction.SOUTH))

    # === Copper mining + smelting ===
    entities.append(_ore(20, 0, 8, 5, "copper-ore"))
    entities.append(_drill(20, 0, Direction.SOUTH))
    entities.append(_drill(23, 0, Direction.SOUTH))
    # Connector belts
    entities.append(Entity(name="transport-belt", x=20, y=2, direction=Direction.EAST))
    entities.append(Entity(name="transport-belt", x=21, y=2, direction=Direction.EAST))
    entities.append(Entity(name="transport-belt", x=23, y=2, direction=Direction.WEST))
    # Ore belt at x=22 extends through furnace area
    for y in range(2, 22):
        entities.append(Entity(name="transport-belt", x=22, y=y, direction=Direction.SOUTH))
    # Furnaces: inserter at x=23 picks from belt x=22, furnace at (24,fy), output inserter at (26,fy)
    for i in range(3):
        fy = 12 + i * 3
        entities.append(_inserter(23, fy, Direction.EAST))
        entities.append(_furnace(24, fy))
        entities.append(_inserter(26, fy, Direction.EAST))
    # Copper plate belt
    for y in range(12, 22):
        entities.append(Entity(name="transport-belt", x=27, y=y, direction=Direction.SOUTH))

    # === Main bus (y=25, single lane east) ===
    for x in range(0, 50):
        entities.append(Entity(name="transport-belt", x=x, y=25, direction=Direction.EAST))

    # Feeders to bus
    for y in range(22, 25):
        entities.append(Entity(name="transport-belt", x=7, y=y, direction=Direction.SOUTH))
        entities.append(Entity(name="transport-belt", x=27, y=y, direction=Direction.SOUTH))

    # === Assembler 1: Iron gear wheels ===
    # Inserter at (10,26) SOUTH: picks from (10,25)=bus, drops to (10,27)=assembler
    entities.append(_inserter(10, 26, Direction.SOUTH))
    entities.append(_assembler(9, 27))
    entities.append(_inserter(9, 30, Direction.SOUTH))
    entities.append(_chest(9, 31))

    # === Assembler 2: Copper cable ===
    entities.append(_inserter(25, 26, Direction.SOUTH))
    entities.append(_assembler(24, 27))
    entities.append(_inserter(24, 30, Direction.SOUTH))
    entities.append(_chest(24, 31))

    # === Assembler 3: Electronic circuit (needs copper cable + iron plate) ===
    entities.append(_inserter(40, 26, Direction.SOUTH))
    entities.append(_assembler(39, 27))
    entities.append(_inserter(39, 30, Direction.SOUTH))
    entities.append(_chest(39, 31))

    return GameState(width=60, height=60, entities=entities), {
        **config, "entity_count": len(entities)
    }


def gen_t5_red_science_factory(config: dict) -> Tuple[GameState, dict]:
    """Complete red science (automation science pack) factory.
    Iron ore → plates → gears → science pack → lab.
    Tests 4-stage production chain."""
    entities = []

    # === Iron Mining ===
    entities.append(_ore(0, 0, 10, 5))
    for i in range(4):
        entities.append(_drill(i * 3, 0, Direction.SOUTH))
    # Connector belts: drills at x=0,6,9 output to (0,2),(6,2),(9,2). Belt at x=3.
    for cx in range(0, 3):
        entities.append(Entity(name="transport-belt", x=cx, y=2, direction=Direction.EAST))
    for cx in range(9, 3, -1):
        entities.append(Entity(name="transport-belt", x=cx, y=2, direction=Direction.WEST))

    # Ore belt south (extends through furnace area)
    for y in range(2, 30):
        entities.append(Entity(name="transport-belt", x=3, y=y, direction=Direction.SOUTH))

    # === Smelting (6 furnaces) ===
    # Inserters at x=4 pick from belt x=3, furnaces at (5,fy), output inserters at (7,fy)
    for i in range(6):
        fy = 10 + i * 3
        entities.append(_inserter(4, fy, Direction.EAST))
        entities.append(_furnace(5, fy))
        entities.append(_inserter(7, fy, Direction.EAST))
    # Iron plate belt south
    for y in range(10, 30):
        entities.append(Entity(name="transport-belt", x=8, y=y, direction=Direction.SOUTH))

    # === Iron plate bus (east at y=30) — stop before copper belt at x=49 ===
    for x in range(8, 48):
        entities.append(Entity(name="transport-belt", x=x, y=30, direction=Direction.EAST))

    # === Assembler 1: Iron gear wheel ===
    # Inserter at (15,31) SOUTH: picks from (15,30)=bus belt, drops to (15,32)=assembler
    entities.append(_inserter(15, 31, Direction.SOUTH))
    entities.append(_assembler(14, 32))  # occupies (14,32)-(16,34)
    entities.append(_inserter(14, 35, Direction.SOUTH))
    # gear output belt south
    for y in range(36, 40):
        entities.append(Entity(name="transport-belt", x=14, y=y, direction=Direction.SOUTH))

    # === Copper mining + smelting ===
    entities.append(_ore(42, 0, 8, 5, "copper-ore"))
    entities.append(_drill(42, 0, Direction.SOUTH))
    entities.append(_drill(45, 0, Direction.SOUTH))
    # Connectors: (42,2)E, (43,2)E into (44,2)S; (45,2)W into (44,2)S
    entities.append(Entity(name="transport-belt", x=42, y=2, direction=Direction.EAST))
    entities.append(Entity(name="transport-belt", x=43, y=2, direction=Direction.EAST))
    entities.append(Entity(name="transport-belt", x=45, y=2, direction=Direction.WEST))
    # Copper ore belt extends through furnace area
    for y in range(2, 22):
        entities.append(Entity(name="transport-belt", x=44, y=y, direction=Direction.SOUTH))
    # Inserters at x=45 pick from belt x=44, furnaces at (46,fy), output inserters at (48,fy)
    for i in range(3):
        fy = 12 + i * 3
        entities.append(_inserter(45, fy, Direction.EAST))
        entities.append(_furnace(46, fy))
        entities.append(_inserter(48, fy, Direction.EAST))
    # Copper plate belt south
    for y in range(12, 40):
        entities.append(Entity(name="transport-belt", x=49, y=y, direction=Direction.SOUTH))

    # === Assembler 2: Red science (takes gears + copper plate) ===
    # Gear belt at x=14 ends at y=39 SOUTH, turn east at y=40
    entities.append(Entity(name="transport-belt", x=14, y=40, direction=Direction.EAST))
    entities.append(Entity(name="transport-belt", x=15, y=40, direction=Direction.EAST))
    entities.append(_inserter(16, 40, Direction.EAST))
    entities.append(_assembler(17, 39))   # occupies (17,39)-(19,41)
    # Copper belt at x=49 runs to y=39 SOUTH. Route west at y=40 to assembler.
    entities.append(Entity(name="transport-belt", x=49, y=40, direction=Direction.WEST))
    for cx in range(48, 20, -1):
        entities.append(Entity(name="transport-belt", x=cx, y=40, direction=Direction.WEST))
    # inserter(20,40) WEST: picks from (21,40)=belt, drops to (19,40)=assembler interior
    entities.append(_inserter(20, 40, Direction.WEST))

    # Assembler output: inserter at (17,42) SOUTH picks from (17,41)=assembler, drops to (17,43)
    entities.append(_inserter(17, 42, Direction.SOUTH))
    entities.extend(_belt_line(17, 43, 5))
    entities.append(_inserter(22, 43, Direction.EAST))

    # === Lab ===
    entities.append(_lab(23, 42))   # occupies (23,42)-(25,44)
    entities.append(_inserter(26, 43, Direction.EAST))
    entities.append(_chest(27, 43))

    return GameState(width=60, height=60, entities=entities), {
        **config, "entity_count": len(entities)
    }


def gen_t5_oil_processing(config: dict) -> Tuple[GameState, dict]:
    """Oil field → refinery → chemical plants → output chests.
    Tests large multi-building layouts with 5×5 refineries."""
    entities = []

    # === Oil field (crude oil patches, drill on top) ===
    entities.append(_ore(0, 0, 8, 5, "crude-oil"))
    entities.append(_electric_drill(0, 0, Direction.SOUTH))
    entities.append(_electric_drill(4, 0, Direction.SOUTH))

    # Connector belts: drill(0,0) output (0,3) E into belt x=1; drill(4,0) output (4,3) W into belt x=1
    entities.append(Entity(name="transport-belt", x=0, y=3, direction=Direction.EAST))
    for cx in range(4, 1, -1):
        entities.append(Entity(name="transport-belt", x=cx, y=3, direction=Direction.WEST))

    # Belt to refinery
    for y in range(3, 9):
        entities.append(Entity(name="transport-belt", x=1, y=y, direction=Direction.SOUTH))
    # Input inserter: at (1,9) SOUTH picks from (1,8)=belt, drops to (1,10)=refinery
    entities.append(_inserter(1, 9, Direction.SOUTH))

    # === Oil refinery (5×5) ===
    entities.append(_refinery(0, 10))  # (0,10)-(4,14)
    # Output inserter
    entities.append(_inserter(5, 12, Direction.EAST))

    # Belt from refinery to chem plants: x=6 to x=13 at y=12
    entities.extend(_belt_line(6, 12, 8))

    # === Chemical plant 1 (3×3) ===
    # Belt continues south at x=13 to feed both plants
    for y in range(12, 18):
        entities.append(Entity(name="transport-belt", x=14, y=y, direction=Direction.SOUTH))
    # Chem plant 1: inserter at (15,12) EAST picks from (14,12)... collision with south belt!
    # Instead: inserter at (15,13) picks from (14,13)=south belt, drops to (16,13)=chem plant interior
    entities.append(_inserter(15, 13, Direction.EAST))
    entities.append(_chemplant(16, 12))  # (16,12)-(18,14)
    entities.append(_inserter(19, 13, Direction.EAST))
    entities.extend(_belt_line(20, 13, 4))
    entities.append(_inserter(24, 13, Direction.EAST))
    entities.append(_chest(25, 13))

    # === Chemical plant 2 (below) ===
    entities.append(_inserter(15, 17, Direction.EAST))
    entities.append(_chemplant(16, 16))
    entities.append(_inserter(19, 17, Direction.EAST))
    entities.extend(_belt_line(20, 17, 4))
    entities.append(_inserter(24, 17, Direction.EAST))
    entities.append(_chest(25, 17))

    return GameState(width=60, height=60, entities=entities), {
        **config, "entity_count": len(entities)
    }


def gen_t5_megabase_smelting(config: dict) -> Tuple[GameState, dict]:
    """Megabase-style smelting: 16 electric furnaces with fast belts.
    100×100. Tests scaling with many identical units."""
    entities = []

    # Large ore field
    entities.append(_ore(0, 0, 20, 10))
    # 6 electric drills (3×3 each)
    for i in range(6):
        entities.append(_electric_drill(i * 4, 0, Direction.SOUTH))

    # Ore belt south
    for y in range(3, 20):
        entities.append(_fast_belt(5, y, Direction.SOUTH))
        entities.append(_fast_belt(10, y, Direction.SOUTH))

    # 16 steel furnaces in two columns
    for col, bx in enumerate([5, 10]):
        for i in range(8):
            fy = 20 + i * 3
            entities.append(_fast_inserter(bx + 1, fy, Direction.EAST))
            entities.append(_steel_furnace(bx + 2, fy))
            entities.append(_fast_inserter(bx + 4, fy, Direction.EAST))

    # Output belts
    for y in range(20, 46):
        entities.append(_fast_belt(10, y, Direction.SOUTH))
        entities.append(_fast_belt(15, y, Direction.SOUTH))

    # Merge into bus
    for x in range(10, 80):
        entities.append(_fast_belt(x, 50, Direction.EAST))

    # 4 assemblers pulling from bus
    for i, ax in enumerate([20, 35, 50, 65]):
        entities.append(_fast_inserter(ax, 51, Direction.SOUTH))
        entities.append(_assembler2(ax - 1, 52))
        entities.append(_fast_inserter(ax - 1, 55, Direction.SOUTH))
        entities.append(_chest(ax - 1, 56))

    return GameState(width=100, height=100, entities=entities), {
        **config, "entity_count": len(entities)
    }


def gen_t5_green_science(config: dict) -> Tuple[GameState, dict]:
    """Green science (logistic science pack) factory.
    Needs: iron gear + inserter (which needs iron plate + gear + circuit).
    Tests deep dependency chains."""
    entities = []

    # === Iron mining + smelting ===
    entities.append(_ore(0, 0, 12, 6))
    for i in range(4):
        entities.append(_drill(i * 3, 0, Direction.SOUTH))
    # Connectors: drills at x=0,6,9 -> belt at x=3
    for cx in range(0, 3):
        entities.append(Entity(name="transport-belt", x=cx, y=2, direction=Direction.EAST))
    for cx in range(9, 3, -1):
        entities.append(Entity(name="transport-belt", x=cx, y=2, direction=Direction.WEST))
    # Ore belt extends through furnace area
    for y in range(2, 24):
        entities.append(Entity(name="transport-belt", x=3, y=y, direction=Direction.SOUTH))
    # Inserters at x=4 pick from belt x=3, furnaces at (5,fy), output inserters at (7,fy)
    for i in range(4):
        fy = 12 + i * 3
        entities.append(_inserter(4, fy, Direction.EAST))
        entities.append(_furnace(5, fy))
        entities.append(_inserter(7, fy, Direction.EAST))
    # Iron plate belt
    for y in range(12, 25):
        entities.append(Entity(name="transport-belt", x=8, y=y, direction=Direction.SOUTH))

    # === Copper mining + smelting ===
    entities.append(_ore(30, 0, 12, 6, "copper-ore"))
    for i in range(3):
        entities.append(_drill(30 + i * 4, 0, Direction.SOUTH))
    # Connectors: drills at x=30,34,38 -> belt at x=33
    for cx in range(30, 33):
        entities.append(Entity(name="transport-belt", x=cx, y=2, direction=Direction.EAST))
    for cx in range(38, 33, -1):
        entities.append(Entity(name="transport-belt", x=cx, y=2, direction=Direction.WEST))
    # Ore belt extends through furnace area
    for y in range(2, 22):
        entities.append(Entity(name="transport-belt", x=33, y=y, direction=Direction.SOUTH))
    # Inserters at x=34 pick from belt x=33, furnaces at (35,fy), output inserters at (37,fy)
    for i in range(3):
        fy = 12 + i * 3
        entities.append(_inserter(34, fy, Direction.EAST))
        entities.append(_furnace(35, fy))
        entities.append(_inserter(37, fy, Direction.EAST))
    # Copper plate belt
    for y in range(12, 25):
        entities.append(Entity(name="transport-belt", x=38, y=y, direction=Direction.SOUTH))

    # === Main bus (y=28, single lane) ===
    for x in range(0, 60):
        entities.append(Entity(name="transport-belt", x=x, y=28, direction=Direction.EAST))

    # Feeders
    for y in range(25, 28):
        entities.append(Entity(name="transport-belt", x=8, y=y, direction=Direction.SOUTH))
        entities.append(Entity(name="transport-belt", x=38, y=y, direction=Direction.SOUTH))

    # === Assembler 1: Gear wheels ===
    # Inserter at (10,29) SOUTH: picks from (10,28)=bus, drops to (10,30)=assembler
    entities.append(_inserter(10, 29, Direction.SOUTH))
    entities.append(_assembler(9, 30))
    entities.append(_inserter(9, 33, Direction.SOUTH))
    for y in range(34, 38):
        entities.append(Entity(name="transport-belt", x=9, y=y, direction=Direction.SOUTH))

    # === Assembler 2: Copper cable ===
    entities.append(_inserter(25, 29, Direction.SOUTH))
    entities.append(_assembler(24, 30))
    entities.append(_inserter(24, 33, Direction.SOUTH))
    for y in range(34, 38):
        entities.append(Entity(name="transport-belt", x=24, y=y, direction=Direction.SOUTH))

    # === Assembler 3: Electronic circuit (cable + iron plate) ===
    entities.append(_inserter(40, 29, Direction.SOUTH))
    entities.append(_assembler(39, 30))
    entities.append(_inserter(39, 33, Direction.SOUTH))
    for y in range(34, 38):
        entities.append(Entity(name="transport-belt", x=39, y=y, direction=Direction.SOUTH))

    # === Assembler 4: Inserter (iron plate + circuit + gear) ===
    entities.append(_inserter(9, 38, Direction.EAST))
    entities.append(_assembler(10, 37))
    entities.append(_inserter(13, 38, Direction.EAST))
    entities.extend(_belt_line(14, 38, 4))

    # === Assembler 5: Green science pack (gear + inserter) ===
    entities.append(_inserter(18, 38, Direction.EAST))
    entities.append(_assembler(19, 37))
    entities.append(_inserter(22, 38, Direction.EAST))

    # === Lab ===
    entities.extend(_belt_line(23, 38, 3))
    entities.append(_inserter(26, 38, Direction.EAST))
    entities.append(_lab(27, 37))

    return GameState(width=70, height=70, entities=entities), {
        **config, "entity_count": len(entities)
    }


def gen_t5_debug_wrong_inserters(config: dict) -> Tuple[GameState, dict]:
    """100×100 factory where 5 inserters face the wrong direction.
    Everything else is correct. Agent must identify and fix."""
    entities = []

    # Mining
    entities.append(_ore(0, 0, 10, 5))
    for i in range(3):
        entities.append(_drill(i * 3, 0, Direction.SOUTH))

    # Ore belt
    for y in range(2, 10):
        entities.append(Entity(name="transport-belt", x=3, y=y, direction=Direction.SOUTH))

    # Smelting — some inserters WRONG
    # Row 0: correct
    entities.append(_inserter(3, 10, Direction.EAST))
    entities.append(_furnace(4, 10))
    entities.append(_inserter(6, 10, Direction.EAST))
    # Row 1: BUG — input inserter wrong
    entities.append(_inserter(3, 13, Direction.WEST))  # should be EAST
    entities.append(_furnace(4, 13))
    entities.append(_inserter(6, 13, Direction.EAST))
    # Row 2: correct
    entities.append(_inserter(3, 16, Direction.EAST))
    entities.append(_furnace(4, 16))
    entities.append(_inserter(6, 16, Direction.EAST))
    # Row 3: BUG — output inserter wrong
    entities.append(_inserter(3, 19, Direction.EAST))
    entities.append(_furnace(4, 19))
    entities.append(_inserter(6, 19, Direction.WEST))  # should be EAST

    # Plate belt
    for y in range(10, 24):
        entities.append(Entity(name="transport-belt", x=7, y=y, direction=Direction.SOUTH))

    # Bus east
    for x in range(7, 70):
        entities.append(Entity(name="transport-belt", x=x, y=25, direction=Direction.EAST))

    # Assembler 1 — BUG: inserter wrong
    entities.append(_inserter(20, 25, Direction.NORTH))  # should be SOUTH
    entities.append(_assembler(19, 26))
    entities.append(_inserter(19, 29, Direction.SOUTH))
    entities.append(_chest(19, 30))

    # Assembler 2 — correct
    entities.append(_inserter(40, 25, Direction.SOUTH))
    entities.append(_assembler(39, 26))
    entities.append(_inserter(39, 29, Direction.SOUTH))
    entities.append(_chest(39, 30))

    # Assembler 3 — BUG: output inserter wrong
    entities.append(_inserter(60, 25, Direction.SOUTH))
    entities.append(_assembler(59, 26))
    entities.append(_inserter(59, 29, Direction.NORTH))  # should be SOUTH
    entities.append(_chest(59, 30))

    return GameState(width=100, height=100, entities=entities), {
        **config,
        "entity_count": len(entities),
        "bugs": 5,
    }


def gen_t5_interleaved_bus(config: dict) -> Tuple[GameState, dict]:
    """4-lane bus where iron and copper alternate lanes.
    Assemblers must pull from correct lanes. 100×100."""
    entities = []

    # === Iron ===
    entities.append(_ore(0, 0, 10, 5))
    for i in range(3):
        entities.append(_drill(i * 4, 0, Direction.SOUTH))
    # Connectors: drills at x=0,4,8 -> belt at x=2
    entities.append(Entity(name="transport-belt", x=0, y=2, direction=Direction.EAST))
    entities.append(Entity(name="transport-belt", x=1, y=2, direction=Direction.EAST))
    for cx in range(8, 2, -1):
        entities.append(Entity(name="transport-belt", x=cx, y=2, direction=Direction.WEST))
    # Ore belt extends through furnace area
    for y in range(2, 24):
        entities.append(Entity(name="transport-belt", x=2, y=y, direction=Direction.SOUTH))
    # Inserters at x=3 pick from belt x=2, furnaces at (4,fy), output inserters at (6,fy)
    for i in range(4):
        fy = 12 + i * 3
        entities.append(_inserter(3, fy, Direction.EAST))
        entities.append(_furnace(4, fy))
        entities.append(_inserter(6, fy, Direction.EAST))
    # Iron plate belt
    for y in range(12, 25):
        entities.append(Entity(name="transport-belt", x=7, y=y, direction=Direction.SOUTH))

    # === Copper ===
    entities.append(_ore(20, 0, 10, 5, "copper-ore"))
    for i in range(3):
        entities.append(_drill(20 + i * 4, 0, Direction.SOUTH))
    # Connectors: drills at x=20,24,28 -> belt at x=22
    entities.append(Entity(name="transport-belt", x=20, y=2, direction=Direction.EAST))
    entities.append(Entity(name="transport-belt", x=21, y=2, direction=Direction.EAST))
    for cx in range(28, 22, -1):
        entities.append(Entity(name="transport-belt", x=cx, y=2, direction=Direction.WEST))
    # Ore belt extends through furnace area
    for y in range(2, 24):
        entities.append(Entity(name="transport-belt", x=22, y=y, direction=Direction.SOUTH))
    # Inserters at x=23 pick from belt x=22, furnaces at (24,fy), output inserters at (26,fy)
    for i in range(4):
        fy = 12 + i * 3
        entities.append(_inserter(23, fy, Direction.EAST))
        entities.append(_furnace(24, fy))
        entities.append(_inserter(26, fy, Direction.EAST))
    # Copper plate belt
    for y in range(12, 25):
        entities.append(Entity(name="transport-belt", x=27, y=y, direction=Direction.SOUTH))

    # === Single-lane bus (y=28) ===
    for x in range(0, 90):
        entities.append(Entity(name="transport-belt", x=x, y=28, direction=Direction.EAST))

    # Feeders
    for y in range(25, 28):
        entities.append(Entity(name="transport-belt", x=7, y=y, direction=Direction.SOUTH))
        entities.append(Entity(name="transport-belt", x=27, y=y, direction=Direction.SOUTH))

    # === 5 assembler stations ===
    # Inserter at (ax,29) SOUTH: picks from (ax,28)=bus, drops to (ax,30)=assembler
    for i, ax in enumerate([10, 25, 40, 55, 70]):
        entities.append(_inserter(ax, 29, Direction.SOUTH))
        entities.append(_assembler(ax - 1, 30))
        entities.append(_inserter(ax - 1, 33, Direction.SOUTH))
        entities.append(_chest(ax - 1, 34))

    return GameState(width=100, height=100, entities=entities), {
        **config, "entity_count": len(entities)
    }


def gen_t5_cascading_assemblers(config: dict) -> Tuple[GameState, dict]:
    """Cascading assembly: output of one assembler feeds the next.
    A1(gear) → A2(inserter) → A3(science). Tests chained assemblers."""
    entities = []

    # === Mining + smelting (compact) ===
    entities.append(_ore(0, 0, 8, 4))
    entities.append(_drill(0, 0, Direction.SOUTH))
    entities.append(_drill(3, 0, Direction.SOUTH))
    # Connectors: drill(0,0) output (0,2) E -> belt x=2; drill(3,0) output (3,2) W -> belt x=2
    entities.append(Entity(name="transport-belt", x=0, y=2, direction=Direction.EAST))
    entities.append(Entity(name="transport-belt", x=1, y=2, direction=Direction.EAST))
    entities.append(Entity(name="transport-belt", x=3, y=2, direction=Direction.WEST))
    # Ore belt extends to furnace
    for y in range(2, 9):
        entities.append(Entity(name="transport-belt", x=2, y=y, direction=Direction.SOUTH))
    # Inserter at (3,8) EAST: picks from (2,8)=belt, drops to (4,8)=furnace
    entities.append(_inserter(3, 8, Direction.EAST))
    entities.append(_furnace(4, 8))
    entities.append(_inserter(6, 8, Direction.EAST))

    # Iron plate belt east (starts at x=7 where output inserter drops)
    entities.extend(_belt_line(7, 8, 9))

    # === A1: Gear wheel ===
    entities.append(_inserter(16, 8, Direction.EAST))
    entities.append(_assembler(17, 7))  # (17,7)-(19,9)
    entities.append(_inserter(20, 8, Direction.EAST))

    # Gear belt east
    entities.extend(_belt_line(21, 8, 6))

    # === A2: Inserter item (needs iron plate + gear) ===
    entities.append(_inserter(27, 8, Direction.EAST))
    entities.append(_assembler(28, 7))
    entities.append(_inserter(31, 8, Direction.EAST))

    # Inserter-item belt east
    entities.extend(_belt_line(32, 8, 6))

    # === A3: Science pack (needs gear + inserter-item) ===
    entities.append(_inserter(38, 8, Direction.EAST))
    entities.append(_assembler(39, 7))
    entities.append(_inserter(42, 8, Direction.EAST))

    # Output to chest
    entities.extend(_belt_line(43, 8, 3))
    entities.append(_inserter(46, 8, Direction.EAST))
    entities.append(_chest(47, 8))

    return GameState(width=60, height=30, entities=entities), {
        **config, "entity_count": len(entities)
    }


def gen_t5_symmetric_smelting(config: dict) -> Tuple[GameState, dict]:
    """Symmetric smelting array: ore belt in center, furnaces on both sides.
    Plate belts on the outside. Mirror-image design."""
    entities = []

    # Mining (drills near central belt at x=10)
    entities.append(_ore(8, 0, 8, 4))
    entities.append(_drill(9, 0, Direction.SOUTH))   # output (9,2)
    entities.append(_drill(12, 0, Direction.SOUTH))  # output (12,2)
    # Connectors: (9,2) E sideloads into (10,2); (12,2) W, (11,2) W sideload into (10,2)
    entities.append(Entity(name="transport-belt", x=9, y=2, direction=Direction.EAST))
    entities.append(Entity(name="transport-belt", x=12, y=2, direction=Direction.WEST))
    entities.append(Entity(name="transport-belt", x=11, y=2, direction=Direction.WEST))

    # Central ore belt (south at x=10)
    for y in range(2, 30):
        entities.append(Entity(name="transport-belt", x=10, y=y, direction=Direction.SOUTH))

    # Left side: inserter → furnace → inserter → belt
    for i in range(8):
        fy = 3 + i * 3
        entities.append(_inserter(9, fy, Direction.WEST))   # picks (10,fy) drops (8,fy)
        entities.append(_furnace(7, fy))                      # (7,fy)-(8,fy+1)
        entities.append(_inserter(6, fy, Direction.WEST))    # picks (7,fy) drops (5,fy)
    for y in range(3, 28):
        entities.append(Entity(name="transport-belt", x=5, y=y, direction=Direction.SOUTH))

    # Right side: mirror
    for i in range(8):
        fy = 3 + i * 3
        entities.append(_inserter(11, fy, Direction.EAST))   # picks (10,fy) drops (12,fy)
        entities.append(_furnace(12, fy))                     # (12,fy)-(13,fy+1)
        entities.append(_inserter(14, fy, Direction.EAST))   # picks (13,fy) drops (15,fy)
    for y in range(3, 28):
        entities.append(Entity(name="transport-belt", x=15, y=y, direction=Direction.SOUTH))

    # Output merge and chest
    entities.append(_inserter(5, 28, Direction.SOUTH))
    entities.append(_chest(5, 29))
    entities.append(_inserter(15, 28, Direction.SOUTH))
    entities.append(_chest(15, 29))

    return GameState(width=30, height=40, entities=entities), {
        **config, "entity_count": len(entities)
    }


def gen_t5_full_factory_100x100(config: dict) -> Tuple[GameState, dict]:
    """Complete factory: mining → smelting → 5 different products → labs.
    200+ entities on 100×100. The ultimate test."""
    entities = []

    # === IRON MINING (NW corner) ===
    entities.append(_ore(0, 0, 15, 8))
    for i in range(5):
        entities.append(_electric_drill(i * 4, 0, Direction.SOUTH))
    for y in range(3, 12):
        entities.append(_fast_belt(5, y, Direction.SOUTH))
        entities.append(_fast_belt(10, y, Direction.SOUTH))

    # === IRON SMELTING (west, y=12-35) ===
    for col, bx in enumerate([5, 10]):
        for i in range(6):
            fy = 12 + i * 3
            entities.append(_fast_inserter(bx + 1, fy, Direction.EAST))
            entities.append(_steel_furnace(bx + 2, fy))
            entities.append(_fast_inserter(bx + 4, fy, Direction.EAST))
    for y in range(12, 35):
        entities.append(_fast_belt(10, y, Direction.SOUTH))
        entities.append(_fast_belt(15, y, Direction.SOUTH))

    # === COPPER MINING (NE corner) ===
    entities.append(_ore(70, 0, 15, 8, "copper-ore"))
    for i in range(5):
        entities.append(_electric_drill(70 + i * 4, 0, Direction.SOUTH))
    for y in range(3, 12):
        entities.append(_fast_belt(75, y, Direction.SOUTH))
        entities.append(_fast_belt(80, y, Direction.SOUTH))

    # === COPPER SMELTING (east, y=12-35) ===
    for col, bx in enumerate([75, 80]):
        for i in range(6):
            fy = 12 + i * 3
            entities.append(_fast_inserter(bx + 1, fy, Direction.EAST))
            entities.append(_steel_furnace(bx + 2, fy))
            entities.append(_fast_inserter(bx + 4, fy, Direction.EAST))
    for y in range(12, 35):
        entities.append(_fast_belt(80, y, Direction.SOUTH))
        entities.append(_fast_belt(85, y, Direction.SOUTH))

    # === MAIN BUS (y=40, 4 lanes east) ===
    for lane in range(4):
        for x in range(0, 98):
            entities.append(_fast_belt(x, 40 + lane, Direction.EAST))

    # Feeders
    for y in range(35, 40):
        entities.append(_fast_belt(15, y, Direction.SOUTH))
        entities.append(_fast_belt(85, y, Direction.SOUTH))

    # === PRODUCTION (y=48+) — 5 assembler stations ===
    products = [
        ("Gear wheels", 10),
        ("Copper cable", 25),
        ("Electronic circuit", 40),
        ("Inserter", 55),
        ("Red science", 70),
    ]
    for name, ax in products:
        entities.append(_fast_inserter(ax, 44, Direction.SOUTH))
        entities.append(_assembler2(ax - 1, 45))
        entities.append(_fast_inserter(ax - 1, 48, Direction.SOUTH))
        entities.extend(_fast_belt_line(ax - 1, 49, 4, Direction.SOUTH))
        entities.append(_fast_inserter(ax - 1, 53, Direction.SOUTH))
        entities.append(_chest(ax - 1, 54))

    # === LABS (y=60) ===
    for i in range(4):
        lx = 20 + i * 12
        entities.append(_lab(lx, 60))

    return GameState(width=100, height=100, entities=entities), {
        **config, "entity_count": len(entities)
    }


# ═══════════════════════════════════════════════════════════════════════════
# PUZZLE TEMPLATES
# ═══════════════════════════════════════════════════════════════════════════

_drill_to_furnace = lambda e: "mining-drill" in e.name
_is_furnace = lambda e: "furnace" in e.name
_is_chest = lambda e: "chest" in e.name
_is_assembler = lambda e: "assembling-machine" in e.name

GRAPH_PUZZLES = [
    # ── Tier 1: EASY ──────────────────────────────────────────────────────
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.EASY,
        task_template="Verify this drill→belt→furnace chain works. Is item flow connected?",
        generate_state=gen_t1_drill_belt_furnace,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_furnace),
        ]),
        validator_description="Drill output reaches furnace via belts+inserter",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.EASY,
        task_template="Verify this drill→belt→chest chain works.",
        generate_state=gen_t1_drill_belt_chest,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_chest),
        ]),
        validator_description="Drill output reaches chest",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.EASY,
        task_template="Two drills feed one furnace. Verify both connect.",
        generate_state=gen_t1_two_drills_one_furnace,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_furnace),
        ]),
        validator_description="Both drills reach the furnace",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.EASY,
        task_template="Drill faces east, belt goes south to furnace. Verify the chain.",
        generate_state=gen_t1_south_belt_chain,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_furnace),
        ]),
        validator_description="East-facing drill reaches furnace via south belt",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.PATH,
        difficulty=PuzzleDifficulty.EASY,
        task_template="There's a gap in the belt at ({gap_x}, {gap_y}). Place a transport-belt to complete the drill→furnace chain.",
        generate_state=gen_t1_place_missing_belt,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_furnace),
        ]),
        validator_description="Belt gap filled, flow restored",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.IO,
        difficulty=PuzzleDifficulty.EASY,
        task_template="The inserter is missing between belt and furnace. Place an inserter at ({inserter_x}, {inserter_y}) facing EAST.",
        generate_state=gen_t1_place_inserter,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_furnace),
        ]),
        validator_description="Inserter placed, drill reaches furnace",
    ),

    # ── Tier 2: MEDIUM ────────────────────────────────────────────────────
    PuzzleTemplate(
        category=PuzzleCategory.PATH,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="Belt makes an L-turn from east to south. Verify drill reaches furnace.",
        generate_state=gen_t2_l_shaped_belt,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_furnace),
        ]),
        validator_description="L-shaped belt path connects drill to furnace",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.SMELTING,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="Two parallel smelting lines. Verify both drills reach their furnaces.",
        generate_state=gen_t2_parallel_smelting,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_furnace),
        ]),
        validator_description="Both parallel lines are connected",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.SMELTING,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="4-furnace smelting array on a single belt bus. Verify all furnaces receive ore.",
        generate_state=gen_t2_smelting_array_4,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_furnace),
        ]),
        validator_description="All 4 furnaces connected to drill via belt",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.PATH,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="Long 15-tile belt run to a chest. Verify connectivity.",
        generate_state=gen_t2_drill_to_chest_long,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_chest),
        ]),
        validator_description="Drill reaches chest over 15-tile belt",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.PATH,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="Belt makes a U-turn (east→south→west). Verify drill reaches furnace.",
        generate_state=gen_t2_u_turn_belt,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_furnace),
        ]),
        validator_description="U-turn belt connects drill to furnace",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.LAYOUT,
        difficulty=PuzzleDifficulty.MEDIUM,
        task_template="Build a complete drill→belt→inserter→furnace line starting from the ore patch at (2,2). 30×30 board.",
        generate_state=gen_t2_build_smelting_line,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_furnace),
        ]),
        validator_description="Agent builds complete smelting line from scratch",
    ),

    # ── Tier 3: HARD ──────────────────────────────────────────────────────
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.HARD,
        task_template="Iron and copper smelting lines merge onto a main bus feeding an assembler. 50×50. Verify both drills reach the assembler.",
        generate_state=gen_t3_iron_copper_smelting,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_assembler),
        ]),
        validator_description="Both iron/copper drills reach assembler via bus",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.SMELTING,
        difficulty=PuzzleDifficulty.HARD,
        task_template="8-furnace smelting array with input/output belts. Verify drills reach the output chest.",
        generate_state=gen_t3_smelting_array_8,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_chest),
        ]),
        validator_description="Drill ore reaches output chest through 8 furnaces",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.HARD,
        task_template="Full iron gear chain: drill → furnace → assembler → chest. 50×50. Verify end-to-end flow.",
        generate_state=gen_t3_iron_gear_chain,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_furnace),
            (_drill_to_furnace, _is_assembler),
            (_drill_to_furnace, _is_chest),
        ]),
        validator_description="Full drill→furnace→assembler→chest chain connected",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.HARD,
        task_template="Iron plates from left, copper plates from top feed into one assembler. 50×50. Verify both reach the assembler.",
        generate_state=gen_t3_two_resource_assembler,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_assembler),
        ]),
        validator_description="Both iron + copper drills reach assembler",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.DEBUGGING,
        difficulty=PuzzleDifficulty.HARD,
        task_template="This smelting setup has bugs: a belt gap and a wrong inserter direction. Fix them so ore reaches the chest.",
        generate_state=gen_t3_debug_broken_smelting,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_chest),
        ]),
        validator_description="Bugs fixed, drill reaches chest",
    ),

    # ── Tier 4: EXPERT ────────────────────────────────────────────────────
    PuzzleTemplate(
        category=PuzzleCategory.MULTI_ZONE,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Full main-bus factory on 100×100: 4 iron drills + 3 copper drills, smelting, bus, 2 assemblers. Verify all drills reach assemblers.",
        generate_state=gen_t4_main_bus_factory,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_assembler),
        ]),
        validator_description="All drills reach assemblers via main bus",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.MULTI_ZONE,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Dual smelting columns (iron + copper) feed a 4-lane bus with 3 assembler branches. 100×100. Verify full connectivity.",
        generate_state=gen_t4_dual_smelting_bus,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_furnace),
            (_drill_to_furnace, _is_chest),
        ]),
        validator_description="All drill→furnace→chest paths connected",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.DEBUGGING,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="100×100 factory with gaps in the main bus. Find and fill the missing belt segments so all assemblers receive items.",
        generate_state=gen_t4_debug_disconnected_bus,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_assembler),
        ]),
        validator_description="Bus gaps filled, all assemblers reachable",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Three independent production lines (gears, cables, science) each with mining→smelting→assembly. 100×100. Verify all 3 chains work.",
        generate_state=gen_t4_multi_product_factory,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_furnace),
            (_drill_to_furnace, _is_chest),
        ]),
        validator_description="All 3 production lines fully connected",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.MULTI_ZONE,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Sprawling 100×100 factory: mining at corners, smelting at edges, production in center. Verify all drills eventually reach assemblers.",
        generate_state=gen_t4_sprawling_100x100,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_assembler),
        ]),
        validator_description="Corner-to-center factory fully connected",
    ),

    # ── Tier 5: EXPERT+ ───────────────────────────────────────────────────
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Double-smelting: iron ore → iron plate → steel plate. Two stages of furnaces in series. 50×50. Verify drill reaches the output chest.",
        generate_state=gen_t5_steel_production,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_chest),
        ]),
        validator_description="Iron ore reaches steel chest through 2 smelting stages",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Mall: iron + copper smelting → bus → 3 assemblers (gears, cable, circuits). 60×60. Verify all drills reach all assemblers.",
        generate_state=gen_t5_gear_and_circuit_mall,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_assembler),
        ]),
        validator_description="Both ore types reach all 3 assemblers",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Red science factory: iron → plates → gears → science pack → lab. 4-stage chain on 60×60. Verify drills reach the lab.",
        generate_state=gen_t5_red_science_factory,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_furnace),
            (_drill_to_furnace, lambda e: e.name == "lab"),
        ]),
        validator_description="Complete red science chain: drill → furnace → assembler → lab",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Oil processing: drills → refinery (5×5) → 2 chemical plants (3×3) → chests. 60×60. Verify drill output reaches both chests.",
        generate_state=gen_t5_oil_processing,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_chest),
        ]),
        validator_description="Oil drill reaches both chemical plant output chests",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.SMELTING,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Megabase smelting: 6 electric drills, 16 steel furnaces in 2 columns, fast belts, 4 assemblers. 100×100. Verify drills reach all assemblers.",
        generate_state=gen_t5_megabase_smelting,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_assembler),
        ]),
        validator_description="All electric drills reach all 4 assemblers",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Green science factory: iron + copper → gears, cable, circuits, inserters, science packs → lab. 70×70 with 5 chained assemblers.",
        generate_state=gen_t5_green_science,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_furnace),
            (_drill_to_furnace, lambda e: e.name == "lab"),
        ]),
        validator_description="Full green science chain reaches lab",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.DEBUGGING,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="100×100 factory with 5 inserters facing the wrong direction. Everything else is correct. Find and fix all 5 to restore production.",
        generate_state=gen_t5_debug_wrong_inserters,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_chest),
        ]),
        validator_description="All 5 wrong inserters fixed, all chests reachable",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.MULTI_ZONE,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="4-lane interleaved bus (iron/copper alternating) with 5 assembler stations. 100×100. Verify all drills reach all assemblers.",
        generate_state=gen_t5_interleaved_bus,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_chest),
        ]),
        validator_description="All drills reach all 5 assembler chests via 4-lane bus",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.PRODUCTION_CHAIN,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Cascading assembly line: 3 assemblers in series (gear → inserter → science). 60×30. Verify drill reaches final chest.",
        generate_state=gen_t5_cascading_assemblers,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_chest),
        ]),
        validator_description="Drill reaches chest through 3 chained assemblers",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.SMELTING,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Symmetric smelting: central ore belt with 8 furnaces on each side (16 total). Mirror-image layout. Verify drill reaches both output chests.",
        generate_state=gen_t5_symmetric_smelting,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_chest),
        ]),
        validator_description="Drill reaches both left and right output chests",
    ),
    PuzzleTemplate(
        category=PuzzleCategory.MULTI_ZONE,
        difficulty=PuzzleDifficulty.EXPERT,
        task_template="Complete 100×100 factory: iron + copper mining/smelting, 4-lane fast bus, 5 products (gears, cable, circuits, inserters, science), 4 labs. 200+ entities.",
        generate_state=gen_t5_full_factory_100x100,
        generate_validator=lambda s, c: make_graph_validator([
            (_drill_to_furnace, _is_furnace),
            (_drill_to_furnace, _is_chest),
        ]),
        validator_description="Full factory: all drills reach furnaces and output chests",
    ),
]
