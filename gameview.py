from typing import Final

import arcade

from bat import Bat
from boomerang import Boomerang
from chunk import Chunk
from chunked_map import ChunkedMapManager
from constants import (
    CAMERA_MARGIN,
    CHUNK_SIZE,
    MAX_WINDOW_HEIGHT,
    MAX_WINDOW_WIDTH,
    SCALE,
    TILE_SIZE,
    DRAW_NAVMESHES,
)
from crystal import Crystal
from direction import Direction
from enemy import Enemy
from hole import Hole, compute_hole_danger_zone
from map import GridCell, Map
from player import Player
from slime import Slime
from spinner import Spinner
from switch_gate_system import SwitchGateSystem
from sword import Sword
from textures import TEXTURE_BUSH, TEXTURE_GRASS
from utils import grid_to_pixels
from weapons import Loadout

KEY_TO_DIRECTION: dict[int, Direction] = {
    arcade.key.UP: Direction.NORD,
    arcade.key.DOWN: Direction.SUD,
    arcade.key.RIGHT: Direction.EST,
    arcade.key.LEFT: Direction.OUEST,
}

HUD_ICON_MARGIN = 10
HUD_ICON_SCALE = SCALE * 2


class GameView(arcade.View):
    world_width: int
    world_height: int

    map: Final[Map]
    player: Final[Player]

    grounds: Final[arcade.SpriteList[arcade.Sprite]]
    static_obstacles: Final[arcade.SpriteList[arcade.Sprite]]
    obstacles: Final[arcade.SpriteList[arcade.Sprite]]
    crystals: Final[list[Crystal]]
    holes: Final[list[Hole]]
    hole_danger_zone: Final[set[tuple[int, int]]]
    enemies: Final[list[Enemy]]

    physics_engine: Final[arcade.PhysicsEngineSimple]
    camera: Final[arcade.camera.Camera2D]
    loadout: Final[Loadout]
    score: int
    score_text: arcade.Text
    SGS: SwitchGateSystem
    chunked_map_manager: ChunkedMapManager
    loaded_chunks: set[tuple[int, int]]

    def __init__(
        self,
        game_map: Map,
        sgs: SwitchGateSystem | None = None,
        *,
        preserve_state_from: GameView | None = None,
        chunked_map_manager: ChunkedMapManager,
    ) -> None:
        super().__init__()

        self.background_color = arcade.csscolor.CORNFLOWER_BLUE

        self.map = game_map
        self.world_width = game_map.width * TILE_SIZE
        self.world_height = game_map.height * TILE_SIZE

        self.player = Player(game_map)

        self.grounds = arcade.SpriteList(use_spatial_hash=True)
        self.static_obstacles = arcade.SpriteList(use_spatial_hash=True)
        self.obstacles = arcade.SpriteList(use_spatial_hash=True)
        self.crystals = []
        self.holes = []
        self.enemies = []
        self.SGS = sgs if sgs is not None else SwitchGateSystem([], [])
        self.loaded_chunks = set()
        self.camera = arcade.camera.Camera2D()
        self.chunked_map_manager = chunked_map_manager

        if preserve_state_from is not None:
            self.loadout = preserve_state_from.loadout
            self.score = preserve_state_from.score
            self.score_text = arcade.Text(
                f"Score: {self.score}",
                HUD_ICON_MARGIN,
                HUD_ICON_MARGIN,
                arcade.color.WHITE,
                font_size=14,
                bold=True,
            )
            self.camera.position = preserve_state_from.camera.position
            self.player.sprite.center_x, self.player.sprite.center_y = (
                preserve_state_from.player.pos
            )
            self.player.facing = preserve_state_from.player.facing
            self.player.pressed_directions = list(
                preserve_state_from.player.pressed_directions
            )
            self.player.change_x = preserve_state_from.player.change_x
            self.player.change_y = preserve_state_from.player.change_y
            self.player.sprite.animation = preserve_state_from.player.sprite.animation
            self.player.sprite.time = preserve_state_from.player.sprite.time

            self.grounds = preserve_state_from.grounds
            self.static_obstacles = preserve_state_from.static_obstacles
            self.obstacles = preserve_state_from.obstacles
            self.crystals = preserve_state_from.crystals
            self.holes = preserve_state_from.holes
            self.hole_danger_zone = preserve_state_from.hole_danger_zone
            self.enemies = preserve_state_from.enemies
            self.loaded_chunks = preserve_state_from.loaded_chunks
        else:
            self.loadout = Loadout([Boomerang(), Sword()])
            self.score = 0
            self.score_text = arcade.Text(
                "Score: 0",
                HUD_ICON_MARGIN,
                HUD_ICON_MARGIN,
                arcade.color.WHITE,
                font_size=14,
                bold=True,
            )
            self._load_all_chunks()
            self.hole_danger_zone = compute_hole_danger_zone(self.holes)

        self.physics_engine = arcade.PhysicsEngineSimple(
            self.player.sprite, self.obstacles
        )

    def _load_all_chunks(self) -> None:
        for (chunk_x, chunk_y), chunk in self.chunked_map_manager._memory.items():
            self._load_chunk(chunk_x, chunk_y, chunk)
            self.loaded_chunks.add((chunk_x, chunk_y))
        self._update_world_bounds()

    def _load_new_chunks(self) -> None:
        for (chunk_x, chunk_y) in self.chunked_map_manager.new_chunks:
            if (chunk_x, chunk_y) in self.loaded_chunks:
                continue
            chunk = self.chunked_map_manager.get(chunk_x, chunk_y)
            if chunk is not None:
                self._load_chunk(chunk_x, chunk_y, chunk)
                self.loaded_chunks.add((chunk_x, chunk_y))
        if self.chunked_map_manager.new_chunks:
            self._update_world_bounds()

    def _load_chunk(self, chunk_x: int, chunk_y: int, chunk: Chunk) -> None:
        for local_y in range(CHUNK_SIZE):
            for local_x in range(CHUNK_SIZE):
                cell = chunk.get(local_x, local_y)
                world_x = chunk_x * CHUNK_SIZE * TILE_SIZE + local_x * TILE_SIZE + TILE_SIZE // 2
                world_y = chunk_y * CHUNK_SIZE * TILE_SIZE + local_y * TILE_SIZE + TILE_SIZE // 2
                grid_x = chunk_x * CHUNK_SIZE + local_x
                grid_y = chunk_y * CHUNK_SIZE + local_y

                grass = arcade.Sprite(TEXTURE_GRASS, scale=SCALE)
                grass.position = (world_x, world_y)
                self.grounds.append(grass)

                if cell == GridCell.BUSH:
                    sprite = arcade.Sprite(TEXTURE_BUSH, scale=SCALE)
                    sprite.position = (world_x, world_y)
                    self.static_obstacles.append(sprite)
                    self.obstacles.append(sprite)
                elif cell == GridCell.CRYSTAL:
                    crystal = Crystal(grid_x, grid_y, SCALE)
                    self.crystals.append(crystal)
                elif cell in (GridCell.SPINNER_H, GridCell.SPINNER_V):
                    enemy = Spinner(grid_x, grid_y, cell == GridCell.SPINNER_H, self.map, SCALE)
                    self.enemies.append(enemy)
                elif cell == GridCell.HOLE:
                    hole = Hole(grid_x, grid_y, SCALE)
                    self.holes.append(hole)
                elif cell == GridCell.BAT:
                    bat = Bat(grid_x, grid_y, SCALE)
                    self.enemies.append(bat)
                elif cell == GridCell.SLIME:
                    slime = Slime(
                        grid_x, grid_y, SCALE, self.map, self.player, lambda: self.obstacles
                    )
                    self.enemies.append(slime)

        for gate in self.SGS.gates:
            if gate.is_closed:
                self.obstacles.append(gate)

    def _update_world_bounds(self) -> None:
        if not self.chunked_map_manager._memory:
            return
        min_cx = min(cx for cx, cy in self.chunked_map_manager._memory)
        max_cx = max(cx for cx, cy in self.chunked_map_manager._memory)
        min_cy = min(cy for cx, cy in self.chunked_map_manager._memory)
        max_cy = max(cy for cx, cy in self.chunked_map_manager._memory)
        self.world_width = (max_cx - min_cx + 1) * CHUNK_SIZE * TILE_SIZE
        self.world_height = (max_cy - min_cy + 1) * CHUNK_SIZE * TILE_SIZE

    def on_show_view(self) -> None:
        self.window.width = min(MAX_WINDOW_WIDTH, self.world_width)
        self.window.height = min(MAX_WINDOW_HEIGHT, self.world_height)

    def on_draw(self) -> None:
        self.clear()

        with self.camera.activate():
            self.grounds.draw()
            self.static_obstacles.draw()
            self.SGS.draw()
            for hole in self.holes:
                hole.draw()
            for crystal in self.crystals:
                crystal.draw()
            for enemy in self.enemies:
                enemy.draw()
            if not self.loadout.is_sword_active:
                self.player.draw()
            self.loadout.draw()

            if DRAW_NAVMESHES:
                for start, end in self.map.graph.edges:
                    arcade.draw_line(
                        start[0],
                        start[1],
                        end[0],
                        end[1],
                        arcade.color.BLACK,
                        2,
                    )

                for node in self.map.graph.nodes:
                    arcade.draw_circle_filled(node[0], node[1], 2, arcade.color.BLACK)

                for enemy in self.enemies:
                    if isinstance(enemy, Slime) and enemy.path:
                        arcade.draw_line_strip(
                            [
                                arcade.Vec2(enemy.center_x, enemy.center_y),
                                *[arcade.Vec2(node[0], node[1]) for node in enemy.path],
                            ],
                            arcade.color.RED,
                            2,
                        )

        self._draw_hud()

    def _draw_hud(self) -> None:
        box_size = 16 * HUD_ICON_SCALE
        x = HUD_ICON_MARGIN + box_size / 2
        y = self.window.height - HUD_ICON_MARGIN - box_size / 2

        icon = self.loadout.weapon.icon_texture
        icon_size = box_size * 0.7
        arcade.draw_texture_rect(
            icon,
            arcade.LBWH(
                x - icon_size / 2,
                y - icon_size / 2,
                icon_size,
                icon_size,
            ),
        )

        self.score_text.draw()

    def on_update(self, delta_time: float) -> None:
        self._sync_gate_obstacles()
        self._update_entities(delta_time)
        self._sync_gate_obstacles()
        self._update_camera()
        self._check_collisions()

        self.chunked_map_manager.update(self.player.pos)
        if self.chunked_map_manager.new_chunks:
            self._load_new_chunks()

    def _sync_gate_obstacles(self) -> None:
        for gate in self.SGS.gates:
            in_obstacles = gate in self.obstacles
            if gate.is_closed and not in_obstacles:
                self.obstacles.append(gate)
            elif not gate.is_closed and in_obstacles:
                self.obstacles.remove(gate)

    def _update_entities(self, delta_time: float) -> None:
        sword_active = self.loadout.is_sword_active
        if not sword_active:
            self.physics_engine.update()
        self.player.on_update(delta_time)

        for crystal in self.crystals:
            crystal.on_update(delta_time)

        for enemy in self.enemies:
            enemy.on_update(delta_time)

        px, py = self.player.pos
        killed, collected = self.loadout.tick(
            delta_time,
            px,
            py,
            self.obstacles,
            self.enemies,
            self.crystals,
            self.SGS.switches,
        )
        for s in killed:
            self.enemies.remove(s)
        for c in collected:
            self._collect_crystal(c)

    def _collect_crystal(self, crystal: Crystal) -> None:
        self.crystals.remove(crystal)
        self.score += 1
        self.score_text.text = f"Score: {self.score}"

    def _update_camera(self) -> None:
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

        self.camera.position = (cam_x, cam_y)

    def _check_collisions(self) -> None:
        for crystal in self.crystals[:]:
            if not crystal.collected and arcade.check_for_collision(
                self.player.sprite, crystal
            ):
                crystal.collect()
                self._collect_crystal(crystal)

        if any(arcade.check_for_collision(self.player.sprite, s) for s in self.enemies):
            self.window.show_view(GameView(self.map, self.SGS, chunked_map_manager=self.chunked_map_manager))
            return

        px, py = self.player.pos
        if (round(px), round(py)) in self.hole_danger_zone:
            self.window.show_view(GameView(self.map, self.SGS, chunked_map_manager=self.chunked_map_manager))

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        if symbol == arcade.key.ESCAPE:
            self.window.show_view(GameView(self.map, self.SGS, chunked_map_manager=self.chunked_map_manager))
            return

        if symbol == arcade.key.T:
            print("Swap")
            self.swap_in_new_game_map(self.map)
            return

        if symbol == arcade.key.D:
            px, py = self.player.pos
            self.loadout.use(px, py, self.player.facing)
            return

        if symbol == arcade.key.R:
            self.loadout.cycle()
            return

        direction = KEY_TO_DIRECTION.get(symbol)
        if direction is not None:
            self.player.on_direction_press(direction)

    def on_key_release(self, symbol: int, modifiers: int) -> None:
        direction = KEY_TO_DIRECTION.get(symbol)
        if direction is not None:
            self.player.on_direction_release(direction)

    def swap_in_new_game_map(self, new_map: Map) -> None:
        new_view = GameView(new_map, self.SGS, preserve_state_from=self, chunked_map_manager=self.chunked_map_manager)
        self.window.show_view(new_view)
