from typing import Final
import arcade

from player import *
from boomerang import Boomerang
from constants import *
from crystal import Crystal
from direction import Direction
from hole import Hole, compute_hole_danger_zone
from map import GridCell, Map
from spinner import Spinner
from textures import *
from utils import *

KEY_TO_DIRECTION: dict[int, Direction] = {
    arcade.key.UP: Direction.NORD,
    arcade.key.DOWN: Direction.SUD,
    arcade.key.RIGHT: Direction.EST,
    arcade.key.LEFT: Direction.OUEST,
}



class GameView(arcade.View):
    # Main in-game view

    world_width: Final[int]
    world_height: Final[int]

    map: Final[Map]

    player: Final[Player]


    grounds: Final[arcade.SpriteList[arcade.Sprite]]
    walls: Final[arcade.SpriteList[arcade.Sprite]]
    crystals: Final[list[Crystal]]
    holes: Final[list[Hole]]
    hole_danger_zone: Final[set[tuple[int, int]]]
    spinners: Final[list[Spinner]]

    physics_engine: Final[arcade.PhysicsEngineSimple]
    camera: Final[arcade.camera.Camera2D]
    boomerang: Final[Boomerang]

    def __init__(self, map: Map) -> None:
        # Magical incantation: initialize the Arcade view
        super().__init__()

        # Choose a nice comfy background color
        self.background_color = arcade.csscolor.CORNFLOWER_BLUE

        self.map = map

        # Setup our game
        self.world_width = map.width * TILE_SIZE
        self.world_height = map.height * TILE_SIZE

        self.player = Player(map)

        # Sprite lists
        self.grounds = arcade.SpriteList(use_spatial_hash=True)
        self.walls = arcade.SpriteList(use_spatial_hash=True)
        self.crystals = []
        self.holes = []
        self.spinners = []

        # Build sprites from the map grid
        for y in range(map.height):
            for x in range(map.width):
                cell = map.get(x, y)

                # Every cell gets a grass tile underneath
                grass = arcade.Sprite(TEXTURE_GRASS, scale=SCALE)
                grass.position = (grid_to_pixels(x), grid_to_pixels(y))
                self.grounds.append(grass)

                if cell == GridCell.BUSH:
                    sprite = arcade.Sprite(TEXTURE_BUSH, scale=SCALE)
                    sprite.position = (grid_to_pixels(x), grid_to_pixels(y))
                    self.walls.append(sprite)
                elif cell == GridCell.CRYSTAL:
                    crystal = Crystal(x, y, SCALE)
                    self.crystals.append(crystal)
                elif cell in (GridCell.SPINNER_H, GridCell.SPINNER_V):
                    spinner = Spinner(x, y, cell == GridCell.SPINNER_H, map, SCALE)
                    self.spinners.append(spinner)
                elif cell == GridCell.HOLE:
                    hole = Hole(x, y, SCALE)
                    self.holes.append(hole)

        # Precompute hole danger zone for O(1) fall detection
        self.hole_danger_zone = compute_hole_danger_zone(self.holes)

        # Physics engine handles wall collisions
        self.physics_engine = arcade.PhysicsEngineSimple(self.player.sprite, self.walls)

        # Camera
        self.camera = arcade.camera.Camera2D()

        # Boomerang
        self.boomerang = Boomerang()

    def on_show_view(self) -> None:
        # Called automatically by 'window.show_view(game_view)' in main.py
        # When we show the view, adjust the window's size to our world size.
        # If the world size is smaller than the maximum window size, we should
        # limit the size of the window.
        self.window.width = min(MAX_WINDOW_WIDTH, self.world_width)
        self.window.height = min(MAX_WINDOW_HEIGHT, self.world_height)

    def on_draw(self) -> None:
        # Render the scene
        self.clear() # always start with self.clear()

        with self.camera.activate():
            self.grounds.draw()
            self.walls.draw()
            for hole in self.holes:
                hole.draw()
            for crystal in self.crystals:
                crystal.draw()
            for spinner in self.spinners:
                spinner.draw()
            self.player.draw()
            self.boomerang.draw()

    def on_update(self, delta_time: float) -> None:
        # Called once per frame before drawing
        self.physics_engine.update()
        self.player.on_update(delta_time)

        for crystal in self.crystals:
            crystal.on_update(delta_time)

        # ── Spinner movement ────────────────────────────────────────
        for spinner in self.spinners:
            spinner.on_update(delta_time)

        # ── Boomerang update ───────────────────────────────────────
        px, py = self.player.pos
        killed = self.boomerang.on_update(delta_time, px, py, self.walls, self.spinners)
        for s in killed:
            self.spinners.remove(s)

        # ── Camera: dead-zone + world-clamping ──────────────────────
        cam_x, cam_y = self.camera.position
        vw = self.window.width
        vh = self.window.height

        left_edge = cam_x - vw / 2
        right_edge = cam_x + vw / 2
        bottom_edge = cam_y - vh / 2
        top_edge = cam_y + vh / 2

        px, py = self.player.pos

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
        for crystal in self.crystals[:]:
            if not crystal.collected and arcade.check_for_collision(self.player.sprite, crystal):
                crystal.collect()
                self.crystals.remove(crystal)

        # ── Spinner collision detection (player dies) ───────────────
        if any(arcade.check_for_collision(self.player.sprite, s) for s in self.spinners):
            new_view = GameView(self.map)
            self.window.show_view(new_view)

        # ── Hole collision detection (player falls) ─────────────────
        px, py = self.player.pos
        if (round(px), round(py)) in self.hole_danger_zone:
            new_view = GameView(self.map)
            self.window.show_view(new_view)

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        if symbol == arcade.key.ESCAPE:
            new_view = GameView(self.map)
            self.window.show_view(new_view)
            return

        if symbol == arcade.key.D:
            px, py = self.player.pos
            self.boomerang.launch(px, py, self.player.facing)
            return

        direction = KEY_TO_DIRECTION.get(symbol)
        if direction is not None:
            self.player.on_direction_press(direction)

    def on_key_release(self, symbol: int, modifiers: int) -> None:
        direction = KEY_TO_DIRECTION.get(symbol)
        if direction is not None:
            self.player.on_direction_release(direction)
