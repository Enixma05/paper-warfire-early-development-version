"""Tests for non-stretched aspect-ratio fullscreen viewport, mouse remapping, and ESC/button toggle."""

import pygame
from src.core.engine import GameEngine, compute_aspect_viewport, window_to_canvas_pos


def test_aspect_viewport_preserves_16_9_without_stretching():
    # 16:9 monitor
    assert compute_aspect_viewport((1920, 1080)) == (0, 0, 1920, 1080)

    # 16:10 monitor -> centered vertically with top/bottom letterbox
    vx, vy, vw, vh = compute_aspect_viewport((1920, 1200))
    assert (vx, vy, vw, vh) == (0, 60, 1920, 1080)
    assert abs((vw / vh) - (16 / 9)) < 0.001

    # 21:9 ultrawide -> centered horizontally with left/right pillarbox
    vx, vy, vw, vh = compute_aspect_viewport((2560, 1080))
    assert (vx, vy, vw, vh) == (320, 0, 1920, 1080)
    assert abs((vw / vh) - (16 / 9)) < 0.001


def test_window_to_canvas_pos_maps_accurately():
    # Center of 1920x1200 maps to center of 1280x720
    assert window_to_canvas_pos((960, 600), (1920, 1200)) == (640, 360)
    # Top-left corner of viewport (0, 60) maps to (0, 0)
    assert window_to_canvas_pos((0, 60), (1920, 1200)) == (0, 0)
    # Ultrawide center (1280, 540) maps to (640, 360)
    assert window_to_canvas_pos((1280, 540), (2560, 1080)) == (640, 360)


def test_fullscreen_toggle_and_esc_exit():
    engine = GameEngine(headless=True)
    assert engine.is_fullscreen is False

    engine.toggle_fullscreen()
    assert engine.is_fullscreen is True

    # Pressing ESC exits fullscreen cleanly
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE, unicode=""))
    engine._process_events()
    assert engine.is_fullscreen is False

    # F11 toggles fullscreen back on and off
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F11, unicode=""))
    engine._process_events()
    assert engine.is_fullscreen is True

    engine.exit_fullscreen()
    assert engine.is_fullscreen is False
