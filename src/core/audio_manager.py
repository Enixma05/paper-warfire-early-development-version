"""Audio Manager for Paper Warfire.
Gracefully handles SFX and BGM:
- If audio files exist in assets/audio/ (e.g. shot.wav, hit.wav, click.wav), plays them.
- If assets are not yet added, silently ignores without raising any errors.
"""

import os
from typing import Dict, List, Optional
import pygame

from src.game.config import UnitType

# Mapping UnitType -> candidate SFX filenames (without extension) in assets/audio/
UNIT_ATTACK_SFX_CANDIDATES: Dict[UnitType, List[str]] = {
    UnitType.PISTOL: ["pistol shot"],
    UnitType.MACHINE_GUN: ["machine gun shot", "machine_gun shot", "mechine gun shot"],
    UnitType.SNIPER: ["sniper shot"],
    UnitType.TANK: ["tank shot"],
    UnitType.MORTAR: ["mortar shot", "mortir sound", "mortar sound"],
    UnitType.ARTILLERY: ["artillery shot", "altilery shot"],
}


class AudioManager:
    _instance: Optional["AudioManager"] = None
    _sounds: Dict[str, pygame.mixer.Sound] = {}
    _bgm_loaded: Optional[str] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_audio()
        return cls._instance

    def _init_audio(self) -> None:
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            if pygame.mixer.get_init():
                pygame.mixer.set_num_channels(16)
        except Exception:
            pass

    def _resolve_audio_path(self, base_name: str, extensions: tuple = (".wav", ".ogg", ".mp3")) -> Optional[str]:
        audio_dir = os.path.join("assets", "audio")
        for ext in extensions:
            path = os.path.join(audio_dir, f"{base_name}{ext}")
            if os.path.exists(path):
                return path
        return None

    def get_unit_attack_sfx_path(self, unit_type: UnitType) -> Optional[str]:
        """Finds the matching attack sound file for a given UnitType."""
        candidates = list(UNIT_ATTACK_SFX_CANDIDATES.get(unit_type, []))
        # Also include generic fallback "<unit name> shot"
        generic = f"{unit_type.value.lower()} shot"
        if generic not in candidates:
            candidates.append(generic)

        for name in candidates:
            path = self._resolve_audio_path(name, extensions=(".mp3", ".wav", ".ogg"))
            if path:
                return path
        return None

    def play_unit_attack_sfx(self, unit_type: UnitType, volume: float = 0.8) -> bool:
        """Plays the attack SFX for the specified unit type. Returns True if played."""
        if not pygame.mixer.get_init():
            return False

        cache_key = f"unit_attack_{unit_type.name}"
        if cache_key not in self._sounds:
            path = self.get_unit_attack_sfx_path(unit_type)
            if path:
                try:
                    self._sounds[cache_key] = pygame.mixer.Sound(path)
                except Exception:
                    return False

        sound = self._sounds.get(cache_key)
        if sound:
            sound.set_volume(volume)
            sound.play()
            return True
        return False

    def play_sfx(self, sfx_name: str, volume: float = 1.0) -> None:
        """Plays a sound effect if available in assets/audio/."""
        if not pygame.mixer.get_init():
            return

        if sfx_name not in self._sounds:
            path = self._resolve_audio_path(sfx_name, extensions=(".wav", ".ogg", ".mp3"))
            if path:
                try:
                    self._sounds[sfx_name] = pygame.mixer.Sound(path)
                except Exception:
                    pass

        sound = self._sounds.get(sfx_name)
        if sound:
            sound.set_volume(volume)
            sound.play()

    def play_bgm(self, bgm_name: str, loop: bool = True, volume: float = 0.45) -> bool:
        """Plays background music continuously if available in assets/audio/."""
        if not pygame.mixer.get_init():
            return False

        # Avoid restarting BGM if the same track is already playing
        if self._bgm_loaded == bgm_name and pygame.mixer.music.get_busy():
            return True

        path = self._resolve_audio_path(bgm_name, extensions=(".mp3", ".ogg", ".wav"))
        if path:
            try:
                pygame.mixer.music.load(path)
                pygame.mixer.music.set_volume(volume)
                pygame.mixer.music.play(-1 if loop else 0)
                self._bgm_loaded = bgm_name
                return True
            except Exception:
                pass
        return False

    def stop_bgm(self) -> None:
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
        self._bgm_loaded = None

