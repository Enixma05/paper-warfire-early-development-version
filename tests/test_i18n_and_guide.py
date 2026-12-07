"""Tests for Bilingual Localization (EN / ID) and In-Game Controls & How to Play modal."""

import os
import pygame
import pytest

from src.core.constants import SCREEN_WIDTH, SCREEN_HEIGHT
from src.core.i18n import Localization, t
from src.ui.menu import MainMenu, PauseModal, HowToPlayModal


@pytest.fixture(autouse=True)
def setup_pygame():
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    pygame.init()
    pygame.font.init()
    Localization.set_lang("en")
    yield
    Localization.set_lang("en")


def test_language_toggle_en_and_id():
    assert Localization.get_lang() == "en"
    assert t("menu_start") == "NEW GAME"
    assert t("help_title") == "CONTROLS & HOW TO PLAY"

    new_lang = Localization.toggle_lang()
    assert new_lang == "id"
    assert Localization.get_lang() == "id"
    assert t("menu_start") == "GAME BARU (NEW GAME)"
    assert t("help_title") == "PANDUAN KONTROL & CARA BERMAIN"
    assert t("btn_move") == "GERAK"
    assert t("btn_attack") == "SERANG"

    assert Localization.toggle_lang() == "en"
    assert t("btn_move") == "MOVE"


def test_how_to_play_modal_and_menus_render_in_both_languages():
    surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    closed = [False]

    def on_close():
        closed[0] = True

    modal = HowToPlayModal(on_close=on_close)
    menu = MainMenu(on_start=lambda: None, on_quit=lambda: None)
    pause = PauseModal(on_resume=lambda: None, on_restart=lambda: None, on_menu=lambda: None)

    for lang in ("en", "id"):
        Localization.set_lang(lang)
        menu.render(surf)
        pause.render(surf)
        for tab_idx in (1, 2, 3, 4):
            modal.set_tab(tab_idx)
            modal.render(surf)
            assert modal.active_tab == tab_idx

    # Pressing Escape triggers on_close
    esc_evt = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE, unicode="")
    modal.handle_event(esc_evt)
    assert closed[0] is True
