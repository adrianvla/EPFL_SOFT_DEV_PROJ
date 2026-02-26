from __future__ import annotations
from typing import *
import arcade

from ..ECS.entity import Entity
from ..include.constants import *
from ..graphics.textures import *


def grid_to_pixels(i: int) -> int:
    return i * TILE_SIZE + (TILE_SIZE // 2)

PLAYER_MOVEMENT_SPEED = 4
"""Speed of the player, in pixels per frame."""


class GameView(arcade.View):
    """Main in-game view."""

    world_width: Final[int]
    world_height: Final[int]

    entities: List[Entity] = []
    player: Entity | None
    camera: Final[arcade.camera.Camera2D]

    def __init__(self, entities: List[Entity]) -> None:
        # Magical incantion: initialize the Arcade view
        super().__init__()

        # Choose a nice comfy background color
        self.background_color = arcade.csscolor.CORNFLOWER_BLUE

        # Setup our game
        self.world_width = 40 * TILE_SIZE
        self.world_height = 20 * TILE_SIZE

        # init entities
        self.entities = entities

        # find the player entity
        self.player = next((e for e in entities if e.name == "Player"), None) # we find the player in the list of entities
        self.camera = arcade.camera.Camera2D()

    def on_show_view(self) -> None:
        """Called automatically by 'window.show_view(game_view)' in main.py."""
        # When we show the view, adjust the window's size to our world size.
        # If the world size is smaller than the maximum window size, we should
        # limit the size of the window.
        self.window.width = min(MAX_WINDOW_WIDTH, self.world_width)
        self.window.height = min(MAX_WINDOW_HEIGHT, self.world_height)

    def on_draw(self) -> None:
        """Render the screen."""
        self.clear() # always start with self.clear()
        with self.camera.activate():
            for entity in self.entities:
                entity.render()
    def on_update(self, delta_time: float) -> None:
        """Called once per frame, before drawing.

        This is where in-world time "advances", or "ticks".
        """
        for entity in self.entities:
            entity.update(delta_time)

        if self.player is None:
            return
        pos = getattr(self.player, 'pos', None)
        if pos is None:
            return
        self.camera.position = (pos.x, pos.y)

        # Crystal collision detection
        player_sprite_comp = getattr(self.player, 'sprite', None)
        crystals_entity = next((e for e in self.entities if e.name == "Crystals"), None)
        if player_sprite_comp is not None and crystals_entity is not None:
            crystals_list = getattr(crystals_entity, 'spriteList', None)
            if crystals_list is not None:
                hit_list = arcade.check_for_collision_with_list(player_sprite_comp.sprite, crystals_list.spriteList)
                for crystal in hit_list:
                    crystal.remove_from_sprite_lists()
    def on_key_press(self, symbol: int, modifiers: int) -> None:
        """Called when the user presses a key on the keyboard."""
        if self.player is None:
            return
        movement = getattr(self.player, 'movement', None) # we find the movement component of the player
        if movement is None:
            return
        match symbol:
            case arcade.key.RIGHT:
                movement.change_x = +PLAYER_MOVEMENT_SPEED
            case arcade.key.LEFT:
                movement.change_x = -PLAYER_MOVEMENT_SPEED
            case arcade.key.UP:
                movement.change_y = +PLAYER_MOVEMENT_SPEED
            case arcade.key.DOWN:
                movement.change_y = -PLAYER_MOVEMENT_SPEED

    def on_key_release(self, symbol: int, modifiers: int) -> None:
        """Called when the user releases a key on the keyboard."""
        if self.player is None:
            return
        movement = getattr(self.player, 'movement', None)
        if movement is None:
            return
        match symbol:
            case arcade.key.RIGHT | arcade.key.LEFT:
                movement.change_x = 0
            case arcade.key.UP | arcade.key.DOWN:
                movement.change_y = 0