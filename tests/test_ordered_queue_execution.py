"""Tests for chronological Ordered Queue execution (Option B: interleaved 1-by-1) and Skip War Phase."""

import pytest
from src.core.constants import Team, TurnSubState, Visibility
from src.game.config import UnitType, CommandType, TerrainType
from src.player.player_unit import PlayerUnit
from src.core.state_manager import GameStateManager


def test_chronological_command_order_and_step_by_step_interleaved_execution():
    state_mgr = GameStateManager()
    state_mgr.start_new_match(seed=42)
    sess = state_mgr.session

    # Clear whole map to Plains so placement and movement tests are predictable
    for x in range(sess.battlefield.cols):
        for y in range(sess.battlefield.rows):
            sess.battlefield.grid[x][y].terrain_type = TerrainType.PLAINS

    player_units = sess.player_ctrl.get_player_units()
    tank = next(u for u in player_units if u.unit_type == UnitType.TANK)
    sniper = next(u for u in player_units if u.unit_type == UnitType.SNIPER)
    artillery = next(u for u in player_units if u.unit_type == UnitType.ARTILLERY)

    # Re-locate units explicitly near west side so ranges & fog targets are guaranteed
    sess.battlefield.place_unit(tank, 1, 2)
    sess.battlefield.place_unit(sniper, 1, 6)
    sess.battlefield.place_unit(artillery, 1, 10)
    # Reset FoW around the clean initial positions
    sess.player_fow.visibility = [[Visibility.UNEXPLORED for _ in range(16)] for _ in range(24)]
    sess.player_fow.update_visibility(sess.battlefield.units)

    tank_target = (10, 2)
    sniper_dest = (3, 6)
    arty_target = (14, 12)

    assert sess.player_fow.is_visible(*tank_target) is False
    assert sess.player_fow.is_visible(*arty_target) is False

    # Assign commands in explicit order: Tank ATTACK -> Sniper MOVE -> Artillery ATTACK
    sess.player_ctrl.selected_unit = tank
    ok1, _ = sess.player_ctrl.assign_attack_command(tank_target)
    sess.player_ctrl.selected_unit = sniper
    ok2, _ = sess.player_ctrl.assign_move_command(sniper_dest)
    sess.player_ctrl.selected_unit = artillery
    ok3, _ = sess.player_ctrl.assign_attack_command(arty_target)
    assert ok1 and ok2 and ok3

    # Verify queue preserves exact assignment order (Tank, Sniper, Artillery)
    ordered = sess.player_ctrl.get_command_queue()
    assert [u for u, _ in ordered] == [tank, sniper, artillery]

    # Start War Phase -> immediately executes Step 1 (Player Tank attack)
    sess.start_war_phase()
    assert sess.turn_substate == TurnSubState.WAR_EXECUTION
    assert sess.current_acting_unit == tank
    # Tank's foggy target MUST already be visible immediately after Step 1!
    assert sess.player_fow.is_visible(*tank_target) is True
    # Sniper hasn't moved yet and Artillery hasn't fired yet!
    assert (sniper.x, sniper.y) == (1, 6)
    assert sess.player_fow.is_visible(*arty_target) is False

    # Step 2 (after 0.85s): Enemy unit #1 acts (interleaved Option B)
    state_mgr.update(0.85)
    assert sess.current_acting_unit is not None
    assert sess.current_acting_unit.team == Team.ENEMY

    # Step 3 (after another 0.85s): Player Sniper moves
    state_mgr.update(0.85)
    assert sess.current_acting_unit == sniper
    assert (sniper.x, sniper.y) == sniper_dest
    # Artillery still hasn't fired yet!
    assert sess.player_fow.is_visible(*arty_target) is False

    # Step 4: Enemy unit #2 acts
    state_mgr.update(0.85)
    assert sess.current_acting_unit.team == Team.ENEMY

    # Step 5: Player Artillery attacks different foggy tile
    state_mgr.update(0.85)
    assert sess.current_acting_unit == artillery
    assert sess.player_fow.is_visible(*arty_target) is True


def test_skip_war_phase_finishes_all_remaining_steps_immediately():
    state_mgr = GameStateManager()
    state_mgr.start_new_match(seed=42)
    sess = state_mgr.session

    for x in range(sess.battlefield.cols):
        for y in range(sess.battlefield.rows):
            sess.battlefield.grid[x][y].terrain_type = TerrainType.PLAINS

    player_units = sess.player_ctrl.get_player_units()
    tank = next(u for u in player_units if u.unit_type == UnitType.TANK)
    artillery = next(u for u in player_units if u.unit_type == UnitType.ARTILLERY)

    sess.battlefield.place_unit(tank, 1, 2)
    sess.battlefield.place_unit(artillery, 1, 10)
    sess.player_fow.visibility = [[Visibility.UNEXPLORED for _ in range(16)] for _ in range(24)]
    sess.player_fow.update_visibility(sess.battlefield.units)

    arty_target = (14, 12)
    sess.player_ctrl.selected_unit = tank
    sess.player_ctrl.assign_attack_command((10, 2))
    sess.player_ctrl.selected_unit = artillery
    sess.player_ctrl.assign_attack_command(arty_target)

    sess.start_war_phase()
    assert sess.turn_substate == TurnSubState.WAR_EXECUTION
    assert sess.player_fow.is_visible(*arty_target) is False

    # Skip immediately finishes queue and enters SUMMARY
    sess.skip_war_phase()
    assert sess.turn_substate == TurnSubState.SUMMARY
    assert len(sess.war_action_queue) == 0
    assert sess.player_fow.is_visible(*arty_target) is True
