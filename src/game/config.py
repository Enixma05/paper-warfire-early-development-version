"""Game balance configuration and data-driven mechanics.
Designed to be easily modified when design specs/documents are tweaked.
"""

import json
import os
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Dict, Tuple, Any, Optional
from src.game.command import Command, CommandType

class UnitType(Enum):
    PISTOL = "Pistol"
    MACHINE_GUN = "Machine Gun"
    SNIPER = "Sniper"
    TANK = "Tank"
    MORTAR = "Mortar"
    ARTILLERY = "Artillery"


@dataclass
class UnitStats:
    name: str
    unit_type: UnitType
    max_hp: int
    move_range: int
    attack_range: int
    base_damage: int
    aoe_radius: int  # 0 = single tile (1x1), 1 = 3x3 area
    width: int       # Tile footprint width
    height: int      # Tile footprint height
    sight_range: int # Vision range for Fog of War
    armor_mitigation: float = 0.0  # Natural armor (e.g. 0.10 for Tank)
    description: str = ""


# Default unit balance table based on GDD & combat specs
DEFAULT_UNIT_STATS: Dict[UnitType, UnitStats] = {
    UnitType.PISTOL: UnitStats(
        name="Pistol Unit",
        unit_type=UnitType.PISTOL,
        max_hp=70,
        move_range=4,
        attack_range=6,
        base_damage=25,
        aoe_radius=0,
        width=1,
        height=1,
        sight_range=4,
        armor_mitigation=0.0,
        description="Light infantry, fast scout, direct single-tile shot."
    ),
    UnitType.MACHINE_GUN: UnitStats(
        name="Machine Gun",
        unit_type=UnitType.MACHINE_GUN,
        max_hp=90,
        move_range=3,
        attack_range=8,
        base_damage=20,
        aoe_radius=1,  # 3x3 AoE
        width=1,
        height=1,
        sight_range=4,
        armor_mitigation=0.0,
        description="Area suppression unit, damages target and adjacent tiles."
    ),
    UnitType.SNIPER: UnitStats(
        name="Sniper Unit",
        unit_type=UnitType.SNIPER,
        max_hp=60,
        move_range=2,
        attack_range=12,
        base_damage=60,
        aoe_radius=0,
        width=1,
        height=1,
        sight_range=5,
        armor_mitigation=0.0,
        description="Long range marksman, high single-target burst damage."
    ),
    UnitType.TANK: UnitStats(
        name="Tank Unit",
        unit_type=UnitType.TANK,
        max_hp=200,
        move_range=3,
        attack_range=15,
        base_damage=50,  # 40-60 range avg
        aoe_radius=1,  # 3x3 AoE
        width=2,
        height=2,      # Footprint representation
        sight_range=4,
        armor_mitigation=0.10,  # 10% damage reduction
        description="Heavy vanguard, absorbs damage with AoE cannon fire."
    ),
    UnitType.MORTAR: UnitStats(
        name="Mortar Unit",
        unit_type=UnitType.MORTAR,
        max_hp=100,
        move_range=2,
        attack_range=18,
        base_damage=30,
        aoe_radius=1,  # 3x3 AoE
        width=1,
        height=2,
        sight_range=4,
        armor_mitigation=0.0,
        description="Mid-range artillery, arced trajectory over obstacles."
    ),
    UnitType.ARTILLERY: UnitStats(
        name="Artillery Unit",
        unit_type=UnitType.ARTILLERY,
        max_hp=120,
        move_range=1,
        attack_range=25,
        base_damage=70,
        aoe_radius=1,  # 3x3 AoE
        width=2,
        height=2,
        sight_range=3,
        armor_mitigation=0.0,
        description="Heavy siege weapon, extreme range bombardment."
    ),
}


class TerrainType(Enum):
    PLAINS = "Plains"
    WATER = "Water"


@dataclass
class TerrainStats:
    name: str
    terrain_type: TerrainType
    move_cost: float
    defense_multiplier: float  # Multiplier on incoming damage (lower = more cover)
    is_passable: bool
    blocks_vision: bool


DEFAULT_TERRAIN_STATS: Dict[TerrainType, TerrainStats] = {
    TerrainType.PLAINS: TerrainStats(
        name="Plains / Grass",
        terrain_type=TerrainType.PLAINS,
        move_cost=1.0,
        defense_multiplier=1.0,
        is_passable=True,
        blocks_vision=False
    ),
    TerrainType.WATER: TerrainStats(
        name="Water",
        terrain_type=TerrainType.WATER,
        move_cost=999.0,         # Impassable
        defense_multiplier=1.0,
        is_passable=False,
        blocks_vision=False
    ),
}


_DEFAULT_ECONOMY_DATA: Dict[str, Any] = {
    "base_turn_income": 50,
    "recon_tile_reward": 1,
    "kill_rewards": {
        UnitType.PISTOL: 25,
        UnitType.MACHINE_GUN: 40,
        UnitType.SNIPER: 40,
        UnitType.TANK: 75,
        UnitType.MORTAR: 75,
        UnitType.ARTILLERY: 75,
    },
}


@dataclass
class EconomyConfig:
    base_turn_income: int = field(default_factory=lambda: int(_DEFAULT_ECONOMY_DATA["base_turn_income"]))
    kill_rewards: Dict[UnitType, int] = field(default_factory=lambda: dict(_DEFAULT_ECONOMY_DATA["kill_rewards"]))
    recon_tile_reward: int = field(default_factory=lambda: int(_DEFAULT_ECONOMY_DATA["recon_tile_reward"]))  # Coins per newly revealed tile


@dataclass
class UpgradeItem:
    id: str
    name: str
    cost: int
    description: str
    damage_boost_pct: float = 0.0     # e.g. 0.15 (+15%)
    range_bonus: int = 0              # e.g. +2 attack range
    vision_bonus: int = 0             # e.g. +1 sight range
    aoe_falloff_mitigation: float = 0.0 # Reduces distance falloff penalty


DEFAULT_UPGRADES: Dict[str, UpgradeItem] = {
    "penetration": UpgradeItem(
        id="penetration",
        name="Penetration Shells",
        cost=120,
        description="+15% damage to attacks",
        damage_boost_pct=0.15
    ),
    "scope": UpgradeItem(
        id="scope",
        name="Extended Scope",
        cost=100,
        description="+2 attack range, +1 vision range",
        range_bonus=2,
        vision_bonus=1
    ),
    "magazine": UpgradeItem(
        id="magazine",
        name="High-Capacity Magazine",
        cost=90,
        description="Reduces AoE edge damage penalty by 20%",
        aoe_falloff_mitigation=0.20
    ),
    "scan_drone": UpgradeItem(
        id="scan_drone",
        name="Scan Drone",
        cost=80,
        description="Reveals a 5x5 tile area for 1 turn (Consumable)"
    )
}


class Difficulty(Enum):
    EASY = "easy"
    NORMAL = "normal"
    HARD = "hard"


@dataclass
class DifficultyConfig:
    difficulty: Difficulty
    planning_time_limit: float
    kill_reward_multiplier: float
    starting_coins: int


DIFFICULTY_CONFIGS: Dict[Difficulty, DifficultyConfig] = {
    Difficulty.EASY: DifficultyConfig(
        difficulty=Difficulty.EASY,
        planning_time_limit=90.0,
        kill_reward_multiplier=1.5,
        starting_coins=120,
    ),
    Difficulty.NORMAL: DifficultyConfig(
        difficulty=Difficulty.NORMAL,
        planning_time_limit=60.0,
        kill_reward_multiplier=1.0,
        starting_coins=100,
    ),
    Difficulty.HARD: DifficultyConfig(
        difficulty=Difficulty.HARD,
        planning_time_limit=35.0,
        kill_reward_multiplier=0.6,
        starting_coins=80,
    ),
}


_DEFAULT_RULES_DATA: Dict[str, Any] = {
    "max_turns": 25,
    "planning_turn_time_limit": 60.0,
    "contact_damage_on_collision": 10,
    "aoe_falloff_center_mult": 1.0,
    "aoe_falloff_surround_mult": 0.5,
}


@dataclass
class GameRules:
    max_turns: int = field(default_factory=lambda: int(_DEFAULT_RULES_DATA["max_turns"]))
    planning_turn_time_limit: float = field(default_factory=lambda: float(_DEFAULT_RULES_DATA["planning_turn_time_limit"]))
    contact_damage_on_collision: int = field(default_factory=lambda: int(_DEFAULT_RULES_DATA["contact_damage_on_collision"]))
    aoe_falloff_center_mult: float = field(default_factory=lambda: float(_DEFAULT_RULES_DATA["aoe_falloff_center_mult"]))
    aoe_falloff_surround_mult: float = field(default_factory=lambda: float(_DEFAULT_RULES_DATA["aoe_falloff_surround_mult"]))


def _read_json_safe(path: str) -> Optional[Dict[str, Any]]:
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else None
    except Exception:
        return None


def load_game_configs(config_dir: str = "config") -> None:
    """Loads balance overrides from JSON files inside config/ (unit, difficulty, economy, rules)."""
    # 1. unit.json
    unit_data = _read_json_safe(os.path.join(config_dir, "unit.json"))
    if unit_data:
        for key, vals in unit_data.items():
            if key in UnitType.__members__ and isinstance(vals, dict):
                utype = UnitType[key]
                base = DEFAULT_UNIT_STATS[utype]
                DEFAULT_UNIT_STATS[utype] = UnitStats(
                    name=str(vals.get("name", base.name)),
                    unit_type=utype,
                    max_hp=int(vals.get("max_hp", base.max_hp)),
                    move_range=int(vals.get("move_range", base.move_range)),
                    attack_range=int(vals.get("attack_range", base.attack_range)),
                    base_damage=int(vals.get("base_damage", base.base_damage)),
                    aoe_radius=int(vals.get("aoe_radius", base.aoe_radius)),
                    width=int(vals.get("width", base.width)),
                    height=int(vals.get("height", base.height)),
                    sight_range=int(vals.get("sight_range", base.sight_range)),
                    armor_mitigation=float(vals.get("armor_mitigation", base.armor_mitigation)),
                    description=str(vals.get("description", base.description)),
                )

    # 2. difficulty.json
    diff_data = _read_json_safe(os.path.join(config_dir, "difficulty.json"))
    if diff_data:
        for diff in Difficulty:
            vals = diff_data.get(diff.value)
            if isinstance(vals, dict):
                base = DIFFICULTY_CONFIGS[diff]
                DIFFICULTY_CONFIGS[diff] = DifficultyConfig(
                    difficulty=diff,
                    planning_time_limit=float(vals.get("planning_time_limit", base.planning_time_limit)),
                    kill_reward_multiplier=float(vals.get("kill_reward_multiplier", base.kill_reward_multiplier)),
                    starting_coins=int(vals.get("starting_coins", base.starting_coins)),
                )

    # 3. economy.json (rewards + shop upgrades)
    econ_data = _read_json_safe(os.path.join(config_dir, "economy.json"))
    if econ_data:
        if "base_turn_income" in econ_data:
            _DEFAULT_ECONOMY_DATA["base_turn_income"] = int(econ_data["base_turn_income"])
        if "recon_tile_reward" in econ_data:
            _DEFAULT_ECONOMY_DATA["recon_tile_reward"] = int(econ_data["recon_tile_reward"])
        kr = econ_data.get("kill_rewards")
        if isinstance(kr, dict):
            for key, amount in kr.items():
                if key in UnitType.__members__:
                    _DEFAULT_ECONOMY_DATA["kill_rewards"][UnitType[key]] = int(amount)
        upgs = econ_data.get("upgrades")
        if isinstance(upgs, dict):
            for uid, vals in upgs.items():
                if isinstance(vals, dict):
                    base_u = DEFAULT_UPGRADES.get(uid)
                    DEFAULT_UPGRADES[uid] = UpgradeItem(
                        id=uid,
                        name=str(vals.get("name", base_u.name if base_u else uid)),
                        cost=int(vals.get("cost", base_u.cost if base_u else 100)),
                        description=str(vals.get("description", base_u.description if base_u else "")),
                        damage_boost_pct=float(vals.get("damage_boost_pct", base_u.damage_boost_pct if base_u else 0.0)),
                        range_bonus=int(vals.get("range_bonus", base_u.range_bonus if base_u else 0)),
                        vision_bonus=int(vals.get("vision_bonus", base_u.vision_bonus if base_u else 0)),
                        aoe_falloff_mitigation=float(vals.get("aoe_falloff_mitigation", base_u.aoe_falloff_mitigation if base_u else 0.0)),
                    )

    # 4. rules.json
    rules_data = _read_json_safe(os.path.join(config_dir, "rules.json"))
    if rules_data:
        for key in ("max_turns", "planning_turn_time_limit", "contact_damage_on_collision", "aoe_falloff_center_mult", "aoe_falloff_surround_mult"):
            if key in rules_data:
                _DEFAULT_RULES_DATA[key] = rules_data[key]


# Automatically load config/ JSON files on module import
load_game_configs()
