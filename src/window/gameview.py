from __future__ import annotations
from typing import Final
import arcade

from ..ECS.component import AnimatedSpriteComponent, PositionComponent, SpriteListComponent
from ..ECS.entity import Entity
from ..entities.player import MovementComponent
from ..include.constants import *
from ..graphics.textures import *


def grid_to_pixels(i: int) -> int:
    return i * TILE_SIZE + (TILE_SIZE // 2)

PLAYER_MOVEMENT_SPEED = 4
"""Speed of the player, in pixels per frame."""

CAMERA_MARGIN = 100
"""How close (in pixels) the player can get to the viewport edge before the camera starts scrolling."""


class GameView(arcade.View):
    """Main in-game view."""

    world_width: Final[int]
    world_height: Final[int]

    entities: list[Entity]
    player: Entity
    camera: Final[arcade.camera.Camera2D] # we don't set it here cuz it's Final, we'll set it once in init
    pressed_keys: set[int] # keys currently held down

    def __init__(self, entities: list[Entity], player: Entity) -> None:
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
        assert player is not None, "Player must be provided"
        self.player = player
        self.camera = arcade.camera.Camera2D()
        self.pressed_keys = set()

    @property
    def crystals(self) -> arcade.SpriteList | None:
        """Access the crystal sprite list through the ECS."""
        for entity in self.entities:
            if entity.name == "Crystals":
                comp = entity.get_component('spriteList', SpriteListComponent)
                if comp is not None:
                    return comp.spriteList
        return None

    def on_show_view(self) -> None:
        """Called automatically by 'window.show_view(game_view)' in main.py."""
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

        pos = self.player.get_component('pos', PositionComponent)
        if pos is None:
            return

        # ── Camera: dead-zone + world-clamping ──────────────────────
        cam_x, cam_y = self.camera.position
        vw = self.window.width
        vh = self.window.height

        # If the player is closer than CAMERA_MARGIN to any viewport edge, push the camera
        left_edge = cam_x - vw / 2
        right_edge = cam_x + vw / 2
        bottom_edge = cam_y - vh / 2
        top_edge = cam_y + vh / 2

        if pos.x - left_edge < CAMERA_MARGIN:
            cam_x = pos.x - CAMERA_MARGIN + vw / 2
        elif right_edge - pos.x < CAMERA_MARGIN:
            cam_x = pos.x + CAMERA_MARGIN - vw / 2

        if pos.y - bottom_edge < CAMERA_MARGIN:
            cam_y = pos.y - CAMERA_MARGIN + vh / 2
        elif top_edge - pos.y < CAMERA_MARGIN:
            cam_y = pos.y + CAMERA_MARGIN - vh / 2

        # Clamp so the camera never shows outside the world
        cam_x = max(vw / 2, min(cam_x, self.world_width - vw / 2))
        cam_y = max(vh / 2, min(cam_y, self.world_height - vh / 2))

        self.camera.position = (cam_x, cam_y)

        # ── Crystal collision detection ─────────────────────────────
        player_sprite_comp = self.player.get_component('sprite', AnimatedSpriteComponent)
        crystals = self.crystals
        if player_sprite_comp is not None and crystals is not None and len(crystals) > 0:
            hit_list = arcade.check_for_collision_with_list(player_sprite_comp.sprite, crystals)
            for crystal in hit_list:
                crystal.remove_from_sprite_lists()
                arcade.play_sound(SOUND_CRYSTAL_COLLECT)

    def _update_movement(self) -> None:
        """Derive player velocity from the set of currently-pressed keys."""
        movement = self.player.get_component('movement', MovementComponent)
        if movement is None:
            return

        # Horizontal: last-pressed wins when both are held, but we only
        # track the *set* of held keys, so right beats left by convention.
        if arcade.key.RIGHT in self.pressed_keys and arcade.key.LEFT in self.pressed_keys:
            # Both held → keep whichever was pressed most recently (order in set is arbitrary,
            # but the on_key_press always adds the newest, so we just pick the last event's direction).
            pass  # velocity was already set by on_key_press; nothing to change
        elif arcade.key.RIGHT in self.pressed_keys:
            movement.change_x = +PLAYER_MOVEMENT_SPEED
        elif arcade.key.LEFT in self.pressed_keys:
            movement.change_x = -PLAYER_MOVEMENT_SPEED
        else:
            movement.change_x = 0

        # Vertical
        if arcade.key.UP in self.pressed_keys and arcade.key.DOWN in self.pressed_keys:
            pass
        elif arcade.key.UP in self.pressed_keys:
            movement.change_y = +PLAYER_MOVEMENT_SPEED
        elif arcade.key.DOWN in self.pressed_keys:
            movement.change_y = -PLAYER_MOVEMENT_SPEED
        else:
            movement.change_y = 0

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        """Called when the user presses a key on the keyboard."""
        self.pressed_keys.add(symbol)
        movement = self.player.get_component('movement', MovementComponent) # we find the movement component of the player
        if movement is None:
            return
        # Set direction immediately so the latest key always wins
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
        self.pressed_keys.discard(symbol)
        self._update_movement()