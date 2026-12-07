"""Menu UI components for Paper Warfire.
Implements Main Menu, Pause Screen Modal, and How to Play multi-tab educational guide.
"""

from typing import Callable, Optional
import sys
import pygame

from src.core.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, COLOR_BG, COLOR_TEXT, COLOR_TEXT_DIM,
    COLOR_ACCENT, COLOR_PANEL_BG, COLOR_PANEL_BORDER
)
from src.game.config import Difficulty
from src.core.i18n import Localization, t
from src.ui.font_manager import FontManager
from src.ui.hud import Button


class HowToPlayModal:
    """Reusable multi-tab Controls & How to Play modal accessible from Main Menu, Pause, or HUD."""
    def __init__(self, on_close: Callable):
        self.on_close = on_close
        self.active_tab = 1

        self.mw, self.mh = 880, 510
        self.mx = (SCREEN_WIDTH - self.mw) // 2
        self.my = (SCREEN_HEIGHT - self.mh) // 2

        tab_w, tab_h = 192, 32
        gap = 10
        start_x = self.mx + (self.mw - (4 * tab_w + 3 * gap)) // 2
        tab_y = self.my + 74

        self.tab_buttons = [
            Button(pygame.Rect(start_x + i * (tab_w + gap), tab_y, tab_w, tab_h), "", lambda idx=i+1: self.set_tab(idx))
            for i in range(4)
        ]
        self.btn_close = Button(
            pygame.Rect(SCREEN_WIDTH // 2 - 65, self.my + self.mh - 52, 130, 36),
            "",
            self.on_close,
            color=(60, 65, 75)
        )

    def set_tab(self, tab_index: int) -> None:
        self.active_tab = max(1, min(4, tab_index))

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
                self.on_close()
                return
            elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
                self.active_tab = int(event.unicode)
                return

        for btn in self.tab_buttons:
            btn.handle_event(event)
        self.btn_close.handle_event(event)

    def render(self, surface: pygame.Surface) -> None:
        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 195))
        surface.blit(dim, (0, 0))

        modal_rect = pygame.Rect(self.mx, self.my, self.mw, self.mh)
        pygame.draw.rect(surface, COLOR_PANEL_BG, modal_rect, border_radius=6)
        pygame.draw.rect(surface, COLOR_PANEL_BORDER, modal_rect, 2, border_radius=6)

        FontManager.render_text(surface, t("help_title"), SCREEN_WIDTH // 2, self.my + 26, size=21, color=COLOR_ACCENT, center=True)
        FontManager.render_text(surface, t("help_hint"), SCREEN_WIDTH // 2, self.my + 52, size=12, color=COLOR_TEXT_DIM, center=True)

        tab_keys = ["help_tab_1", "help_tab_2", "help_tab_3", "help_tab_4"]
        for i, btn in enumerate(self.tab_buttons):
            btn.text = t(tab_keys[i])
            btn.render(surface, is_active=(self.active_tab == i + 1))

        heading_key = f"help_t{self.active_tab}_heading"
        lines_key = f"help_t{self.active_tab}_lines"

        content_y = self.my + 124
        FontManager.render_text(surface, t(heading_key), self.mx + 42, content_y, size=16, color=COLOR_TEXT)

        lines = t(lines_key).split("\n")
        for i, line in enumerate(lines):
            FontManager.render_text(surface, line, self.mx + 42, content_y + 32 + i * 26, size=13, color=COLOR_TEXT_DIM)

        self.btn_close.text = t("help_close")
        self.btn_close.render(surface)


class MainMenu:
    def __init__(
        self,
        on_start: Callable,
        on_quit: Callable,
        on_load: Optional[Callable] = None,
        on_cycle_difficulty: Optional[Callable[[], Difficulty]] = None,
        get_difficulty: Optional[Callable[[], Difficulty]] = None,
        has_save: Optional[Callable[[], bool]] = None,
        on_toggle_fullscreen: Optional[Callable] = None,
        is_fullscreen: Optional[Callable[[], bool]] = None,
    ):
        self.on_start = on_start
        self.on_quit = on_quit
        self.on_load = on_load
        self.on_cycle_difficulty = on_cycle_difficulty
        self.get_difficulty = get_difficulty
        self.has_save = has_save
        self.on_toggle_fullscreen = on_toggle_fullscreen
        self.is_fullscreen = is_fullscreen
        self.status_message: str = ""
        self.show_how_to_play = False
        self.how_to_play_modal = HowToPlayModal(on_close=self._toggle_how_to_play)

        btn_w, btn_h = 300, 40
        cx = SCREEN_WIDTH // 2 - btn_w // 2
        self.btn_start = Button(pygame.Rect(cx, 280, btn_w, btn_h), "", self._handle_start, color=(40, 110, 60))
        self.btn_load = Button(pygame.Rect(cx, 330, btn_w, btn_h), "", self._handle_load, color=(45, 95, 110))
        self.btn_diff = Button(pygame.Rect(cx, 380, btn_w, btn_h), "", self._handle_difficulty, color=(90, 75, 40))
        self.btn_how_to_play = Button(pygame.Rect(cx, 430, btn_w, btn_h), "", self._toggle_how_to_play, color=(45, 60, 85))
        self.btn_lang = Button(pygame.Rect(cx, 480, btn_w, btn_h), "", self._toggle_lang, color=(70, 65, 45))
        self.btn_quit = Button(pygame.Rect(cx, 530, btn_w, btn_h), "", self.on_quit, color=(90, 40, 40))
        self.btn_fullscreen = Button(
            pygame.Rect(SCREEN_WIDTH - 225, 18, 205, 34),
            "",
            self._handle_fullscreen,
            color=(55, 60, 75),
        )

    def _handle_fullscreen(self) -> None:
        if self.on_toggle_fullscreen:
            self.on_toggle_fullscreen()

    def _handle_start(self) -> None:
        self.status_message = ""
        self.on_start()

    def _handle_load(self) -> None:
        if self.on_load:
            ok = self.on_load()
            if not ok:
                self.status_message = t("menu_no_save")

    def _handle_difficulty(self) -> None:
        self.status_message = ""
        if self.on_cycle_difficulty:
            self.on_cycle_difficulty()

    def _toggle_how_to_play(self) -> None:
        self.show_how_to_play = not self.show_how_to_play

    def _toggle_lang(self) -> None:
        Localization.toggle_lang()

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.show_how_to_play:
            self.how_to_play_modal.handle_event(event)
            return

        self.btn_start.handle_event(event)
        self.btn_load.handle_event(event)
        self.btn_diff.handle_event(event)
        self.btn_how_to_play.handle_event(event)
        self.btn_lang.handle_event(event)
        self.btn_quit.handle_event(event)
        self.btn_fullscreen.handle_event(event)

    def render(self, surface: pygame.Surface) -> None:
        surface.fill(COLOR_BG)

        # Subtle paper grid pattern in background
        for x in range(0, SCREEN_WIDTH, 40):
            pygame.draw.line(surface, (45, 48, 56), (x, 0), (x, SCREEN_HEIGHT), 1)
        for y in range(0, SCREEN_HEIGHT, 40):
            pygame.draw.line(surface, (45, 48, 56), (0, y), (SCREEN_WIDTH, y), 1)

        # Title
        FontManager.render_text(surface, "PAPER WARFIRE", SCREEN_WIDTH // 2, 160, size=46, color=COLOR_TEXT, center=True)
        FontManager.render_text(surface, t("menu_subtitle"), SCREEN_WIDTH // 2, 210, size=16, color=COLOR_ACCENT, center=True)

        # Update localized button labels dynamically
        diff = self.get_difficulty() if self.get_difficulty else Difficulty.NORMAL
        diff_key = f"menu_diff_{diff.value}"
        save_exists = self.has_save() if self.has_save else False

        self.btn_start.text = t("menu_start")
        self.btn_load.text = t("menu_load")
        self.btn_load.color = (45, 95, 110) if save_exists else (50, 52, 58)
        self.btn_diff.text = t(diff_key)
        self.btn_how_to_play.text = t("menu_how_to_play")
        self.btn_lang.text = t("menu_lang_btn")
        self.btn_quit.text = t("menu_quit")
        fs_active = self.is_fullscreen() if self.is_fullscreen else False
        self.btn_fullscreen.text = t("btn_fullscreen_exit") if fs_active else t("btn_fullscreen_enter")

        # Main Navigation Buttons
        self.btn_start.render(surface)
        self.btn_load.render(surface)
        self.btn_diff.render(surface)
        self.btn_how_to_play.render(surface)
        self.btn_lang.render(surface)
        self.btn_quit.render(surface)
        self.btn_fullscreen.render(surface, is_active=fs_active)

        if self.status_message:
            FontManager.render_text(surface, self.status_message, SCREEN_WIDTH // 2, 595, size=14, color=(240, 100, 100), center=True)

        # Overlay Modal for Controls & How to Play
        if self.show_how_to_play:
            self.how_to_play_modal.render(surface)


class PauseModal:
    def __init__(
        self,
        on_resume: Callable,
        on_restart: Callable,
        on_menu: Callable,
        on_save: Optional[Callable[[], bool]] = None,
        on_load: Optional[Callable[[], bool]] = None,
    ):
        self.on_resume = on_resume
        self.on_menu = on_menu
        self.on_save = on_save
        self.status_message: str = ""
        self.show_help = False
        self.help_modal = HowToPlayModal(on_close=self._toggle_help)

        mw, mh = 360, 355
        mx, my = (SCREEN_WIDTH - mw) // 2, (SCREEN_HEIGHT - mh) // 2
        self.modal_rect = pygame.Rect(mx, my, mw, mh)

        btn_w, btn_h = 260, 40
        cx = SCREEN_WIDTH // 2 - btn_w // 2
        cy = my + 58

        self.btn_resume = Button(pygame.Rect(cx, cy, btn_w, btn_h), "", self._handle_resume, color=(40, 110, 60))
        self.btn_save = Button(pygame.Rect(cx, cy + 48, btn_w, btn_h), "", self._handle_save, color=(45, 95, 110))
        self.btn_help = Button(pygame.Rect(cx, cy + 96, btn_w, btn_h), "", self._toggle_help, color=(45, 60, 85))
        self.btn_lang = Button(pygame.Rect(cx, cy + 144, btn_w, btn_h), "", self._toggle_lang, color=(70, 65, 45))
        self.btn_menu = Button(pygame.Rect(cx, cy + 192, btn_w, btn_h), "", self._handle_menu, color=(90, 40, 40))

    def _handle_resume(self) -> None:
        self.status_message = ""
        self.on_resume()

    def _handle_save(self) -> None:
        if self.on_save:
            ok = self.on_save()
            self.status_message = t("pause_save_ok") if ok else t("pause_save_err")

    def _handle_menu(self) -> None:
        self.status_message = ""
        self.on_menu()

    def _toggle_help(self) -> None:
        self.show_help = not self.show_help

    def _toggle_lang(self) -> None:
        Localization.toggle_lang()

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.show_help:
            self.help_modal.handle_event(event)
            return

        self.btn_resume.handle_event(event)
        self.btn_save.handle_event(event)
        self.btn_help.handle_event(event)
        self.btn_lang.handle_event(event)
        self.btn_menu.handle_event(event)

    def render(self, surface: pygame.Surface) -> None:
        if self.show_help:
            self.help_modal.render(surface)
            return

        dim = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 180))
        surface.blit(dim, (0, 0))

        pygame.draw.rect(surface, COLOR_PANEL_BG, self.modal_rect, border_radius=6)
        pygame.draw.rect(surface, COLOR_PANEL_BORDER, self.modal_rect, 2, border_radius=6)

        FontManager.render_text(surface, t("pause_title"), SCREEN_WIDTH // 2, self.modal_rect.y + 26, size=22, color=COLOR_ACCENT, center=True)

        self.btn_resume.text = t("pause_resume")
        self.btn_save.text = t("pause_save")
        self.btn_help.text = t("pause_help")
        self.btn_lang.text = t("pause_lang_btn")
        self.btn_menu.text = t("pause_menu")

        self.btn_resume.render(surface)
        self.btn_save.render(surface)
        self.btn_help.render(surface)
        self.btn_lang.render(surface)
        self.btn_menu.render(surface)

        if self.status_message:
            FontManager.render_text(
                surface,
                self.status_message,
                SCREEN_WIDTH // 2,
                self.modal_rect.bottom - 20,
                size=12,
                color=(120, 220, 140) if "!" in self.status_message else (240, 100, 100),
                center=True,
            )

