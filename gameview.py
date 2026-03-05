from typing import Final
import arcade

from constants import *
from textures import *


def grid_to_pixels(i: int) -> int:
    return i * TILE_SIZE + (TILE_SIZE // 2)


class GameView(arcade.View):
    """Main in-game view."""

    world_width: Final[int]
    world_height: Final[int]

    player: Final[arcade.TextureAnimationSprite]
    player_list: Final[arcade.SpriteList[arcade.TextureAnimationSprite]]

    grounds: Final[arcade.SpriteList[arcade.Sprite]]
    walls: Final[arcade.SpriteList[arcade.Sprite]]
    crystals: Final[arcade.SpriteList[arcade.TextureAnimationSprite]]

    physics_engine: Final[arcade.PhysicsEngineSimple]
    camera: Final[arcade.camera.Camera2D]
    pressed_keys: set[int]

    def __init__(self) -> None:
        # Magical incantation: initialize the Arcade view
        super().__init__()

        # Choose a nice comfy background color
        self.background_color = arcade.csscolor.CORNFLOWER_BLUE

        # Setup our game
        self.world_width = 40 * TILE_SIZE
        self.world_height = 20 * TILE_SIZE

        # Player
        self.player = arcade.TextureAnimationSprite(
            animation=ANIMATION_PLAYER_IDLE_DOWN,
            scale=SCALE, center_x=grid_to_pixels(2), center_y=grid_to_pixels(2)
        )
        self.player_list = arcade.SpriteList()
        self.player_list.append(self.player)

        # Ground tiles
        self.grounds = arcade.SpriteList(use_spatial_hash=True)
        for x in range(40):
            for y in range(20):
                sprite = arcade.Sprite(TEXTURE_GRASS, scale=SCALE)
                sprite.position = (grid_to_pixels(x), grid_to_pixels(y))
                self.grounds.append(sprite)

        # Walls (bushes)
        self.walls = arcade.SpriteList(use_spatial_hash=True)
        for pos in [(3, 6), (7, 2), (2, 10), (3, 8)]:
            sprite = arcade.Sprite(TEXTURE_BUSH, scale=SCALE)
            sprite.position = (grid_to_pixels(pos[0]), grid_to_pixels(pos[1]))
            self.walls.append(sprite)

        # Border walls
        for x in range(40):
            for y in (0, 19):
                sprite = arcade.Sprite(TEXTURE_BUSH, scale=SCALE)
                sprite.position = (grid_to_pixels(x), grid_to_pixels(y))
                self.walls.append(sprite)
        for y in range(1, 19):
            for x in (0, 39):
                sprite = arcade.Sprite(TEXTURE_BUSH, scale=SCALE)
                sprite.position = (grid_to_pixels(x), grid_to_pixels(y))
                self.walls.append(sprite)

        # Crystals
        self.crystals = arcade.SpriteList(use_spatial_hash=True)
        for pos in [(5, 2), (6, 5), (3, 5)]:
            crystal = arcade.TextureAnimationSprite(
                animation=ANIMATION_CRYSTAL, scale=SCALE
            )
            crystal.position = (grid_to_pixels(pos[0]), grid_to_pixels(pos[1]))
            self.crystals.append(crystal)

        # Physics engine handles wall collisions
        self.physics_engine = arcade.PhysicsEngineSimple(self.player, self.walls)

        # Camera
        self.camera = arcade.camera.Camera2D()

        # Keyboard state for better key handling
        self.pressed_keys = set()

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
            self.grounds.draw()
            self.walls.draw()
            self.crystals.draw()
            self.player_list.draw()

    def on_update(self, delta_time: float) -> None:
        """Called once per frame, before drawing.

        This is where in-world time "advances", or "ticks".
        """
        self.physics_engine.update()
        self.player.update_animation()
        self.crystals.update_animation()

        # ── Camera: dead-zone + world-clamping ──────────────────────
        cam_x, cam_y = self.camera.position
        vw = self.window.width
        vh = self.window.height

        left_edge = cam_x - vw / 2
        right_edge = cam_x + vw / 2
        bottom_edge = cam_y - vh / 2
        top_edge = cam_y + vh / 2

        px, py = self.player.position

        if px - left_edge < CAMERA_MARGIN:
            cam_x = px - CAMERA_MARGIN + vw / 2
        elif right_edge - px < CAMERA_MARGIN:
            cam_x = px + CAMERA_MARGIN - vw / 2

        if py - bottom_edge < CAMERA_MARGIN:
            cam_y = py - CAMERA_MARGIN + vh / 2
        elif top_edge - py < CAMERA_MARGIN:
            cam_y = py + CAMERA_MARGIN - vh / 2

        # Clamp so the camera never shows outside the world
        cam_x = max(vw / 2, min(cam_x, self.world_width - vw / 2))
        cam_y = max(vh / 2, min(cam_y, self.world_height - vh / 2))

        self.camera.position = (cam_x, cam_y)

        # ── Crystal collision detection ─────────────────────────────
        hit_list = arcade.check_for_collision_with_list(self.player, self.crystals)
        for crystal in hit_list:
            crystal.remove_from_sprite_lists()
            arcade.play_sound(SOUND_CRYSTAL_COLLECT)

    def _update_movement(self) -> None:
        """Derive player velocity from the set of currently-pressed keys."""
        # Horizontal: last-pressed wins when both are held
        if arcade.key.RIGHT in self.pressed_keys and arcade.key.LEFT in self.pressed_keys:
            pass  # velocity was already set by on_key_press
        elif arcade.key.RIGHT in self.pressed_keys:
            self.player.change_x = +PLAYER_MOVEMENT_SPEED
        elif arcade.key.LEFT in self.pressed_keys:
            self.player.change_x = -PLAYER_MOVEMENT_SPEED
        else:
            self.player.change_x = 0

        # Vertical
        if arcade.key.UP in self.pressed_keys and arcade.key.DOWN in self.pressed_keys:
            pass
        elif arcade.key.UP in self.pressed_keys:
            self.player.change_y = +PLAYER_MOVEMENT_SPEED
        elif arcade.key.DOWN in self.pressed_keys:
            self.player.change_y = -PLAYER_MOVEMENT_SPEED
        else:
            self.player.change_y = 0

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        """Called when the user presses a key on the keyboard."""
        self.pressed_keys.add(symbol)
        match symbol:
            case arcade.key.RIGHT:
                self.player.change_x = +PLAYER_MOVEMENT_SPEED
            case arcade.key.LEFT:
                self.player.change_x = -PLAYER_MOVEMENT_SPEED
            case arcade.key.UP:
                self.player.change_y = +PLAYER_MOVEMENT_SPEED
            case arcade.key.DOWN:
                self.player.change_y = -PLAYER_MOVEMENT_SPEED
            case arcade.key.ESCAPE:
                new_view = GameView()
                self.window.show_view(new_view)

    def on_key_release(self, symbol: int, modifiers: int) -> None:
        """Called when the user releases a key on the keyboard."""
        self.pressed_keys.discard(symbol)
        self._update_movement()
