from __future__ import annotations

import arcade
from enum import Enum
from typing import Final, TYPE_CHECKING
import random

from textures import ANIMATION_CRYSTAL, SOUND_CRYSTAL_COLLECT
from utils import grid_to_pixels

if TYPE_CHECKING:
    from gameview import GameView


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


class Crystal(arcade.TextureAnimationSprite):
    """A collectible crystal item."""

    def __init__(self, x: int, y: int, scale: float, color: CrystalColor = CrystalColor.BLUE) -> None:
        super().__init__(animation=ANIMATION_CRYSTAL, scale=scale)
        self.position = (grid_to_pixels(x), grid_to_pixels(y))
        self._crystal_color = color
        self.color = CRYSTAL_COLORS[color]

        self._sprite_list: arcade.SpriteList = arcade.SpriteList()
        self._sprite_list.append(self)
        self.collected = False

    def on_update(self, delta_time: float = 1 / 60) -> None:
        if self.collected:
            return
        self.update_animation(delta_time)
        self.hit_box = arcade.hitbox.RotatableHitBox(
            self.texture.hit_box_points,
            position=self.position,
            scale=(self.scale_x, self.scale_y),
        )

    def collect(self) -> None:
        """Mark the crystal as collected and play the collection sound."""
        self.collected = True
        arcade.play_sound(SOUND_CRYSTAL_COLLECT)

    def cleanup(self, game_view: "GameView") -> None:
        if self in game_view.crystals:
            game_view.crystals.remove(self)

    def draw(self) -> None:
        if not self.collected:
            self._sprite_list.draw()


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
