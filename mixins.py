from __future__ import annotations

from typing import TYPE_CHECKING

import arcade

if TYPE_CHECKING:
    from gameview import GameView


class CleanupMixin:
    _cleanup_game_view_lists: tuple[str, ...] = ()

    def cleanup(self, game_view: GameView) -> None:
        for attr_name in self._cleanup_game_view_lists:
            sprite_list = getattr(game_view, attr_name)
            if self in sprite_list:
                sprite_list.remove(self)


class DrawableSprite:
    """Mixin that adds a self-referencing SpriteList for batched drawing.

    Note: This intentionally creates a reference cycle (self -> _draw_list -> self).
    Python's cyclic garbage collector handles this correctly. Do not break this
    cycle with weak references as it would prevent rendering.
    """
    _draw_list: arcade.SpriteList

    def _init_drawable(self) -> None:
        self._draw_list = arcade.SpriteList()
        self._draw_list.append(self)

    def draw(self) -> None:
        self._draw_list.draw()
