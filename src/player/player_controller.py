"""Player Controller for Paper Warfire.
Manages unit selection, manual coordinate input, command queue assignment,
wallet economy, and upgrade purchasing.
"""

from typing import List, Tuple, Optional, Dict
from src.core.constants import Team
from src.core.i18n import t
from src.game.config import UpgradeItem, DEFAULT_UPGRADES, EconomyConfig
from src.game.command import Command, CommandType
from src.game.base_unit import BaseUnit
from src.player.player_unit import PlayerUnit
from src.game.battlefield import Battlefield
from src.game.fog_of_war import FogOfWarManager

class PlayerController:
    def __init__(self, battlefield: Battlefield, fow_manager: FogOfWarManager, starting_coins: int = 100):
        self.battlefield = battlefield
        self.fow = fow_manager
        self.coins = starting_coins
        self.selected_unit: Optional[PlayerUnit] = None
        self.econ = EconomyConfig()
        self.is_ready = False
        self.command_order: List[str] = []  # Tracks unit_id in chronological order of command assignment

    def select_unit_at(self, x: int, y: int) -> Optional[PlayerUnit]:
        occupant = self.battlefield.get_unit_at(x, y)
        if occupant and occupant.team == Team.PLAYER and occupant.is_alive:
            self.selected_unit = occupant  # type: ignore
            return self.selected_unit
        return None

    def deselect(self) -> None:
        self.selected_unit = None

    def _record_command_order(self, unit_id: str) -> None:
        if unit_id in self.command_order:
            self.command_order.remove(unit_id)
        self.command_order.append(unit_id)

    def assign_move_command(self, target_coord: Tuple[int, int]) -> Tuple[bool, str]:
        if not self.selected_unit:
            return False, t("ctrl_no_unit")

        coord_label = self.battlefield.format_coordinate(target_coord[0], target_coord[1])
        reachable = self.battlefield.get_reachable_tiles(self.selected_unit)
        if target_coord not in reachable:
            return False, t("ctrl_unreachable", coord=coord_label)

        cmd = Command(
            unit_id=self.selected_unit.unit_id,
            command_type=CommandType.MOVE,
            target_coord=target_coord
        )
        self.selected_unit.assign_command(cmd)
        self._record_command_order(self.selected_unit.unit_id)
        return True, t("ctrl_move_ok", coord=coord_label)

    def assign_attack_command(self, target_coord: Tuple[int, int]) -> Tuple[bool, str]:
        if not self.selected_unit:
            return False, t("ctrl_no_unit")

        tx, ty = target_coord
        coord_label = self.battlefield.format_coordinate(tx, ty)
        if not self.battlefield.is_valid_coord(tx, ty):
            return False, t("ctrl_out_bounds", coord=coord_label)

        # Range check
        dist = max(abs(self.selected_unit.x - tx), abs(self.selected_unit.y - ty))
        max_range = self.selected_unit.get_effective_attack_range()
        if dist > max_range:
            return False, t("ctrl_out_range", dist=dist, max_rng=max_range)

        cmd = Command(
            unit_id=self.selected_unit.unit_id,
            command_type=CommandType.ATTACK,
            target_coord=target_coord
        )
        self.selected_unit.assign_command(cmd)
        self._record_command_order(self.selected_unit.unit_id)
        return True, t("ctrl_attack_ok", coord=coord_label)

    def cancel_unit_command(self, unit: PlayerUnit) -> None:
        unit.clear_command()
        if unit.unit_id in self.command_order:
            self.command_order.remove(unit.unit_id)

    def clear_all_commands(self) -> None:
        for u in self.get_player_units():
            u.clear_command()
        self.command_order.clear()
        self.is_ready = False

    def get_player_units(self) -> List[PlayerUnit]:
        return [u for u in self.battlefield.units if u.team == Team.PLAYER and u.is_alive]  # type: ignore

    def get_command_queue(self) -> List[Tuple[PlayerUnit, Command]]:
        units_by_id = {u.unit_id: u for u in self.get_player_units() if u.planned_command}
        queue: List[Tuple[PlayerUnit, Command]] = []
        seen = set()

        # Return commands strictly in chronological assignment order
        for uid in self.command_order:
            if uid in units_by_id and units_by_id[uid].planned_command:
                queue.append((units_by_id[uid], units_by_id[uid].planned_command))  # type: ignore
                seen.add(uid)

        # Fallback for any commands assigned directly on units bypassing assign_* helpers
        for uid, u in units_by_id.items():
            if uid not in seen and u.planned_command:
                queue.append((u, u.planned_command))

        return queue

    def add_coins(self, amount: int) -> None:
        self.coins += max(0, amount)

    def buy_upgrade(self, unit: PlayerUnit, upgrade_id: str) -> Tuple[bool, str]:
        if upgrade_id not in DEFAULT_UPGRADES:
            return False, t("ctrl_upg_unknown")

        item = DEFAULT_UPGRADES[upgrade_id]
        if self.coins < item.cost:
            return False, t("ctrl_upg_coins", cost=item.cost, coins=self.coins)

        if upgrade_id in unit.upgrades:
            return False, t("ctrl_upg_owned", name=item.name)

        self.coins -= item.cost
        unit.apply_upgrade(item)
        return True, t("ctrl_upg_ok", name=item.name, utype=unit.unit_type.value)

    def use_scan_drone(self, target_coord: Tuple[int, int]) -> Tuple[bool, str]:
        item = DEFAULT_UPGRADES["scan_drone"]
        if self.coins < item.cost:
            return False, t("ctrl_drone_coins", cost=item.cost)

        tx, ty = target_coord
        if not self.battlefield.is_valid_coord(tx, ty):
            return False, t("ctrl_drone_invalid")

        self.coins -= item.cost
        self.fow.reveal_area(tx, ty, radius=2)  # 5x5 reveal
        coord_label = self.battlefield.format_coordinate(tx, ty)
        return True, t("ctrl_drone_ok", coord=coord_label)
