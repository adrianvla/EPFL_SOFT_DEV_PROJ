from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import TYPE_CHECKING

import arcade

from boundary import Boundary
from map import Map
from mixins import CleanupMixin, DrawableSprite
from player import Player
from utils import rebuild_hitbox

if TYPE_CHECKING:
    from gameview import GameView


class Enemy(arcade.TextureAnimationSprite, DrawableSprite, CleanupMixin, ABC):
    """Abstract base class for all enemies."""

    boundary: Boundary
    speed_multiplier: float
    _cleanup_game_view_lists: tuple[str, ...] = ("enemies",)

    def __init__(self, animation: arcade.TextureAnimation, scale: float) -> None:
        super().__init__(animation=animation, scale=scale)
        self._init_drawable()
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
        rebuild_hitbox(self)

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
        super().cleanup(game_view)
        game_view._unregister_enemy_chunks(self)
        for chunk_sprites in game_view._sprites_by_chunk.values():
            chunk_sprites.discard(self)
