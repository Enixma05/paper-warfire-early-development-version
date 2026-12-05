"""Tests for team-separated sprite loading (PNG & JPEG) and dead unit tile cleanup."""

import os
import pygame
import pytest

from src.core.constants import Team, TILE_SIZE
from src.game.config import UnitType, CommandType
from src.game.command import Command
from src.game.battlefield import Battlefield
from src.game.fog_of_war import FogOfWarManager
from src.game.battle_resolver import BattleResolver
from src.player.player_unit import PlayerUnit
from src.enemy.enemy_unit import EnemyUnit
from src.ui.font_manager import VectorUnitRenderer


@pytest.fixture(autouse=True)
def init_pygame_headless():
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    pygame.init()
    pygame.font.init()
    VectorUnitRenderer._sprite_cache.clear()
    yield
    VectorUnitRenderer._sprite_cache.clear()


def test_team_separated_sprites_load_for_all_units():
    """All 6 UnitTypes load distinct team sprites from assets/sprites/player and assets/sprites/enemy."""
    for utype in UnitType:
        w = utype.name
        player_sprite = VectorUnitRenderer._get_custom_sprite(Team.PLAYER, utype, 34, 34)
        enemy_sprite = VectorUnitRenderer._get_custom_sprite(Team.ENEMY, utype, 34, 34)

        assert player_sprite is not None, f"Missing player sprite for {w}"
        assert enemy_sprite is not None, f"Missing enemy sprite for {w}"
        assert player_sprite.get_size() == (34, 34)
        assert enemy_sprite.get_size() == (34, 34)
        assert player_sprite is not enemy_sprite


def test_dead_unit_sprite_removed_and_tile_reoccupiable():
    """When unit HP hits 0, it is removed from grid/units and its tile(s) can be occupied by another unit."""
    bf = Battlefield(cols=24, rows=16, seed=42)
    fow = FogOfWarManager(cols=24, rows=16, team=Team.PLAYER)
    resolver = BattleResolver(bf)

    # Clear target area to Plains so terrain passability doesn't interfere
    for x in range(1, 10):
        for y in range(1, 10):
            bf.grid[x][y].terrain_type = bf.grid[x][y].terrain_type.__class__.PLAINS

    # Enemy Tank (2x2 footprint) at (6, 4) with low HP
    enemy_tank = EnemyUnit("e_tank", UnitType.TANK, 6, 4)
    enemy_tank.current_hp = 10
    assert bf.place_unit(enemy_tank, 6, 4) is True

    # Player Sniper at (2, 4) kills enemy tank; Player Pistol at (5, 4) prepares to step onto (6, 4) next turn
    sniper = PlayerUnit("p_sniper", UnitType.SNIPER, 2, 4)
    pistol = PlayerUnit("p_pistol", UnitType.PISTOL, 5, 4)
    assert bf.place_unit(sniper, 2, 4) is True
    assert bf.place_unit(pistol, 5, 4) is True

    sniper.assign_command(Command("p_sniper", CommandType.ATTACK, (6, 4)))
    result = resolver.resolve_war_phase(fow)

    # Tank should be dead and completely removed from battlefield & all 4 footprint tiles
    assert not enemy_tank.is_alive
    assert enemy_tank in result.destroyed_units
    assert enemy_tank not in bf.units
    for tx, ty in [(6, 4), (7, 4), (6, 5), (7, 5)]:
        assert bf.get_unit_at(tx, ty) is None

    # Player pistol should now be able to reach and move onto (6, 4) and (7, 5)
    reachable = bf.get_reachable_tiles(pistol)
    assert (6, 4) in reachable
    assert (7, 5) in reachable

    pistol.assign_command(Command("p_pistol", CommandType.MOVE, (6, 4)))
    resolver.resolve_war_phase(fow)
    assert (pistol.x, pistol.y) == (6, 4)
    assert bf.get_unit_at(6, 4) == pistol


def test_direct_hp_zero_frees_tile_automatically():
    """Even if a unit's HP drops to 0 outside BattleResolver, the tile reports unoccupied and can be entered."""
    bf = Battlefield(cols=24, rows=16, seed=42)
    for x in range(1, 6):
        for y in range(1, 6):
            bf.grid[x][y].terrain_type = bf.grid[x][y].terrain_type.__class__.PLAINS

    enemy = EnemyUnit("e1", UnitType.PISTOL, 3, 3)
    player = PlayerUnit("p1", UnitType.PISTOL, 2, 3)
    bf.place_unit(enemy, 3, 3)
    bf.place_unit(player, 2, 3)

    # Simulate direct lethal damage
    enemy.take_damage(999)
    assert not enemy.is_alive

    assert bf.get_unit_at(3, 3) is None
    assert (3, 3) in bf.get_reachable_tiles(player)
    assert bf.place_unit(player, 3, 3) is True
