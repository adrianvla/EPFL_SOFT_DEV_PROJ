from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable

import arcade

from boundary import Boundary
from map import Map
from player import Player


class Enemy(arcade.TextureAnimationSprite, ABC):
    """Abstract base class for all enemies."""

    boundary: Boundary
    speed_multiplier: float

    def __init__(self, animation: arcade.TextureAnimation, scale: float) -> None:
        super().__init__(animation=animation, scale=scale)
        self._sprite_list: arcade.SpriteList = arcade.SpriteList()
        self._sprite_list.append(self)
        self.speed_multiplier = 1.0

    @abstractmethod
    def on_update(self, delta_time: float) -> None:
        """Update the enemy state each frame."""

    def _update_hitbox(self) -> None:
        """Rebuild the hitbox from the current animation frame.

        Arcade does not update hitboxes automatically when a
        TextureAnimationSprite changes frame, so we do it manually.
        """
        self.hit_box = arcade.hitbox.RotatableHitBox(
            self.texture.hit_box_points,
            position=self.position,
            scale=(self.scale_x, self.scale_y),
        )

    def on_map_swap(
        self,
        game_map: Map,
        player: Player,
        obstacles: Callable[[], arcade.SpriteList],
    ) -> None:
        """Hook called when the game view is swapped to a new map.

        Subclasses should override this if they need to update state
        when the map changes (e.g. pathfinding graphs, boundaries).
        """

    def draw(self) -> None:
        self._sprite_list.draw()
