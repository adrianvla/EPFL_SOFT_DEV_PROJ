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

    def __init__(self, animation: arcade.TextureAnimation, scale: float) -> None:
        super().__init__(animation=animation, scale=scale)
        self._sprite_list: arcade.SpriteList = arcade.SpriteList()
        self._sprite_list.append(self)

    @abstractmethod
    def on_update(self, delta_time: float) -> None:
        """Update the enemy state each frame."""

    @staticmethod
    def _compute_boundary(*args: Any, **kwargs: Any) -> Boundary:
        """Optional: compute the movement boundary for this enemy type.

        Subclasses may implement this as a @staticmethod to encapsulate
        boundary creation logic. Signatures vary by enemy type.
        """
        raise NotImplementedError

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
