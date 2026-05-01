from typing import Final

import arcade

from bat import Bat
from boomerang import Boomerang
from boundary import CircleBoundary, RectangularBoundary
from chunked_map import ChunkedMapManager
from constants import (
    BAT_BOUNDARY_RADIUS,
    CAMERA_MARGIN,
    CHUNK_SIZE,
    MAX_WINDOW_HEIGHT,
    MAX_WINDOW_WIDTH,
    SCALE,
    SLIME_BOUNDARY_SIZE,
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
    chunked_map_manager: ChunkedMapManager | None # or else tests break, we want to have a toggleable infinite map

    def __init__(
        self,
        game_map: Map,
        sgs: SwitchGateSystem | None = None,
        *,
        preserve_state_from: "GameView | None" = None,
        chunked_map_manager: ChunkedMapManager | None = None,
        new_chunks: list[tuple[int, int]] | None = None,
    ) -> None:
        super().__init__()

        self.background_color = arcade.csscolor.CORNFLOWER_BLUE

        self.map = game_map
        self.world_width = game_map.width * TILE_SIZE
        self.world_height = game_map.height * TILE_SIZE

        self.player = Player(game_map)

        self.SGS = sgs if sgs is not None else SwitchGateSystem([], [])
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
            self.player.sprite.center_x = preserve_state_from.player.sprite.center_x
            self.player.sprite.center_y = preserve_state_from.player.sprite.center_y
            self.player.facing = preserve_state_from.player.facing
            self.player.pressed_directions = list(
                preserve_state_from.player.pressed_directions
            )
            self.player.change_x = preserve_state_from.player.change_x
            self.player.change_y = preserve_state_from.player.change_y
            self.player.sprite.animation = preserve_state_from.player.sprite.animation
            self.player.sprite.time = preserve_state_from.player.sprite.time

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

        self.grounds = arcade.SpriteList(use_spatial_hash=True)
        self.static_obstacles = arcade.SpriteList(use_spatial_hash=True)
        self.obstacles = arcade.SpriteList(use_spatial_hash=True)
        self.crystals = []
        self.holes = []
        self.enemies = []

        if preserve_state_from is not None:
            self.grounds.extend(preserve_state_from.grounds)
            self.static_obstacles.extend(preserve_state_from.static_obstacles)
            self.obstacles.extend(preserve_state_from.obstacles)
            self.crystals.extend(preserve_state_from.crystals)
            self.holes.extend(preserve_state_from.holes)
            self.enemies.extend(preserve_state_from.enemies)

            for enemy in preserve_state_from.enemies:
                if isinstance(enemy, Spinner):
                    enemy.update_map(self.map)
                elif isinstance(enemy, Bat):
                    enemy.boundary = CircleBoundary(enemy.center_x, enemy.center_y, BAT_BOUNDARY_RADIUS)
                elif isinstance(enemy, Slime):
                    enemy.update_map(self.map, self.player, lambda: self.obstacles)
                    half_size = SLIME_BOUNDARY_SIZE / 2
                    enemy.boundary = RectangularBoundary(
                        enemy.center_x - half_size,
                        enemy.center_x + half_size,
                        enemy.center_y - half_size,
                        enemy.center_y + half_size,
                    )

            if new_chunks:
                self._patch_from_new_chunks(new_chunks)
        else:
            self._load_sprites_from_map()

        self.hole_danger_zone = compute_hole_danger_zone(self.holes)
        self._sync_gate_obstacles()

        self.physics_engine = arcade.PhysicsEngineSimple(
            self.player.sprite, self.obstacles
        )

        self.chunked_map_manager.on_map_update = self.swap_in_new_game_map

    def _load_sprites_from_map(self) -> None:
        for x, y, cell in self.map.items():
            world_x = grid_to_pixels(x)
            world_y = grid_to_pixels(y)

            grass = arcade.Sprite(TEXTURE_GRASS, scale=SCALE)
            grass.position = (world_x, world_y)
            self.grounds.append(grass)

            if cell == GridCell.BUSH:
                sprite = arcade.Sprite(TEXTURE_BUSH, scale=SCALE)
                sprite.position = (world_x, world_y)
                self.static_obstacles.append(sprite)
                self.obstacles.append(sprite)
            elif cell == GridCell.CRYSTAL:
                self.crystals.append(Crystal(x, y, SCALE))
            elif cell in (GridCell.SPINNER_H, GridCell.SPINNER_V):
                self.enemies.append(Spinner(x, y, cell == GridCell.SPINNER_H, self.map, SCALE))
            elif cell == GridCell.HOLE:
                self.holes.append(Hole(x, y, SCALE))
            elif cell == GridCell.BAT:
                self.enemies.append(Bat(x, y, SCALE))
            elif cell == GridCell.SLIME:
                self.enemies.append(Slime(x, y, SCALE, self.map, self.player, lambda: self.obstacles))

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
        self._update_camera()
        self._check_collisions()

        if self.chunked_map_manager is not None:
            self.chunked_map_manager.update(self.player.pos)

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
            self._reset_game()
            return

        px, py = self.player.pos
        if (round(px), round(py)) in self.hole_danger_zone:
            self._reset_game()

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        if symbol == arcade.key.ESCAPE:
            self._reset_game()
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

    def swap_in_new_game_map(self, new_map: Map, new_chunks: list[tuple[int, int]] | None = None) -> None:
        print("Swapping in new map")
        new_view = GameView(new_map, self.SGS, preserve_state_from=self, chunked_map_manager=self.chunked_map_manager, new_chunks=new_chunks)
        self.window.show_view(new_view)

    def _reset_game(self) -> None:
        if self.chunked_map_manager is not None:
            self.chunked_map_manager.clear_memory()
            self.chunked_map_manager.on_map_update = None
            self.chunked_map_manager.update((0, 0))
            new_map = self.chunked_map_manager.build_map()
            self.window.show_view(
                GameView(new_map, SwitchGateSystem([], []), chunked_map_manager=self.chunked_map_manager)
            )
        else:
            self.window.show_view(
                GameView(self.map, self.SGS, chunked_map_manager=self.chunked_map_manager)
            )

    def _patch_from_new_chunks(self, chunks: list[tuple[int, int]]) -> None:
        for chunk_x, chunk_y in chunks:
            chunk = self.chunked_map_manager.get(chunk_x, chunk_y)
            if chunk is None:
                continue

            for local_y in range(CHUNK_SIZE):
                for local_x in range(CHUNK_SIZE):
                    abs_x = chunk_x * CHUNK_SIZE + local_x
                    abs_y = chunk_y * CHUNK_SIZE + (CHUNK_SIZE - 1 - local_y)

                    cell = self.map.get(abs_x, abs_y)
                    world_x = grid_to_pixels(abs_x)
                    world_y = grid_to_pixels(abs_y)

                    grass = arcade.Sprite(TEXTURE_GRASS, scale=SCALE)
                    grass.position = (world_x, world_y)
                    self.grounds.append(grass)

                    if cell == GridCell.BUSH:
                        sprite = arcade.Sprite(TEXTURE_BUSH, scale=SCALE)
                        sprite.position = (world_x, world_y)
                        self.static_obstacles.append(sprite)
                        self.obstacles.append(sprite)
                    elif cell == GridCell.CRYSTAL:
                        self.crystals.append(Crystal(abs_x, abs_y, SCALE))
                    elif cell in (GridCell.SPINNER_H, GridCell.SPINNER_V):
                        self.enemies.append(Spinner(abs_x, abs_y, cell == GridCell.SPINNER_H, self.map, SCALE))
                    elif cell == GridCell.HOLE:
                        self.holes.append(Hole(abs_x, abs_y, SCALE))
                    elif cell == GridCell.BAT:
                        self.enemies.append(Bat(abs_x, abs_y, SCALE))
                    elif cell == GridCell.SLIME:
                        self.enemies.append(Slime(abs_x, abs_y, SCALE, self.map, self.player, lambda: self.obstacles))
