"""Finite State Machine (FSM) State Manager for Paper Warfire.
Coordinates global game states (MENU, PLAYING, PAUSE, VICTORY, DEFEAT)
and in-game WEGO turn sub-states (PLANNING, WAR_EXECUTION, SUMMARY).
"""

import random
from typing import Dict, Any, Optional, Tuple, List
import pygame

from src.core.constants import (
    GameState, TurnSubState, Team, Visibility,
    COLOR_BG, COLOR_GRID, COLOR_PLAYER, COLOR_ENEMY, COLOR_ACCENT,
    COLOR_TEXT, COLOR_TEXT_DIM, COLOR_PANEL_BG, COLOR_PANEL_BORDER,
    COLOR_FOG_UNEXPLORED, COLOR_FOG_EXPLORED,
    COLOR_TERRAIN_PLAINS, COLOR_TERRAIN_WATER,
    GRID_COLS, GRID_ROWS, TILE_SIZE, GRID_OFFSET_X, GRID_OFFSET_Y
)
from src.game.config import (
    UnitType, TerrainType, GameRules, EconomyConfig, DEFAULT_UPGRADES,
    Difficulty, DIFFICULTY_CONFIGS
)
from src.game.command import Command
from src.game.base_unit import BaseUnit
from src.core.i18n import t
from src.game.battlefield import Battlefield
from src.game.fog_of_war import FogOfWarManager
from src.game.battle_resolver import BattleResolver, WarPhaseResult
from src.player.player_unit import PlayerUnit
from src.player.player_controller import PlayerController
from src.enemy.enemy_unit import EnemyUnit
from src.enemy.enemy_ai import EnemyAIController

class MatchSession:
    """Encapsulates a single battlefield match lifecycle."""
    def __init__(
        self,
        seed: Optional[int] = None,
        difficulty: Difficulty = Difficulty.NORMAL,
        skip_setup: bool = False
    ):
        self.difficulty = difficulty
        diff_cfg = DIFFICULTY_CONFIGS[difficulty]

        self.battlefield = Battlefield(cols=GRID_COLS, rows=GRID_ROWS, seed=seed)
        self.player_fow = FogOfWarManager(cols=GRID_COLS, rows=GRID_ROWS, team=Team.PLAYER)
        self.enemy_fow = FogOfWarManager(cols=GRID_COLS, rows=GRID_ROWS, team=Team.ENEMY)
        self.player_ctrl = PlayerController(
            self.battlefield,
            self.player_fow,
            starting_coins=diff_cfg.starting_coins
        )
        self.enemy_ai = EnemyAIController(self.battlefield, self.enemy_fow)
        self.rules = GameRules(planning_turn_time_limit=diff_cfg.planning_time_limit)
        self.resolver = BattleResolver(
            self.battlefield,
            self.rules,
            kill_reward_multiplier=diff_cfg.kill_reward_multiplier
        )
        self.econ = EconomyConfig()

        self.current_turn = 1
        self.turn_substate = TurnSubState.PLANNING
        self.planning_timer = self.rules.planning_turn_time_limit
        self.war_execution_timer = 0.0
        self.war_step_interval = 0.8
        self.war_step_timer = 0.0
        self.war_action_queue: List[Tuple[BaseUnit, Command]] = []
        self.current_acting_unit: Optional[BaseUnit] = None
        self.last_step_events: List[Tuple[WarPhaseResult, bool]] = []
        self.war_result: Optional[WarPhaseResult] = None
        self.match_log: List[str] = []

        if not skip_setup:
            # Setup standard initial armies (randomized within left/right border zones)
            rng = random.Random(seed) if seed is not None else random.Random()
            self._spawn_initial_squads(rng)
            # Initial vision update
            self.player_fow.update_visibility(self.battlefield.units)
            self.enemy_fow.update_visibility(self.battlefield.units)

    def _spawn_initial_squads(self, rng: Optional[random.Random] = None) -> None:
        """Deploys player & enemy squads at randomized positions near the left/right borders.
        - Player squad: strictly inside West border zone (Cols 0-3).
        - Enemy squad: strictly inside East border zone (Cols 20-23).
        Larger-footprint units are placed first to guarantee zero overlap.
        """
        rng = rng or random.Random()

        # Ensure spawn zone tiles are passable Plains
        for x in range(4):
            for y in range(GRID_ROWS):
                self.battlefield.grid[x][y].terrain_type = TerrainType.PLAINS
        for x in range(GRID_COLS - 4, GRID_COLS):
            for y in range(GRID_ROWS):
                self.battlefield.grid[x][y].terrain_type = TerrainType.PLAINS

        # Place largest-footprint units first (2x2 -> 1x2 -> 1x1) so all 6 fit cleanly
        squad_types = [
            UnitType.TANK,
            UnitType.ARTILLERY,
            UnitType.MORTAR,
            UnitType.PISTOL,
            UnitType.MACHINE_GUN,
            UnitType.SNIPER,
        ]

        # Player squad (Left border zone: columns 0..3)
        for idx, utype in enumerate(squad_types):
            u = PlayerUnit(f"P_{utype.value}_{idx+1}", utype, 0, 0)
            candidates = [
                (x, y)
                for x in range(0, 4 - u.width + 1)
                for y in range(0, GRID_ROWS - u.height + 1)
            ]
            rng.shuffle(candidates)
            for tx, ty in candidates:
                if self.battlefield.place_unit(u, tx, ty):
                    break

        # Enemy squad (Right border zone: columns 20..23)
        for idx, utype in enumerate(squad_types):
            u = EnemyUnit(f"E_{utype.value}_{idx+1}", utype, GRID_COLS - 1, 0)
            candidates = [
                (x, y)
                for x in range(GRID_COLS - 4, GRID_COLS - u.width + 1)
                for y in range(0, GRID_ROWS - u.height + 1)
            ]
            rng.shuffle(candidates)
            for tx, ty in candidates:
                if self.battlefield.place_unit(u, tx, ty):
                    break

    def start_war_phase(self) -> None:
        """Transitions from PLANNING to WAR_EXECUTION using sequential interleaved queue."""
        # 1. Capture Player commands strictly in chronological assignment order
        player_queue: List[Tuple[BaseUnit, Command]] = [
            (u, cmd) for u, cmd in self.player_ctrl.get_command_queue()
        ]
        self.player_ctrl.command_order.clear()

        # 2. AI plans its commands
        enemy_cmds = self.enemy_ai.plan_turn(self.current_turn)
        units_by_id = {u.unit_id: u for u in self.battlefield.units if u.team == Team.ENEMY and u.is_alive}
        enemy_queue: List[Tuple[BaseUnit, Command]] = [
            (units_by_id[cmd.unit_id], cmd)
            for cmd in enemy_cmds
            if cmd.unit_id in units_by_id
        ]

        # 3. Interleave queues (Option B: P1 -> E1 -> P2 -> E2 -> ...)
        self.war_action_queue = []
        max_len = max(len(player_queue), len(enemy_queue))
        for i in range(max_len):
            if i < len(player_queue):
                self.war_action_queue.append(player_queue[i])
            if i < len(enemy_queue):
                self.war_action_queue.append(enemy_queue[i])

        # 4. Initialize war phase state and execute the first action immediately
        self.turn_substate = TurnSubState.WAR_EXECUTION
        self.war_result = WarPhaseResult()
        self.last_step_events = []
        self.current_acting_unit = None

        if self.execute_next_war_step(play_audio=True):
            self.war_step_timer = self.war_step_interval
        else:
            # No actions queued; brief pause before entering SUMMARY
            self.war_step_timer = 0.4

    def execute_next_war_step(self, play_audio: bool = True) -> bool:
        """Executes the next alive unit's command from war_action_queue.
        Returns True if an action was executed, False if the queue is now empty.
        """
        while self.war_action_queue and not self.war_action_queue[0][0].is_alive:
            dead_u, _ = self.war_action_queue.pop(0)
            dead_u.clear_command()

        if not self.war_action_queue:
            self.current_acting_unit = None
            return False

        unit, cmd = self.war_action_queue.pop(0)
        self.current_acting_unit = unit
        step_res = self.resolver.execute_single_action(unit, cmd, self.player_fow, self.enemy_fow)

        if self.war_result is None:
            self.war_result = WarPhaseResult()

        # Merge step results into cumulative turn war_result
        self.war_result.move_events.extend(step_res.move_events)
        self.war_result.combat_events.extend(step_res.combat_events)
        self.war_result.destroyed_units.extend(step_res.destroyed_units)
        self.war_result.coins_earned_from_kills += step_res.coins_earned_from_kills
        self.war_result.revealed_tiles_count += step_res.revealed_tiles_count
        self.war_result.impact_coords.extend(step_res.impact_coords)

        # Record readable step logs right away
        for me in step_res.move_events:
            if not me.success and me.clashed_with:
                u_team = t("team_player") if me.unit.team == Team.PLAYER else t("team_enemy")
                self.match_log.append(t("log_clash", team=u_team, utype=me.unit.unit_type.value))
        for ce in step_res.combat_events:
            if ce.victim:
                atk_team = t("team_player") if ce.attacker.team == Team.PLAYER else t("team_enemy")
                vic_team = t("team_player") if ce.victim.team == Team.PLAYER else t("team_enemy")
                coord_str = self.battlefield.format_coordinate(ce.target_coord[0], ce.target_coord[1])
                self.match_log.append(
                    t(
                        "log_hit",
                        atk_team=atk_team,
                        atk=ce.attacker.unit_type.value,
                        vic_team=vic_team,
                        vic=ce.victim.unit_type.value,
                        dmg=ce.damage_dealt,
                        coord=coord_str,
                    )
                )
        for du in step_res.destroyed_units:
            du_team = t("team_player") if du.team == Team.PLAYER else t("team_enemy")
            self.match_log.append(t("log_destroyed", team=du_team, utype=du.unit_type.value))

        self.last_step_events.append((step_res, play_audio))
        return True

    def skip_war_phase(self) -> None:
        """Immediately executes all remaining queued actions and finishes War Phase."""
        if self.turn_substate != TurnSubState.WAR_EXECUTION:
            return
        while self.execute_next_war_step(play_audio=False):
            pass
        self.current_acting_unit = None
        self.end_war_phase()

    def end_war_phase(self) -> None:
        """Transitions from WAR_EXECUTION to SUMMARY."""
        self.turn_substate = TurnSubState.SUMMARY
        self.current_acting_unit = None
        if self.player_ctrl.selected_unit and not self.player_ctrl.selected_unit.is_alive:
            self.player_ctrl.deselect()
        # Award base income + kills + recon
        turn_income = self.econ.base_turn_income
        kill_income = self.war_result.coins_earned_from_kills if self.war_result else 0
        recon_income = (self.war_result.revealed_tiles_count if self.war_result else 0) * self.econ.recon_tile_reward
        total_gained = turn_income + kill_income + recon_income
        self.player_ctrl.add_coins(total_gained)

    def advance_to_next_turn(self) -> None:
        """Advances turn counter and resets to PLANNING substate."""
        self.current_turn += 1
        self.turn_substate = TurnSubState.PLANNING
        self.planning_timer = self.rules.planning_turn_time_limit  # Reset countdown timer (BUG-012)
        self.war_result = None
        self.war_action_queue.clear()
        self.last_step_events.clear()
        self.current_acting_unit = None
        self.player_ctrl.deselect()
        self.player_ctrl.command_order.clear()
        self.player_fow.clear_temporary_reveals()
        self.enemy_fow.clear_temporary_reveals()
        self.player_fow.update_visibility(self.battlefield.units)
        self.enemy_fow.update_visibility(self.battlefield.units)

    def check_match_end(self) -> Optional[GameState]:
        """Evaluates absolute win/loss conditions."""
        alive_players = [u for u in self.battlefield.units if u.team == Team.PLAYER and u.is_alive]
        alive_enemies = [u for u in self.battlefield.units if u.team == Team.ENEMY and u.is_alive]

        if len(alive_enemies) == 0 and len(alive_players) > 0:
            return GameState.VICTORY
        if len(alive_players) == 0:
            return GameState.DEFEAT
        if self.current_turn > self.rules.max_turns:
            return GameState.DEFEAT

        return None


class GameStateManager:
    def __init__(self):
        self.state = GameState.MENU
        self.difficulty = Difficulty.NORMAL
        self.session: Optional[MatchSession] = None
        self.camera_x = 0
        self.camera_y = 0

    def cycle_difficulty(self) -> Difficulty:
        order = [Difficulty.EASY, Difficulty.NORMAL, Difficulty.HARD]
        idx = (order.index(self.difficulty) + 1) % len(order)
        self.difficulty = order[idx]
        return self.difficulty

    def start_new_match(self, seed: Optional[int] = None, difficulty: Optional[Difficulty] = None) -> None:
        if difficulty is not None:
            self.difficulty = difficulty
        self.session = MatchSession(seed=seed, difficulty=self.difficulty)
        self.state = GameState.PLAYING

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.state == GameState.MENU:
            # Menu event handling is plugged via UI
            pass
        elif self.state == GameState.PLAYING:
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p):
                self.state = GameState.PAUSE
        elif self.state == GameState.PAUSE:
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_p):
                self.state = GameState.PLAYING

    def update(self, dt: float) -> None:
        if self.state == GameState.PLAYING and self.session:
            # Planning phase countdown timer (BUG-012)
            if self.session.turn_substate == TurnSubState.PLANNING:
                self.session.planning_timer -= dt
                if self.session.planning_timer <= 0.0:
                    self.session.planning_timer = 0.0
                    self.session.start_war_phase()

            elif self.session.turn_substate == TurnSubState.WAR_EXECUTION:
                self.session.war_step_timer -= dt
                if self.session.war_step_timer <= 0.0:
                    if self.session.execute_next_war_step(play_audio=True):
                        self.session.war_step_timer = self.session.war_step_interval
                    else:
                        self.session.end_war_phase()
                        # Check match end after all queued steps resolve
                        end_state = self.session.check_match_end()
                        if end_state:
                            self.state = end_state

