"""Save & Load Game State Manager for Paper Warfire.
Serializes and restores complete MatchSession state to/from JSON format.
"""

import json
import os
from typing import Optional, Dict, Any, Tuple, List

from src.core.constants import Team, TurnSubState, Visibility, GRID_COLS, GRID_ROWS
from src.game.config import TerrainType, UnitType, CommandType, DEFAULT_UPGRADES, Difficulty
from src.game.command import Command
from src.player.player_unit import PlayerUnit
from src.enemy.enemy_unit import EnemyUnit
from src.core.state_manager import MatchSession

DEFAULT_SAVE_PATH = os.path.join("saves", "savegame.json")


class SaveManager:
    """Handles saving and loading MatchSession snapshots to disk."""

    @staticmethod
    def has_save(filepath: str = DEFAULT_SAVE_PATH) -> bool:
        return os.path.exists(filepath) and os.path.isfile(filepath)

    @staticmethod
    def save_match(session: MatchSession, filepath: str = DEFAULT_SAVE_PATH) -> bool:
        """Serializes active MatchSession to JSON."""
        try:
            save_dir = os.path.dirname(filepath)
            if save_dir:
                os.makedirs(save_dir, exist_ok=True)

            bf = session.battlefield
            terrain_grid = [
                [bf.grid[x][y].terrain_type.name for y in range(bf.rows)]
                for x in range(bf.cols)
            ]

            units_data: List[Dict[str, Any]] = []
            for u in bf.units:
                if not u.is_alive:
                    continue
                cmd_data = None
                if u.planned_command:
                    cmd_data = {
                        "type": u.planned_command.command_type.name,
                        "target": [u.planned_command.target_coord[0], u.planned_command.target_coord[1]],
                    }
                units_data.append({
                    "unit_id": u.unit_id,
                    "unit_type": u.unit_type.name,
                    "team": u.team.name,
                    "x": u.x,
                    "y": u.y,
                    "current_hp": u.current_hp,
                    "upgrades": list(u.upgrades.keys()),
                    "planned_command": cmd_data,
                })

            war_queue_data = [
                {
                    "unit_id": u.unit_id,
                    "type": cmd.command_type.name,
                    "target": [cmd.target_coord[0], cmd.target_coord[1]],
                }
                for u, cmd in session.war_action_queue
                if u.is_alive
            ]

            payload: Dict[str, Any] = {
                "version": "0.2",
                "difficulty": session.difficulty.value,
                "current_turn": session.current_turn,
                "turn_substate": session.turn_substate.name,
                "planning_timer": session.planning_timer,
                "war_step_timer": session.war_step_timer,
                "coins": session.player_ctrl.coins,
                "command_order": list(session.player_ctrl.command_order),
                "match_log": list(session.match_log),
                "terrain_grid": terrain_grid,
                "units": units_data,
                "war_action_queue": war_queue_data,
                "player_fow": {
                    "visibility": [
                        [session.player_fow.visibility[x][y].value for y in range(session.player_fow.rows)]
                        for x in range(session.player_fow.cols)
                    ],
                    "temporary_reveals": [list(pos) for pos in session.player_fow.temporary_reveals],
                },
                "enemy_fow": {
                    "visibility": [
                        [session.enemy_fow.visibility[x][y].value for y in range(session.enemy_fow.rows)]
                        for x in range(session.enemy_fow.cols)
                    ],
                    "temporary_reveals": [list(pos) for pos in session.enemy_fow.temporary_reveals],
                },
                "enemy_ai_memory": {
                    uid: [px, py, t_num]
                    for uid, (px, py, t_num) in session.enemy_ai.memory.last_known_positions.items()
                },
            }

            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
            return True
        except Exception:
            return False

    @staticmethod
    def load_match(filepath: str = DEFAULT_SAVE_PATH) -> Optional[MatchSession]:
        """Restores a saved MatchSession from JSON file, returning None if missing/corrupt."""
        if not SaveManager.has_save(filepath):
            return None

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)

            diff_val = data.get("difficulty", "normal")
            difficulty = Difficulty(diff_val) if diff_val in [d.value for d in Difficulty] else Difficulty.NORMAL

            session = MatchSession(difficulty=difficulty, skip_setup=True)
            session.current_turn = int(data.get("current_turn", 1))
            session.turn_substate = TurnSubState[data.get("turn_substate", "PLANNING")]
            session.planning_timer = float(data.get("planning_timer", session.rules.planning_turn_time_limit))
            session.war_step_timer = float(data.get("war_step_timer", session.war_step_interval))
            session.player_ctrl.coins = int(data.get("coins", session.player_ctrl.coins))
            session.player_ctrl.command_order = list(data.get("command_order", []))
            session.match_log = list(data.get("match_log", []))

            # Restore terrain grid
            terrain_grid = data.get("terrain_grid", [])
            for x in range(min(len(terrain_grid), session.battlefield.cols)):
                for y in range(min(len(terrain_grid[x]), session.battlefield.rows)):
                    t_name = terrain_grid[x][y]
                    session.battlefield.grid[x][y].terrain_type = TerrainType[t_name]
                    session.battlefield.grid[x][y].occupant = None

            # Restore units
            units_by_id = {}
            for u_info in data.get("units", []):
                utype = UnitType[u_info["unit_type"]]
                team = Team[u_info["team"]]
                ux, uy = int(u_info["x"]), int(u_info["y"])
                uid = str(u_info["unit_id"])
                if team == Team.PLAYER:
                    unit = PlayerUnit(uid, utype, ux, uy)
                else:
                    unit = EnemyUnit(uid, utype, ux, uy)

                unit.current_hp = int(u_info.get("current_hp", unit.max_hp))
                unit.is_alive = unit.current_hp > 0
                for upg_id in u_info.get("upgrades", []):
                    if upg_id in DEFAULT_UPGRADES:
                        unit.apply_upgrade(DEFAULT_UPGRADES[upg_id])

                cmd_data = u_info.get("planned_command")
                if cmd_data:
                    ctype = CommandType[cmd_data["type"]]
                    target = (int(cmd_data["target"][0]), int(cmd_data["target"][1]))
                    unit.assign_command(Command(uid, ctype, target))

                session.battlefield.place_unit(unit, ux, uy)
                units_by_id[uid] = unit

            # Restore war action queue if saved mid-War Phase
            session.war_action_queue = []
            for q_item in data.get("war_action_queue", []):
                uid = q_item["unit_id"]
                if uid in units_by_id:
                    ctype = CommandType[q_item["type"]]
                    target = (int(q_item["target"][0]), int(q_item["target"][1]))
                    session.war_action_queue.append((units_by_id[uid], Command(uid, ctype, target)))

            # Restore Fog of War
            for fow_key, fow_obj in [("player_fow", session.player_fow), ("enemy_fow", session.enemy_fow)]:
                fow_data = data.get(fow_key, {})
                vis_grid = fow_data.get("visibility", [])
                for x in range(min(len(vis_grid), fow_obj.cols)):
                    for y in range(min(len(vis_grid[x]), fow_obj.rows)):
                        fow_obj.visibility[x][y] = Visibility(int(vis_grid[x][y]))
                fow_obj.temporary_reveals = {
                    (int(pos[0]), int(pos[1]))
                    for pos in fow_data.get("temporary_reveals", [])
                }

            # Restore Enemy AI memory
            ai_mem = data.get("enemy_ai_memory", {})
            session.enemy_ai.memory.last_known_positions = {
                str(uid): (int(vals[0]), int(vals[1]), int(vals[2]))
                for uid, vals in ai_mem.items()
            }

            return session
        except Exception:
            return None
