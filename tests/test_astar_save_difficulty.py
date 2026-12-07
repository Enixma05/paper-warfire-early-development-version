"""Tests for A* pathfinding around Water obstacles, Save/Load/New Game, and 3 Difficulty levels."""

import pytest
from src.core.constants import Team, Visibility, TurnSubState
from src.game.config import UnitType, TerrainType, CommandType, Difficulty
from src.game.command import Command
from src.game.battlefield import Battlefield
from src.game.fog_of_war import FogOfWarManager
from src.game.battle_resolver import BattleResolver
from src.player.player_unit import PlayerUnit
from src.enemy.enemy_unit import EnemyUnit
from src.enemy.enemy_ai import EnemyAIController
from src.core.state_manager import MatchSession, GameStateManager
from src.core.save_manager import SaveManager


def test_astar_routes_around_water_wall():
    """AI uses A* to detour around an impassable vertical Water wall."""
    bf = Battlefield(cols=24, rows=16, seed=42)
    for x in range(24):
        for y in range(16):
            bf.grid[x][y].terrain_type = TerrainType.PLAINS

    # Create a wide vertical water barrier at column 12, rows 3..10
    for y in range(3, 11):
        bf.grid[12][y].terrain_type = TerrainType.WATER

    enemy = EnemyUnit("e_scout", UnitType.PISTOL, 14, 6)
    player = PlayerUnit("p_target", UnitType.PISTOL, 10, 6)
    bf.place_unit(enemy, 14, 6)
    bf.place_unit(player, 10, 6)

    path = bf.find_path_astar(enemy, (10, 6))
    assert len(path) > 0
    assert path[0] == (14, 6)
    assert path[-1] == (10, 6)
    # Must never cross any water tile
    for px, py in path:
        assert bf.grid[px][py].terrain_type != TerrainType.WATER

    # Verify AI _move_towards_target moves toward opening (upward or downward detour), not stalled
    fow = FogOfWarManager(cols=24, rows=16, team=Team.ENEMY)
    ai = EnemyAIController(bf, fow)
    cmd = ai._move_towards_target(enemy, player, claimed=set())
    assert cmd is not None
    assert cmd.command_type == CommandType.MOVE
    # Detour requires changing y away from y=6 towards y<=2 or y>=11
    assert cmd.target_coord[1] != 6


def test_difficulty_levels_reduce_timer_and_kill_coins():
    """Easy/Normal/Hard scale planning timer, starting coins, and kill coin rewards."""
    sess_easy = MatchSession(seed=42, difficulty=Difficulty.EASY)
    sess_norm = MatchSession(seed=42, difficulty=Difficulty.NORMAL)
    sess_hard = MatchSession(seed=42, difficulty=Difficulty.HARD)

    # Strategy time decreases as difficulty increases
    assert sess_easy.planning_timer == 90.0
    assert sess_norm.planning_timer == 60.0
    assert sess_hard.planning_timer == 35.0
    assert sess_hard.planning_timer < sess_norm.planning_timer < sess_easy.planning_timer

    # Kill bounty coins decrease on Hard vs Normal vs Easy
    def kill_enemy_pistol_reward(diff: Difficulty) -> int:
        bf = Battlefield(cols=24, rows=16, seed=42)
        for x in range(1, 8):
            for y in range(1, 8):
                bf.grid[x][y].terrain_type = TerrainType.PLAINS
        fow = FogOfWarManager(cols=24, rows=16, team=Team.PLAYER)
        from src.game.config import DIFFICULTY_CONFIGS
        resolver = BattleResolver(bf, kill_reward_multiplier=DIFFICULTY_CONFIGS[diff].kill_reward_multiplier)
        p = PlayerUnit("p1", UnitType.SNIPER, 1, 2)
        e = EnemyUnit("e1", UnitType.PISTOL, 5, 2)
        e.current_hp = 10
        bf.place_unit(p, 1, 2)
        bf.place_unit(e, 5, 2)
        p.assign_command(Command("p1", CommandType.ATTACK, (5, 2)))
        res = resolver.resolve_war_phase(fow)
        return res.coins_earned_from_kills

    r_easy = kill_enemy_pistol_reward(Difficulty.EASY)
    r_norm = kill_enemy_pistol_reward(Difficulty.NORMAL)
    r_hard = kill_enemy_pistol_reward(Difficulty.HARD)
    assert r_hard < r_norm < r_easy
    assert r_hard == 15  # 25 * 0.6 = 15


def test_save_load_and_new_game(tmp_path):
    """SaveManager accurately persists and restores complete match state."""
    save_file = str(tmp_path / "test_save.json")

    mgr = GameStateManager()
    mgr.start_new_match(seed=77, difficulty=Difficulty.HARD)
    sess = mgr.session
    sess.current_turn = 5
    sess.planning_timer = 18.5
    sess.player_ctrl.coins = 345
    sess.match_log.append("Sample turn log entry")

    # Assign an upgrade & command to a player unit
    p_unit = sess.player_ctrl.get_player_units()[0]
    sess.player_ctrl.selected_unit = p_unit
    p_unit.current_hp = max(1, p_unit.max_hp - 20)
    sess.player_ctrl.assign_attack_command((12, 8))
    sess.player_fow.reveal_area(12, 8, radius=1)

    assert SaveManager.save_match(sess, filepath=save_file) is True
    assert SaveManager.has_save(filepath=save_file) is True

    # Load into fresh session
    loaded = SaveManager.load_match(filepath=save_file)
    assert loaded is not None
    assert loaded.difficulty == Difficulty.HARD
    assert loaded.current_turn == 5
    assert loaded.planning_timer == pytest.approx(18.5)
    assert loaded.player_ctrl.coins == 345
    assert "Sample turn log entry" in loaded.match_log
    assert loaded.player_fow.is_visible(12, 8) is True

    loaded_u = next(u for u in loaded.battlefield.units if u.unit_id == p_unit.unit_id)
    assert loaded_u.current_hp == p_unit.current_hp
    assert loaded_u.planned_command is not None
    assert loaded_u.planned_command.target_coord == (12, 8)
    assert loaded.player_ctrl.command_order == [p_unit.unit_id]

    # New Game starts cleanly at Turn 1 with full HP
    mgr.start_new_match(seed=88, difficulty=Difficulty.NORMAL)
    assert mgr.session.current_turn == 1
    assert mgr.session.difficulty == Difficulty.NORMAL
    assert mgr.session.player_ctrl.coins == 100
