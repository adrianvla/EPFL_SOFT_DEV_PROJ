from __future__ import annotations

import arcade
from enum import Enum
from typing import Final
import random

from mixins import CleanupMixin, DrawableSprite
from textures import ANIMATION_CRYSTAL, SOUND_CRYSTAL_COLLECT
from utils import grid_to_pixels, rebuild_hitbox


class CrystalColor(Enum):
    """Available crystal colors."""
    BLUE = "blue"
    RED = "red"
    BLACK = "black"
    YELLOW = "yellow"


# Crystals : RGB
CRYSTAL_COLORS: Final[dict[CrystalColor, tuple[int, int, int]]] = {
    CrystalColor.BLUE: (40, 220, 240),   # Light blue
    CrystalColor.RED: (255, 128, 0),     # Light red
    CrystalColor.BLACK: (80, 80, 80),    # Dark gray/black
    CrystalColor.YELLOW: (152, 204, 0),  # Light yellow-green-ish
}


class Crystal(arcade.TextureAnimationSprite, DrawableSprite, CleanupMixin):
    """A collectible crystal item."""

    _cleanup_game_view_lists: tuple[str, ...] = ("crystals",)

    def __init__(self, x: int, y: int, scale: float, color: CrystalColor = CrystalColor.BLUE) -> None:
        super().__init__(animation=ANIMATION_CRYSTAL, scale=scale)
        self.position = (grid_to_pixels(x), grid_to_pixels(y))
        self._crystal_color = color
        self.color = CRYSTAL_COLORS[color]
        self._init_drawable()
        self.collected = False

    def on_update(self, delta_time: float = 1 / 60) -> None:
        if self.collected:
            return
        self.update_animation(delta_time)
        rebuild_hitbox(self)

    def collect(self) -> None:
        """Mark the crystal as collected and play the collection sound."""
        self.collected = True
        arcade.play_sound(SOUND_CRYSTAL_COLLECT)

    def draw(self) -> None:
        if not self.collected:
            self._draw_list.draw()


# Crystal : generation probabaility (per color)
CRYSTAL_COLOR_PROBABILITIES: Final[dict[CrystalColor, float]] = {
    CrystalColor.BLUE: 0.40,    # 40%
    CrystalColor.RED: 0.25,     # 25%
    CrystalColor.BLACK: 0.15,   # 15%
    CrystalColor.YELLOW: 0.20,  # 20%
}


def generate_random_crystal_color() -> CrystalColor:
    """Generate a random crystal color"""
    colors = list(CRYSTAL_COLOR_PROBABILITIES.keys())
    probabilities = list(CRYSTAL_COLOR_PROBABILITIES.values())
    return random.choices(colors, weights=probabilities, k=1)[0]
