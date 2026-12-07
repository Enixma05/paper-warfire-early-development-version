"""Tests for AudioManager BGM and unit attack SFX path resolution and playback."""

import os
import pygame
import pytest

from src.core.audio_manager import AudioManager
from src.game.config import UnitType


@pytest.fixture(autouse=True)
def dummy_audio():
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    os.environ["SDL_AUDIODRIVER"] = "dummy"
    pygame.init()
    yield


def test_bgm_file_resolves_and_loads():
    audio = AudioManager()
    bgm_path = audio._resolve_audio_path("military sound bgm", extensions=(".mp3", ".ogg", ".wav"))
    assert bgm_path is not None
    assert os.path.exists(bgm_path)
    if pygame.mixer.get_init():
        assert audio.play_bgm("military sound bgm", loop=True, volume=0.45) is True
        audio.stop_bgm()


def test_all_unit_attack_sfx_files_resolve_and_load():
    audio = AudioManager()
    for utype in UnitType:
        path = audio.get_unit_attack_sfx_path(utype)
        assert path is not None, f"Missing attack SFX file for {utype.name}"
        assert os.path.exists(path), f"Path does not exist: {path}"
        if pygame.mixer.get_init():
            assert audio.play_unit_attack_sfx(utype, volume=0.5) is True
