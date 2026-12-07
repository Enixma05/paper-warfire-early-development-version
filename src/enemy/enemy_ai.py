"""Rule-Based AI Controller for Paper Warfire.
Operates under Fog of War compliance (No cheating).
Evaluates memory model, target scoring, movement towards strategic waypoints,
and coordinate bombardment.
"""

from typing import List, Tuple, Dict, Set, Optional
from collections import deque
import random

from src.core.constants import Team, GRID_COLS, GRID_ROWS
from src.game.config import UnitType
from src.game.command import Command, CommandType
from src.game.base_unit import BaseUnit
from src.game.battlefield import Battlefield
from src.game.fog_of_war import FogOfWarManager

class AIMemory:
    def __init__(self):
        # Maps unit_id -> (last_seen_x, last_seen_y, turn_seen)
        self.last_known_positions: Dict[str, Tuple[int, int, int]] = {}
        # List of suspected cluster coordinates
        self.suspected_clusters: List[Tuple[int, int]] = []
        # Strategic central waypoints to contest
        self.strategic_waypoints: List[Tuple[int, int]] = [
            (12, 4), (12, 8), (12, 12), (10, 6), (10, 10), (14, 6), (14, 10)
        ]

    def update_from_vision(
        self,
        battlefield: Battlefield,
        ai_fow: FogOfWarManager,
        current_turn: int
    ) -> List[BaseUnit]:
        """
        Discovers player units currently visible in AI's Fog of War.
        Updates last_known_positions.
        """
        visible_player_units: List[BaseUnit] = []
        for u in battlefield.units:
            if u.team == Team.PLAYER and u.is_alive:
                visible_tiles = [(tx, ty) for tx, ty in u.get_occupied_tiles() if ai_fow.is_visible(tx, ty)]
                if visible_tiles:
                    visible_player_units.append(u)
                    # Store the spotted tile as last known position
                    sx, sy = visible_tiles[0]
                    self.last_known_positions[u.unit_id] = (sx, sy, current_turn)

        return visible_player_units


class EnemyAIController:
    def __init__(self, battlefield: Battlefield, ai_fow: FogOfWarManager):
        self.battlefield = battlefield
        self.ai_fow = ai_fow
        self.memory = AIMemory()

    def plan_turn(self, current_turn: int) -> List[Command]:
        """
        Generates one command per living enemy unit without cheating.
        """
        enemy_units = [u for u in self.battlefield.units if u.team == Team.ENEMY and u.is_alive]
        if not enemy_units:
            return []

        # 1. Update perception & memory from legal vision
        visible_players = self.memory.update_from_vision(self.battlefield, self.ai_fow, current_turn)

        # 2. Sort units by tactical priority (Artillery/Mortar -> Sniper -> Tank -> MG -> Pistol)
        def unit_priority(u: BaseUnit) -> int:
            order = {
                UnitType.ARTILLERY: 6,
                UnitType.MORTAR: 5,
                UnitType.SNIPER: 4,
                UnitType.TANK: 3,
                UnitType.MACHINE_GUN: 2,
                UnitType.PISTOL: 1
            }
            return order.get(u.unit_type, 0)

        sorted_enemies = sorted(enemy_units, key=unit_priority, reverse=True)

        commands: List[Command] = []
        claimed_destinations: Set[Tuple[int, int]] = set()

        for enemy in sorted_enemies:
            cmd = self._plan_unit_action(enemy, visible_players, claimed_destinations, current_turn)
            if cmd:
                enemy.assign_command(cmd)
                commands.append(cmd)
                if cmd.command_type == CommandType.MOVE:
                    claimed_destinations.add(cmd.target_coord)

        return commands

    def _plan_unit_action(
        self,
        unit: BaseUnit,
        visible_players: List[BaseUnit],
        claimed_destinations: Set[Tuple[int, int]],
        current_turn: int
    ) -> Command:
        # A. Combat Mode: If visible targets are in range, ATTACK
        attack_cmd = self._try_attack_visible_target(unit, visible_players)
        if attack_cmd:
            return attack_cmd

        # B. Low HP Retreat: If critically wounded (<= 25% HP), retreat eastward
        if unit.current_hp <= unit.max_hp * 0.25:
            retreat_cmd = self._try_retreat(unit, claimed_destinations)
            if retreat_cmd:
                return retreat_cmd

        # C. Advance towards visible target if out of range
        if visible_players:
            move_to_engage = self._move_towards_target(unit, visible_players[0], claimed_destinations)
            if move_to_engage:
                return move_to_engage

        # D. Blind Bombardment on last known position
        bombard_cmd = self._try_blind_bombardment(unit, current_turn)
        if bombard_cmd:
            return bombard_cmd

        # E. Patrol Mode: Advance towards strategic central waypoints
        patrol_cmd = self._patrol_towards_waypoints(unit, claimed_destinations)
        if patrol_cmd:
            return patrol_cmd

        # Fallback: Stay idle or hold ground
        return Command(unit_id=unit.unit_id, command_type=CommandType.IDLE, target_coord=(unit.x, unit.y))

    def _try_attack_visible_target(
        self,
        unit: BaseUnit,
        visible_players: List[BaseUnit]
    ) -> Optional[Command]:
        if not visible_players:
            return None

        # Score and pick best target tile in range
        best_target_coord: Optional[Tuple[int, int]] = None
        best_score = -9999.0
        eff_range = unit.get_effective_attack_range()

        for p in visible_players:
            # Find closest visible footprint tile (or any footprint tile if visible) within range
            spotted_tiles = [
                (tx, ty) for tx, ty in p.get_occupied_tiles()
                if self.ai_fow.is_visible(tx, ty)
            ] or p.get_occupied_tiles()
            target_tile = min(spotted_tiles, key=lambda pos: max(abs(unit.x - pos[0]), abs(unit.y - pos[1])))
            dist = max(abs(unit.x - target_tile[0]), abs(unit.y - target_tile[1]))

            if dist <= eff_range:
                # Score formula: prioritize low HP + high threat - distance
                threat = getattr(p, "get_threat_score", lambda: 30.0)()
                score = (100 - p.current_hp) * 1.5 + threat - dist * 2.0
                if score > best_score:
                    best_score = score
                    best_target_coord = target_tile

        if best_target_coord:
            return Command(
                unit_id=unit.unit_id,
                command_type=CommandType.ATTACK,
                target_coord=best_target_coord
            )

        return None

    def _try_blind_bombardment(self, unit: BaseUnit, current_turn: int) -> Optional[Command]:
        """Artillery, Mortar, or Tank blind-bombarding last known player coordinates."""
        if unit.aoe_radius == 0:
            return None

        # Look for recent last known positions (within last 3 turns)
        candidates = [
            (pos_x, pos_y) for uid, (pos_x, pos_y, turn) in self.memory.last_known_positions.items()
            if current_turn - turn <= 3 and max(abs(unit.x - pos_x), abs(unit.y - pos_y)) <= unit.get_effective_attack_range()
        ]

        if candidates:
            target = candidates[0]
            return Command(
                unit_id=unit.unit_id,
                command_type=CommandType.ATTACK,
                target_coord=(target[0], target[1])
            )

        return None

    def _follow_astar_move(
        self,
        unit: BaseUnit,
        goal: Tuple[int, int],
        claimed: Set[Tuple[int, int]]
    ) -> Optional[Command]:
        """Moves unit along the shortest A* path around Water obstacles to the furthest reachable step."""
        reachable_list = self.battlefield.get_reachable_tiles(unit)
        if not reachable_list:
            return None

        reachable_set = set(reachable_list)
        path = self.battlefield.find_path_astar(unit, goal)

        # Pick the furthest valid unclaimed reachable tile along the A* path
        best_tile = None
        if len(path) > 1:
            for step in reversed(path[1:]):
                if step in reachable_set and step not in claimed and step != goal:
                    best_tile = step
                    break
                if step in reachable_set and step not in claimed and self.battlefield.can_unit_occupy(unit, step[0], step[1]):
                    best_tile = step
                    break

        # Fallback to closest unclaimed reachable tile if direct goal is blocked/surrounded
        if best_tile is None:
            min_dist = 9999
            for tx, ty in reachable_list:
                if (tx, ty) in claimed or (tx, ty) == (unit.x, unit.y):
                    continue
                dist = abs(tx - goal[0]) + abs(ty - goal[1])
                if dist < min_dist:
                    min_dist = dist
                    best_tile = (tx, ty)

        if best_tile and best_tile != (unit.x, unit.y):
            return Command(
                unit_id=unit.unit_id,
                command_type=CommandType.MOVE,
                target_coord=best_tile
            )
        return None

    def _move_towards_target(
        self,
        unit: BaseUnit,
        target: BaseUnit,
        claimed: Set[Tuple[int, int]]
    ) -> Optional[Command]:
        return self._follow_astar_move(unit, (target.x, target.y), claimed)

    def _try_retreat(self, unit: BaseUnit, claimed: Set[Tuple[int, int]]) -> Optional[Command]:
        reachable = self.battlefield.get_reachable_tiles(unit)
        if not reachable:
            return None

        # Retreat eastward towards enemy baseline (X = 23)
        best_tile = max(
            [t for t in reachable if t not in claimed],
            key=lambda t: t[0],
            default=None
        )

        if best_tile and best_tile != (unit.x, unit.y):
            return Command(
                unit_id=unit.unit_id,
                command_type=CommandType.MOVE,
                target_coord=best_tile
            )
        return None

    def _patrol_towards_waypoints(
        self,
        unit: BaseUnit,
        claimed: Set[Tuple[int, int]]
    ) -> Optional[Command]:
        # Pick nearest passable waypoint and navigate around water via A*
        passable_wps = [
            wp for wp in self.memory.strategic_waypoints
            if self.battlefield.get_tile(wp[0], wp[1]) and self.battlefield.get_tile(wp[0], wp[1]).stats.is_passable
        ]
        target_wp = min(
            passable_wps or self.memory.strategic_waypoints,
            key=lambda wp: abs(unit.x - wp[0]) + abs(unit.y - wp[1])
        )
        return self._follow_astar_move(unit, target_wp, claimed)
