from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import TYPE_CHECKING

import arcade

from boundary import Boundary
from map import Map
from player import Player

if TYPE_CHECKING:
    from gameview import GameView


class Enemy(arcade.TextureAnimationSprite, ABC):
    """Abstract base class for all enemies."""

    boundary: Boundary
    speed_multiplier: float

    def __init__(self, animation: arcade.TextureAnimation, scale: float) -> None:
        super().__init__(animation=animation, scale=scale)
        self._sprite_list: arcade.SpriteList = arcade.SpriteList()
        self._sprite_list.append(self)
        self.speed_multiplier = 1.0

    def on_update(self, delta_time: float) -> None:
        """Update the enemy state each frame."""
        self.update_animation(delta_time)
        self._do_update(delta_time)
        self._update_hitbox()

    @abstractmethod
    def _do_update(self, delta_time: float) -> None:
        """Subclasses implement their per-frame logic here."""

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

    def on_map_update(
        self,
        game_map: Map,
        player: Player,
        obstacles: Callable[[], arcade.SpriteList],
    ) -> None:
        """Hook called when the game view is swapped to a new map.

        Subclasses should override this if they need to update state
        when the map changes (e.g. pathfinding graphs, boundaries).
        """
        self.boundary.recenter(self.center_x, self.center_y)

    def cleanup(self, game_view: "GameView") -> None:
        if self in game_view.enemies:
            game_view.enemies.remove(self)
        game_view._unregister_enemy_chunks(self)

    def draw(self) -> None:
        self._sprite_list.draw()