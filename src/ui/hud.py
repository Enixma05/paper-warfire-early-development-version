"""In-Game Heads-Up Display (HUD) for Paper Warfire.
Renders Top Status Header, Right Tactical Command Panel, Unit Inspector,
Command Queue list, and action buttons.
"""

from typing import Tuple, Optional, List, Callable
import pygame

from src.core.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, COLOR_TEXT, COLOR_TEXT_DIM,
    COLOR_ACCENT, COLOR_PLAYER, COLOR_ENEMY, COLOR_PANEL_BG,
    COLOR_PANEL_BORDER, TurnSubState, Team
)
from src.core.i18n import Localization, t
from src.game.config import CommandType, DEFAULT_UPGRADES
from src.game.base_unit import BaseUnit
from src.game.battlefield import Battlefield
from src.player.player_unit import PlayerUnit
from src.player.player_controller import PlayerController
from src.core.state_manager import MatchSession
from src.ui.font_manager import FontManager
from src.ui.coord_input import CoordinateInputBox

class Button:
    def __init__(self, rect: pygame.Rect, text: str, callback: Callable, color: Tuple[int, int, int] = (45, 50, 60)):
        self.rect = rect
        self.text = text
        self.callback = callback
        self.color = color
        self.is_hovered = False

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.callback()
                return True
        return False

    def render(self, surface: pygame.Surface, is_active: bool = False) -> None:
        bg = COLOR_ACCENT if is_active else ((60, 68, 82) if self.is_hovered else self.color)
        text_col = (20, 20, 25) if is_active else COLOR_TEXT

        pygame.draw.rect(surface, bg, self.rect, border_radius=3)
        pygame.draw.rect(surface, COLOR_PANEL_BORDER, self.rect, 1, border_radius=3)
        FontManager.render_text(surface, self.text, self.rect.centerx, self.rect.centery, size=14, color=text_col, center=True)


class InGameHUD:
    def __init__(
        self,
        session: MatchSession,
        on_toggle_help: Optional[Callable] = None,
        on_toggle_fullscreen: Optional[Callable] = None,
        is_fullscreen: Optional[Callable[[], bool]] = None,
    ):
        self.session = session
        self.on_toggle_help = on_toggle_help
        self.on_toggle_fullscreen = on_toggle_fullscreen
        self.is_fullscreen = is_fullscreen
        self.coord_input = CoordinateInputBox(SCREEN_WIDTH - 290, 250, width=170, height=28)
        self.current_action_mode: Optional[CommandType] = None
        self.status_feedback: str = ""
        self.inspected_enemy: Optional[BaseUnit] = None  # Enemy inspection (BUG-011)

        # Header utility buttons (Fullscreen toggle, Language switch & In-game Guide)
        self.btn_fullscreen = Button(
            pygame.Rect(SCREEN_WIDTH - 208, 11, 60, 28),
            "FULL",
            self._toggle_fullscreen,
            color=(55, 60, 75)
        )
        self.btn_lang = Button(
            pygame.Rect(SCREEN_WIDTH - 140, 11, 68, 28),
            "EN/ID",
            self._toggle_language,
            color=(65, 60, 45)
        )
        self.btn_help = Button(
            pygame.Rect(SCREEN_WIDTH - 62, 11, 42, 28),
            "?",
            self._open_help,
            color=(45, 60, 85)
        )

        # Setup persistent buttons
        panel_x = SCREEN_WIDTH - 300
        self.btn_move = Button(
            pygame.Rect(panel_x + 10, 200, 80, 28),
            t("btn_move"),
            lambda: self.set_action_mode(CommandType.MOVE)
        )
        self.btn_attack = Button(
            pygame.Rect(panel_x + 100, 200, 80, 28),
            t("btn_attack"),
            lambda: self.set_action_mode(CommandType.ATTACK)
        )
        self.btn_cancel_action = Button(
            pygame.Rect(panel_x + 190, 200, 85, 28),
            t("btn_cancel"),
            self.cancel_selected_action
        )
        self.btn_confirm = Button(
            pygame.Rect(panel_x + 190, 250, 95, 28),
            t("btn_confirm"),
            self.confirm_current_action,
            color=(40, 100, 60)
        )
        self.btn_ready = Button(
            pygame.Rect(panel_x + 15, 630, 260, 36),
            t("btn_ready_plan"),
            self.on_ready_clicked,
            color=(180, 130, 40)
        )

        # Upgrade Shop Buttons (spend coins during PLANNING phase)
        self.btn_upg_pen = Button(
            pygame.Rect(panel_x + 15, 488, 130, 28),
            t("btn_pen"),
            lambda: self.buy_upgrade_for_selected("penetration"),
            color=(45, 60, 80)
        )
        self.btn_upg_scope = Button(
            pygame.Rect(panel_x + 155, 488, 130, 28),
            t("btn_scope"),
            lambda: self.buy_upgrade_for_selected("scope"),
            color=(45, 60, 80)
        )
        self.btn_upg_mag = Button(
            pygame.Rect(panel_x + 15, 522, 130, 28),
            t("btn_mag"),
            lambda: self.buy_upgrade_for_selected("magazine"),
            color=(45, 60, 80)
        )
        self.btn_upg_drone = Button(
            pygame.Rect(panel_x + 155, 522, 130, 28),
            t("btn_drone"),
            self.deploy_scan_drone,
            color=(50, 80, 65)
        )

    def _toggle_fullscreen(self) -> None:
        if self.on_toggle_fullscreen:
            self.on_toggle_fullscreen()

    def _toggle_language(self) -> None:
        Localization.toggle_lang()

    def _open_help(self) -> None:
        if self.on_toggle_help:
            self.on_toggle_help()

    def set_action_mode(self, mode: CommandType) -> None:
        if self.session.turn_substate != TurnSubState.PLANNING:
            return
        self.current_action_mode = mode
        if mode == CommandType.MOVE:
            self.status_feedback = t("fb_select_move")
        elif mode == CommandType.ATTACK:
            self.status_feedback = t("fb_select_attack")

    def cancel_selected_action(self) -> None:
        if self.session.turn_substate != TurnSubState.PLANNING:
            return
        if self.session.player_ctrl.selected_unit:
            self.session.player_ctrl.cancel_unit_command(self.session.player_ctrl.selected_unit)
            self.status_feedback = t("fb_order_cleared")
        self.current_action_mode = None
        self.coord_input.clear()

    def confirm_current_action(self) -> None:
        if self.session.turn_substate != TurnSubState.PLANNING:
            return
        ctrl = self.session.player_ctrl
        if not ctrl.selected_unit:
            self.status_feedback = t("fb_select_unit_first")
            return

        if self.current_action_mode == CommandType.ATTACK:
            target = self.coord_input.parsed_coord
            if target:
                success, msg = ctrl.assign_attack_command(target)
                self.status_feedback = msg
                if success:
                    self.current_action_mode = None
                    self.coord_input.clear()
            else:
                self.status_feedback = t("fb_invalid_coord")
        elif self.current_action_mode == CommandType.MOVE:
            target = self.coord_input.parsed_coord
            if target:
                success, msg = ctrl.assign_move_command(target)
                self.status_feedback = msg
                if success:
                    self.current_action_mode = None
                    self.coord_input.clear()

    def on_ready_clicked(self) -> None:
        if self.session.turn_substate == TurnSubState.PLANNING:
            self.session.start_war_phase()
            self.status_feedback = t("fb_executing")
        elif self.session.turn_substate == TurnSubState.WAR_EXECUTION:
            self.session.skip_war_phase()
        elif self.session.turn_substate == TurnSubState.SUMMARY:
            self.session.advance_to_next_turn()
            self.inspected_enemy = None
            self.status_feedback = t("fb_turn_start", turn=self.session.current_turn)

    def buy_upgrade_for_selected(self, upgrade_id: str) -> None:
        if self.session.turn_substate != TurnSubState.PLANNING:
            return
        ctrl = self.session.player_ctrl
        if not ctrl.selected_unit:
            self.status_feedback = t("fb_need_unit_upgrade")
            return
        success, msg = ctrl.buy_upgrade(ctrl.selected_unit, upgrade_id)
        self.status_feedback = msg

    def deploy_scan_drone(self) -> None:
        if self.session.turn_substate != TurnSubState.PLANNING:
            return
        target = self.coord_input.parsed_coord
        if not target:
            self.status_feedback = t("fb_need_coord_drone")
            return
        success, msg = self.session.player_ctrl.use_scan_drone(target)
        self.status_feedback = msg

    def handle_event(self, event: pygame.event.Event) -> None:
        # Always allow Fullscreen, Language toggle, and Help guide buttons in header
        if self.btn_fullscreen.handle_event(event):
            return
        if self.btn_lang.handle_event(event):
            return
        if self.btn_help.handle_event(event):
            return

        # During SUMMARY or WAR phase, lock command inputs (BUG-013)
        if self.session.turn_substate == TurnSubState.SUMMARY:
            self.btn_ready.handle_event(event)
            return

        if self.session.turn_substate == TurnSubState.WAR_EXECUTION:
            # Allow Skip button clicks during sequential War Execution
            self.btn_ready.handle_event(event)
            return

        # Pass to coordinate input box
        confirmed_coord = self.coord_input.handle_event(event)
        if confirmed_coord is not None:
            self.confirm_current_action()

        # Handle UI buttons
        self.btn_move.handle_event(event)
        self.btn_attack.handle_event(event)
        self.btn_cancel_action.handle_event(event)
        self.btn_confirm.handle_event(event)
        self.btn_upg_pen.handle_event(event)
        self.btn_upg_scope.handle_event(event)
        self.btn_upg_mag.handle_event(event)
        self.btn_upg_drone.handle_event(event)
        self.btn_ready.handle_event(event)

    def render(self, surface: pygame.Surface) -> None:
        self._render_header(surface)
        self._render_tactical_panel(surface)
        self._render_bottom_bar(surface)

    def _render_header(self, surface: pygame.Surface) -> None:
        # Header background
        header_rect = pygame.Rect(0, 0, SCREEN_WIDTH, 50)
        pygame.draw.rect(surface, COLOR_PANEL_BG, header_rect)
        pygame.draw.line(surface, COLOR_PANEL_BORDER, (0, 50), (SCREEN_WIDTH, 50), 2)

        # Title
        FontManager.render_text(surface, "PAPER WARFIRE", 20, 15, size=20, color=COLOR_TEXT)

        # Turn Counter
        turn_str = t("hud_turn", curr=self.session.current_turn, max=self.session.rules.max_turns)
        FontManager.render_text(surface, turn_str, 185, 17, size=14, color=COLOR_ACCENT)

        # Planning Timer (BUG-012)
        if self.session.turn_substate == TurnSubState.PLANNING:
            sec = max(0, int(self.session.planning_timer))
            col = (255, 80, 80) if sec <= 10 else (240, 200, 60)
            FontManager.render_text(surface, t("hud_timer", sec=sec), 330, 17, size=14, color=col)

        # Phase Banner
        if self.session.turn_substate == TurnSubState.PLANNING:
            phase_text = t("hud_phase_planning")
            phase_col = COLOR_ACCENT
        elif self.session.turn_substate == TurnSubState.WAR_EXECUTION:
            phase_text = t("hud_phase_war")
            phase_col = COLOR_ENEMY
        else:
            phase_text = t("hud_phase_summary")
            phase_col = (80, 200, 120)

        FontManager.render_text(surface, phase_text, 495, 17, size=14, color=phase_col, center=True)

        # Coin Wallet
        coin_str = t("hud_coins", coins=self.session.player_ctrl.coins)
        FontManager.render_text(surface, coin_str, 650, 17, size=14, color=(240, 210, 60))

        # Squad Counters
        alive_players = len(self.session.player_ctrl.get_player_units())
        alive_enemies = len([u for u in self.session.battlefield.units if u.team == Team.ENEMY and u.is_alive])
        squad_str = t("hud_squad", p=alive_players, e=alive_enemies)
        FontManager.render_text(surface, squad_str, 805, 17, size=14, color=COLOR_TEXT_DIM)

        # Header utility buttons (Fullscreen, Language & Help)
        fs_active = self.is_fullscreen() if self.is_fullscreen else False
        self.btn_fullscreen.text = t("hud_fs_exit") if fs_active else t("hud_fs_enter")
        self.btn_lang.text = t("hud_lang_short")
        self.btn_help.text = t("hud_help_short")
        self.btn_fullscreen.render(surface, is_active=fs_active)
        self.btn_lang.render(surface)
        self.btn_help.render(surface)

    def _render_tactical_panel(self, surface: pygame.Surface) -> None:
        panel_x = SCREEN_WIDTH - 300
        panel_rect = pygame.Rect(panel_x, 50, 300, SCREEN_HEIGHT - 80)
        pygame.draw.rect(surface, COLOR_PANEL_BG, panel_rect)
        pygame.draw.line(surface, COLOR_PANEL_BORDER, (panel_x, 50), (panel_x, SCREEN_HEIGHT - 30), 2)

        # 1. Unit Inspector Section (Friendly Unit or Hostile Unit Intel - BUG-011)
        if self.inspected_enemy:
            ene = self.inspected_enemy
            FontManager.render_text(surface, t("hud_inspector_hostile"), panel_x + 15, 60, size=14, color=COLOR_ENEMY)
            unit_title = f"{ene.unit_type.value} [{ene.unit_id}]"
            FontManager.render_text(surface, unit_title, panel_x + 15, 80, size=16, color=COLOR_ENEMY)

            hp_str = t("hud_hp", curr=ene.current_hp, max=ene.max_hp)
            FontManager.render_text(surface, hp_str, panel_x + 15, 104, size=14, color=(240, 120, 120))

            stats_str = t("hud_stats", move=ene.move_range, rng=ene.get_effective_attack_range())
            FontManager.render_text(surface, stats_str, panel_x + 15, 124, size=13, color=COLOR_TEXT_DIM)

            aoe_str = t("hud_aoe_3x3") if ene.aoe_radius else t("hud_aoe_single")
            dmg_str = t("hud_dmg", dmg=ene.get_effective_damage(), aoe=aoe_str)
            FontManager.render_text(surface, dmg_str, panel_x + 15, 142, size=13, color=COLOR_TEXT_DIM)

            FontManager.render_text(surface, t("hud_hostile_locked"), panel_x + 15, 162, size=11, color=COLOR_ENEMY)
        else:
            sel = self.session.player_ctrl.selected_unit
            FontManager.render_text(surface, t("hud_inspector"), panel_x + 15, 60, size=14, color=COLOR_ACCENT)

            if sel:
                unit_title = f"{sel.unit_type.value} [{sel.unit_id}]"
                FontManager.render_text(surface, unit_title, panel_x + 15, 80, size=16, color=COLOR_TEXT)

                hp_str = t("hud_hp", curr=sel.current_hp, max=sel.max_hp)
                FontManager.render_text(surface, hp_str, panel_x + 15, 104, size=14, color=(100, 220, 120))

                stats_str = t("hud_stats", move=sel.move_range, rng=sel.get_effective_attack_range())
                FontManager.render_text(surface, stats_str, panel_x + 15, 124, size=13, color=COLOR_TEXT_DIM)

                aoe_str = t("hud_aoe_3x3") if sel.aoe_radius else t("hud_aoe_single")
                dmg_str = t("hud_dmg", dmg=sel.get_effective_damage(), aoe=aoe_str)
                FontManager.render_text(surface, dmg_str, panel_x + 15, 142, size=13, color=COLOR_TEXT_DIM)

                if sel.planned_command:
                    cmd_coord = Battlefield.format_coordinate(*sel.planned_command.target_coord)
                    cmd_status = t("hud_order", cmd=f"{sel.planned_command.command_type.name} -> {cmd_coord}")
                else:
                    cmd_status = t("hud_order_none")
                FontManager.render_text(surface, cmd_status, panel_x + 15, 162, size=12, color=COLOR_ACCENT)
            else:
                FontManager.render_text(surface, t("hud_no_unit"), panel_x + 15, 85, size=14, color=COLOR_TEXT_DIM)
                FontManager.render_text(surface, t("hud_click_hint"), panel_x + 15, 110, size=12, color=COLOR_TEXT_DIM)

        # Action Buttons (Disabled during SUMMARY phase - BUG-013)
        is_summary = (self.session.turn_substate == TurnSubState.SUMMARY)
        self.btn_move.text = t("btn_move")
        self.btn_attack.text = t("btn_attack")
        self.btn_cancel_action.text = t("btn_cancel")
        self.btn_confirm.text = t("btn_confirm")

        self.btn_move.render(surface, is_active=(self.current_action_mode == CommandType.MOVE and not is_summary))
        self.btn_attack.render(surface, is_active=(self.current_action_mode == CommandType.ATTACK and not is_summary))
        self.btn_cancel_action.render(surface)

        # Target input (BUG-010)
        FontManager.render_text(surface, t("hud_manual_target"), panel_x + 15, 232, size=11, color=COLOR_TEXT_DIM)
        self.coord_input.render(surface)
        self.btn_confirm.render(surface)

        # 2. Command Queue Section / Summary View
        if is_summary:
            FontManager.render_text(surface, t("hud_summary_title"), panel_x + 15, 310, size=14, color=(80, 200, 120))
            qy = 332
            if self.session.match_log:
                for line in self.session.match_log[-6:]:
                    # Color-code by team/event for readability
                    if line.startswith("[Player]") or line.startswith("[Pemain]"):
                        line_col = (110, 220, 140)
                    elif line.startswith("[Enemy]") or line.startswith("[Musuh]") or line.startswith("Destroyed:") or line.startswith("Hancur:"):
                        line_col = (240, 110, 110)
                    else:
                        line_col = COLOR_ACCENT

                    # Word-wrap long log lines so text is never truncated
                    words = line.split(" ")
                    wrapped = []
                    curr = ""
                    for w in words:
                        if len(curr) + len(w) + 1 <= 36:
                            curr = f"{curr} {w}".strip()
                        else:
                            wrapped.append(curr)
                            curr = w
                    if curr:
                        wrapped.append(curr)

                    for idx_w, wline in enumerate(wrapped):
                        if qy > 575:
                            break
                        prefix = "• " if idx_w == 0 else "  "
                        FontManager.render_text(surface, f"{prefix}{wline}", panel_x + 15, qy, size=11, color=line_col)
                        qy += 15
                    qy += 3
            else:
                FontManager.render_text(surface, t("hud_no_casualties"), panel_x + 15, qy, size=12, color=COLOR_TEXT_DIM)
        else:
            FontManager.render_text(surface, t("hud_queue_title"), panel_x + 15, 310, size=14, color=COLOR_ACCENT)
            qy = 332
            if self.session.turn_substate == TurnSubState.WAR_EXECUTION:
                acting = self.session.current_acting_unit
                if acting:
                    who = t("team_player") if acting.team == Team.PLAYER else t("team_enemy")
                    FontManager.render_text(surface, f"► [{who}] {acting.unit_type.value}", panel_x + 15, qy, size=12, color=COLOR_ACCENT)
                    qy += 20
                for idx_q, (u, cmd) in enumerate(self.session.war_action_queue[:5], start=1):
                    who = t("team_player") if u.team == Team.PLAYER else t("team_enemy")
                    coord_str = Battlefield.format_coordinate(cmd.target_coord[0], cmd.target_coord[1])
                    q_text = f"{idx_q}. [{who}] {u.unit_type.value}: {cmd.command_type.name} -> {coord_str}"
                    FontManager.render_text(surface, q_text, panel_x + 15, qy, size=11, color=COLOR_TEXT_DIM)
                    qy += 17
            else:
                queue = self.session.player_ctrl.get_command_queue()
                if queue:
                    for idx_q, (u, cmd) in enumerate(queue[:6], start=1):
                        coord_str = Battlefield.format_coordinate(cmd.target_coord[0], cmd.target_coord[1])
                        q_text = f"{idx_q}. {u.unit_type.value}: {cmd.command_type.name} -> {coord_str}"
                        FontManager.render_text(surface, q_text, panel_x + 15, qy, size=12, color=COLOR_TEXT)
                        qy += 18
                else:
                    FontManager.render_text(surface, t("hud_no_orders"), panel_x + 15, qy, size=12, color=COLOR_TEXT_DIM)

            # Upgrade Shop Section (Planning Phase)
            FontManager.render_text(surface, t("hud_shop_title"), panel_x + 15, 466, size=12, color=(240, 210, 60))
            self.btn_upg_pen.text = t("btn_pen")
            self.btn_upg_scope.text = t("btn_scope")
            self.btn_upg_mag.text = t("btn_mag")
            self.btn_upg_drone.text = t("btn_drone")
            self.btn_upg_pen.render(surface)
            self.btn_upg_scope.render(surface)
            self.btn_upg_mag.render(surface)
            self.btn_upg_drone.render(surface)

        # 3. Status feedback line
        if self.status_feedback:
            FontManager.render_text(surface, self.status_feedback, panel_x + 15, 595, size=11, color=(240, 200, 100))

        # Main Action Button (Ready / Next Turn)
        if self.session.turn_substate == TurnSubState.PLANNING:
            self.btn_ready.text = t("btn_ready_plan")
            self.btn_ready.color = (180, 130, 40)
        elif self.session.turn_substate == TurnSubState.SUMMARY:
            self.btn_ready.text = t("btn_ready_sum")
            self.btn_ready.color = (40, 140, 80)
        else:
            self.btn_ready.text = t("btn_ready_war")
            self.btn_ready.color = (180, 90, 45)

        self.btn_ready.render(surface)

    def _render_bottom_bar(self, surface: pygame.Surface) -> None:
        bar_rect = pygame.Rect(0, SCREEN_HEIGHT - 30, SCREEN_WIDTH, 30)
        pygame.draw.rect(surface, (18, 20, 24), bar_rect)
        pygame.draw.line(surface, COLOR_PANEL_BORDER, (0, SCREEN_HEIGHT - 30), (SCREEN_WIDTH, SCREEN_HEIGHT - 30), 1)

        FontManager.render_text(surface, t("hud_bottom_bar"), 20, SCREEN_HEIGHT - 22, size=12, color=COLOR_TEXT_DIM)

