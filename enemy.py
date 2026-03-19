from abc import ABC, abstractmethod

import arcade


class Enemy(arcade.TextureAnimationSprite, ABC):
    """Abstract base class for all enemies."""

    def __init__(self, animation: arcade.TextureAnimation, scale: float) -> None:
        super().__init__(animation=animation, scale=scale)
        self._sprite_list: arcade.SpriteList = arcade.SpriteList()
        self._sprite_list.append(self)

    @abstractmethod
    def on_update(self, delta_time: float) -> None:
        """Update the enemy state each frame."""

    def draw(self) -> None:
        self._sprite_list.draw()
