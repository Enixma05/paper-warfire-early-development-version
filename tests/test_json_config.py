"""Tests for JSON-driven game configuration loading (config/unit.json, difficulty.json, economy.json, rules.json)."""

import json
import pytest

from src.game.config import (
    UnitType, Difficulty, DEFAULT_UNIT_STATS, DIFFICULTY_CONFIGS,
    DEFAULT_UPGRADES, EconomyConfig, GameRules, load_game_configs
)


def test_default_json_configs_load_cleanly():
    load_game_configs("config")
    assert DEFAULT_UNIT_STATS[UnitType.TANK].max_hp == 200
    assert DIFFICULTY_CONFIGS[Difficulty.HARD].planning_time_limit == 35.0
    assert EconomyConfig().base_turn_income == 50
    assert GameRules().max_turns == 25


def test_custom_json_overrides_unit_difficulty_economy_and_rules(tmp_path):
    cfg_dir = tmp_path / "custom_cfg"
    cfg_dir.mkdir()

    (cfg_dir / "unit.json").write_text(json.dumps({
        "PISTOL": {"max_hp": 115, "base_damage": 33}
    }), encoding="utf-8")
    (cfg_dir / "difficulty.json").write_text(json.dumps({
        "hard": {"planning_time_limit": 20.0, "kill_reward_multiplier": 0.5, "starting_coins": 50}
    }), encoding="utf-8")
    (cfg_dir / "economy.json").write_text(json.dumps({
        "base_turn_income": 75,
        "upgrades": {"penetration": {"cost": 150}}
    }), encoding="utf-8")
    (cfg_dir / "rules.json").write_text(json.dumps({
        "max_turns": 30
    }), encoding="utf-8")

    try:
        load_game_configs(str(cfg_dir))
        assert DEFAULT_UNIT_STATS[UnitType.PISTOL].max_hp == 115
        assert DEFAULT_UNIT_STATS[UnitType.PISTOL].base_damage == 33
        assert DIFFICULTY_CONFIGS[Difficulty.HARD].planning_time_limit == 20.0
        assert DIFFICULTY_CONFIGS[Difficulty.HARD].kill_reward_multiplier == 0.5
        assert DIFFICULTY_CONFIGS[Difficulty.HARD].starting_coins == 50
        assert EconomyConfig().base_turn_income == 75
        assert DEFAULT_UPGRADES["penetration"].cost == 150
        assert GameRules().max_turns == 30
    finally:
        # Restore project defaults so subsequent tests aren't affected
        load_game_configs("config")
