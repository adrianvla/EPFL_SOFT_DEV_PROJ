import math
from typing import Any, Final
import random

import arcade

from bat import Bat
from boomerang import Boomerang
from boundary import CircleBoundary, RectangularBoundary
from chunked_map import ChunkedMapManager, TiledChunkedMapManager
from constants import (
    BAT_BOUNDARY_RADIUS,
    CAMERA_MARGIN,
    CHUNK_SIZE,
    MAX_WINDOW_HEIGHT,
    MAX_WINDOW_WIDTH,
    SCALE,
    SIMULATION_DISTANCE_RADIUS,
    SLIME_BOUNDARY_SIZE,
    TILE_SIZE,
    YELLOW_CRYSTAL_KILL_RADIUS,
    DRAW_NAVMESHES, LAZY_CHUNK_PROCESSING_PER_FRAME,
    SLOW_DOWN_TIME
)

from crystal import Crystal, CrystalColor, generate_random_crystal_color, CRYSTAL_COLORS
from crystal_effects import CRYSTAL_EFFECTS
from direction import Direction
from enemy import Enemy
from hole import Hole, compute_hole_danger_zone
from map import GridCell, Map
from player import Player
# from profiler_helper import profile
from slime import Slime
from spinner import Spinner
from switch_gate_system import SwitchGateSystem
from sword import Sword
from textures import TEXTURE_BUSH, TEXTURE_GRASS, ANIMATION_CRYSTAL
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
CRYSTAL_EFFECT_THRESHOLD = 3  # Number of crystals needed to trigger effect


class GameView(arcade.View):
    world_width: int
    world_height: int

    map: Map
    player: Final[Player]

    grounds: Final[arcade.SpriteList[arcade.Sprite]]
    static_obstacles: Final[arcade.SpriteList[arcade.Sprite]]
    obstacles: Final[arcade.SpriteList[arcade.Sprite]]
    lava: Final[arcade.SpriteList[arcade.Sprite]]
    crystals: Final[list[Crystal]]
    holes: Final[list[Hole]]
    hole_danger_zone: set[tuple[int, int]]
    enemies: Final[list[Enemy]]

    physics_engine: Final[arcade.PhysicsEngineSimple]
    camera: Final[arcade.camera.Camera2D]
    loadout: Final[Loadout]
    score: int
    score_text: arcade.Text
    SGS: SwitchGateSystem
    chunked_map_manager: ChunkedMapManager | None # or else tests break, we want to have a toggleable infinite map
    _minimap_chunk_text: arcade.Text
    _minimap_pos_text: arcade.Text

    _enemy_to_chunks: dict[Enemy, set[tuple[int, int]]]
    _simulated_enemies: set[Enemy]
    _sprites_by_chunk: dict[tuple[int, int], set[arcade.Sprite | Crystal | Hole | Enemy]]
    _deleted_chunks: set[tuple[int, int]] # for the minimap
    
    _red_effect: Any  # RedCrystalEffect instance
    _yellow_effect: Any  # YellowCrystalEffect instance
    _crystal_counts: dict[CrystalColor, int]  # Track accumulated crystals by color
    _inventory_texts: dict[CrystalColor, arcade.Text]
    _slow_text: arcade.Text
    _slow_popup_text: arcade.Text

    def __init__(
        self,
        game_map: Map,
        sgs: SwitchGateSystem | None = None,
        *,
        chunked_map_manager: ChunkedMapManager | None = None,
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

        self._minimap_chunk_text = arcade.Text(
            "",
            0,
            0,
            arcade.color.WHITE,
            font_size=10,
            anchor_x="right",
        )
        self._minimap_pos_text = arcade.Text(
            "",
            0,
            0,
            arcade.color.WHITE,
            font_size=10,
            anchor_x="right",
        )

        self.grounds = arcade.SpriteList(use_spatial_hash=True)
        self.static_obstacles = arcade.SpriteList(use_spatial_hash=True)
        self.obstacles = arcade.SpriteList(use_spatial_hash=True)
        self.lava = arcade.SpriteList(use_spatial_hash=True)
        self.crystals = []
        self.holes = []
        self.enemies = []

        self._entities_by_chunk = {}
        self._enemy_to_chunks = {}
        self._simulated_enemies = set()
        self._sprites_by_chunk = {}
        self._deleted_chunks = set()
        
        # Get effect instances
        self._red_effect = CRYSTAL_EFFECTS[CrystalColor.RED]
        self._yellow_effect = CRYSTAL_EFFECTS[CrystalColor.YELLOW]
        
        # Initialize crystal accumulation
        self._crystal_counts = {color: 0 for color in CrystalColor}
        self._inventory: dict[CrystalColor, int] = {color: 0 for color in CrystalColor}
        self._red_slow_timer: float = 0.0
        self._inventory_texts = {
            color: arcade.Text(
                "",
                0,
                0,
                arcade.color.WHITE,
                font_size=12,
                bold=True,
                anchor_x="left",
            )
            for color in CrystalColor
        }
        self._slow_text = arcade.Text(
            "",
            0,
            0,
            arcade.color.ORANGE,
            font_size=7,
            bold=True,
            anchor_x="left",
        )
        self._slow_popup_text = arcade.Text(
            "",
            0,
            0,
            arcade.color.ORANGE,
            font_size=9,
            bold=True,
            anchor_x="right",
        )

        if self.chunked_map_manager is not None and self.chunked_map_manager.loaded_chunks:
            self.chunked_map_manager.on_map_update = self.on_map_update
            if isinstance(self.chunked_map_manager, TiledChunkedMapManager):
                self._patch_from_new_chunks(self.chunked_map_manager.loaded_chunks)
            else:
                self._load_sprites_from_map()
        else:
            self._load_sprites_from_map()

        self.hole_danger_zone = compute_hole_danger_zone(self.holes)
        self._sync_gate_obstacles()

        self.physics_engine = arcade.PhysicsEngineSimple(
            self.player.sprite, self.obstacles
        )

    def _load_sprites_from_map(self) -> None:
        for x, y, cell in self.map.items():
            world_x = grid_to_pixels(x)
            world_y = grid_to_pixels(y)
            chunk_key = (x // CHUNK_SIZE, y // CHUNK_SIZE)
            if chunk_key not in self._sprites_by_chunk:
                self._sprites_by_chunk[chunk_key] = set()
            chunk_sprites = self._sprites_by_chunk[chunk_key] # to then delete them easier

            grass = arcade.Sprite(TEXTURE_GRASS, scale=SCALE)
            grass.position = (world_x, world_y)
            self.grounds.append(grass)
            chunk_sprites.add(grass)

            if cell == GridCell.BUSH:
                sprite = arcade.Sprite(TEXTURE_BUSH, scale=SCALE)
                sprite.position = (world_x, world_y)
                self.static_obstacles.append(sprite)
                self.obstacles.append(sprite)
                chunk_sprites.add(sprite)
            elif cell == GridCell.CRYSTAL:
                crystal = Crystal(x, y, SCALE, generate_random_crystal_color())
                self.crystals.append(crystal)
                chunk_sprites.add(crystal)
            elif cell in (GridCell.SPINNER_H, GridCell.SPINNER_V):
                enemy = Spinner(x, y, cell == GridCell.SPINNER_H, self.map, SCALE)
                self.enemies.append(enemy)
                self._register_enemy_chunks(enemy)
                chunk_sprites.add(enemy)
            elif cell == GridCell.HOLE:
                hole = Hole(x, y, SCALE)
                self.holes.append(hole)
                chunk_sprites.add(hole)
            elif cell == GridCell.BAT:
                enemy = Bat(x, y, SCALE)
                self.enemies.append(enemy)
                self._register_enemy_chunks(enemy)
                chunk_sprites.add(enemy)
            elif cell == GridCell.SLIME:
                enemy = Slime(x, y, SCALE, self.map, self.player, lambda: self.obstacles)
                self.enemies.append(enemy)
                self._register_enemy_chunks(enemy)
                chunk_sprites.add(enemy)
            elif cell == GridCell.LAVA:
                sprite = arcade.Sprite(TEXTURE_GRASS, scale=SCALE)
                sprite.position = (world_x, world_y)
                self.lava.append(sprite)
                chunk_sprites.add(sprite)

    def _get_chunks_for_enemy(self, enemy: Enemy) -> set[tuple[int, int]]:
        chunk_size_px = CHUNK_SIZE * TILE_SIZE
        if hasattr(enemy, "boundary"): # si l'enemy a une boundary
            left, right, bottom, top = enemy.boundary.AABB()
            if math.isinf(left):
                left = enemy.center_x
            if math.isinf(right):
                right = enemy.center_x
            if math.isinf(bottom):
                bottom = enemy.center_y
            if math.isinf(top):
                top = enemy.center_y
        else:
            left = right = enemy.center_x
            bottom = top = enemy.center_y
        min_cx = int(left // chunk_size_px)
        max_cx = int(right // chunk_size_px)
        min_cy = int(bottom // chunk_size_px)
        max_cy = int(top // chunk_size_px)
        return {
            (cx, cy)
            for cx in range(min_cx, max_cx + 1)
            for cy in range(min_cy, max_cy + 1)
        }

    def _register_enemy_chunks(self, enemy: Enemy) -> None:
        chunks = self._get_chunks_for_enemy(enemy)
        self._enemy_to_chunks[enemy] = chunks

    def _unregister_enemy_chunks(self, enemy: Enemy) -> None:
        self._enemy_to_chunks.pop(enemy, None)

    def _update_enemy_chunk_mapping(self, enemy: Enemy) -> None:
        old_chunks = self._enemy_to_chunks.get(enemy)
        new_chunks = self._get_chunks_for_enemy(enemy)
        if old_chunks == new_chunks:
            return
        self._enemy_to_chunks[enemy] = new_chunks

    def _get_enemies_in_simulation_range(self) -> set[Enemy]:
        px, py = self.player.pos
        chunk_size_px = CHUNK_SIZE * TILE_SIZE
        pcx = int(px // chunk_size_px)
        pcy = int(py // chunk_size_px)
        simulated: set[Enemy] = set()
        for dy in range(-SIMULATION_DISTANCE_RADIUS, SIMULATION_DISTANCE_RADIUS + 1):
            for dx in range(-SIMULATION_DISTANCE_RADIUS, SIMULATION_DISTANCE_RADIUS + 1):
                chunk = (pcx + dx, pcy + dy)
                if chunk in self._sprites_by_chunk:
                    simulated.update(obj for obj in self._sprites_by_chunk[chunk] if isinstance(obj, Enemy))
        return simulated

    def _draw_minimap(self) -> None:
        if self.chunked_map_manager is None:
            return

        MINIMAP_CHUNK_SIZE = 16 # we aint gonna put that into constants cuz that will overcrowd said file
        MINIMAP_GAP = 2
        MINIMAP_MARGIN = 10
        LINE_HEIGHT = 12

        px, py = self.player.pos
        player_cx = int(px // (CHUNK_SIZE * TILE_SIZE))
        player_cy = int(py // (CHUNK_SIZE * TILE_SIZE))

        chunks = self.chunked_map_manager.loaded_chunks
        all_chunks = set(chunks) | self._deleted_chunks
        if not all_chunks:
            return

        min_cx = min(cx for cx, _ in all_chunks)
        max_cx = max(cx for cx, _ in all_chunks)
        min_cy = min(cy for _, cy in all_chunks)
        max_cy = max(cy for _, cy in all_chunks)

        cols = max_cx - min_cx + 1
        rows = max_cy - min_cy + 1
        grid_w = cols * MINIMAP_CHUNK_SIZE + (cols - 1) * MINIMAP_GAP
        grid_h = rows * MINIMAP_CHUNK_SIZE + (rows - 1) * MINIMAP_GAP

        bg_w = grid_w + 8
        bg_h = grid_h + 8 + 3 * LINE_HEIGHT + 4
        bg_left = self.window.width - MINIMAP_MARGIN - bg_w
        bg_bottom = MINIMAP_MARGIN

        arcade.draw_rect_filled(
            arcade.LBWH(bg_left, bg_bottom, bg_w, bg_h),
            (0, 0, 0, 160),
        )

        grid_origin_x = bg_left + 4
        grid_origin_y = bg_bottom + 4 + 3 * LINE_HEIGHT + 4

        simulated_chunks = set()
        for dy in range(-SIMULATION_DISTANCE_RADIUS, SIMULATION_DISTANCE_RADIUS + 1):
            for dx in range(-SIMULATION_DISTANCE_RADIUS, SIMULATION_DISTANCE_RADIUS + 1):
                simulated_chunks.add((player_cx + dx, player_cy + dy))

        simulated_enemy_chunks = set()
        for enemy in self._simulated_enemies:
            for chunk in self._enemy_to_chunks.get(enemy, set()):
                simulated_enemy_chunks.add(chunk)

        for cx, cy in self._deleted_chunks:
            rel_x = cx - min_cx
            rel_y = cy - min_cy
            left = grid_origin_x + rel_x * (MINIMAP_CHUNK_SIZE + MINIMAP_GAP)
            bottom = grid_origin_y + rel_y * (MINIMAP_CHUNK_SIZE + MINIMAP_GAP)
            arcade.draw_rect_filled(
                arcade.LBWH(left, bottom, MINIMAP_CHUNK_SIZE, MINIMAP_CHUNK_SIZE),
                arcade.color.GRAY,
            )

        for cx, cy in chunks:
            rel_x = cx - min_cx
            rel_y = cy - min_cy
            left = grid_origin_x + rel_x * (MINIMAP_CHUNK_SIZE + MINIMAP_GAP)
            bottom = grid_origin_y + rel_y * (MINIMAP_CHUNK_SIZE + MINIMAP_GAP)
            if (cx, cy) == (player_cx, player_cy):
                color = arcade.color.RED
            elif (cx, cy) in simulated_chunks:
                color = arcade.color.BLUE
            elif (cx, cy) in simulated_enemy_chunks:
                color = arcade.color.GREEN
            else:
                color = arcade.color.WHITE
            arcade.draw_rect_filled(
                arcade.LBWH(left, bottom, MINIMAP_CHUNK_SIZE, MINIMAP_CHUNK_SIZE),
                color,
            )

        text_x = bg_left + bg_w - 4
        text_y = bg_bottom + 4 + 2 * LINE_HEIGHT
        self._minimap_chunk_text.text = f"Chunk: ({player_cx}, {player_cy})"
        self._minimap_chunk_text.x = text_x
        self._minimap_chunk_text.y = text_y
        self._minimap_chunk_text.draw()

        self._minimap_pos_text.text = f"Pos: ({int(px)}, {int(py)})"
        self._minimap_pos_text.x = text_x
        self._minimap_pos_text.y = text_y - LINE_HEIGHT
        self._minimap_pos_text.draw()

        entity_text = arcade.Text(
            f"Entities: {len(self._simulated_enemies)} / {len(self.enemies)}",
            text_x,
            text_y - 2 * LINE_HEIGHT,
            arcade.color.WHITE,
            font_size=10,
            anchor_x="right",
        )
        entity_text.draw()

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
            for enemy in self._simulated_enemies:
                enemy.draw()
            if not self.loadout.is_sword_active:
                self.player.draw()
            self.loadout.draw()
            
            # Draw circle marker
            self._yellow_effect.draw()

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

                for enemy in self._simulated_enemies:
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
        self._draw_minimap()
        self._draw_crystal_inventory()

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
    
    def _draw_crystal_inventory(self) -> None:
        MARGIN = 10
        LINE_HEIGHT = 22
        DIAMOND_SIZE = 8
        FONT_SIZE = 12


        display_order = [
            CrystalColor.BLUE,
            CrystalColor.RED,
            CrystalColor.BLACK,
            CrystalColor.YELLOW,
        ]

        # Background
        PADDING_X = 1
        PADDING_Y = 1
        block_w = 80 + PADDING_X * 2
        block_h = LINE_HEIGHT * len(display_order) + PADDING_Y * 2 + 7
        background_left = self.window.width - MARGIN - block_w
        background_bottom = self.window.height - MARGIN - block_h + 5

        arcade.draw_rect_filled(
            arcade.LBWH(background_left, background_bottom, block_w, block_h),
            (0, 0, 0, 60),  # 60/255 ≈ très transparent
        )

        x = self.window.width - MARGIN
        y = self.window.height - MARGIN

        for color in display_order:
            count = self._inventory[color]
            rgb = CRYSTAL_COLORS[color]

            # Diamond icon (rotated square)
            cx = x - 60  # left of the text
            cy = y - LINE_HEIGHT / 2
            arcade.draw_polygon_filled([
                (cx, cy + DIAMOND_SIZE),
                (cx + DIAMOND_SIZE, cy),
                (cx, cy - DIAMOND_SIZE),
                (cx - DIAMOND_SIZE, cy),
            ], rgb)
            arcade.draw_polygon_outline([
                (cx, cy + DIAMOND_SIZE),
                (cx + DIAMOND_SIZE, cy),
                (cx, cy - DIAMOND_SIZE),
                (cx - DIAMOND_SIZE, cy),
            ], arcade.color.WHITE, 1)

            text_color = (
                arcade.color.RED
                if count > 0 and count % CRYSTAL_EFFECT_THRESHOLD == 0
                else arcade.color.WHITE
            )

            inv_text = self._inventory_texts[color]
            inv_text.text = f": {count}"
            inv_text.x = cx + DIAMOND_SIZE + 4
            inv_text.y = cy - FONT_SIZE // 2
            inv_text.color = text_color
            inv_text.draw()

            if color == CrystalColor.RED and self._red_slow_timer > 0:
                self._slow_text.text = f"Slow ({int(self._red_slow_timer)}s)"
                self._slow_text.x = cx + DIAMOND_SIZE + 4 + 23
                self._slow_text.y = cy - FONT_SIZE // 2
                self._slow_text.draw()

            if color == CrystalColor.RED and self._red_slow_timer > 0:
                slow_text = f"Slow ({int(self._red_slow_timer)}s)"
                text_x = cx - DIAMOND_SIZE - 22
                text_y = cy - (FONT_SIZE - 3) // 2 + 30
                text_w = len(slow_text) * (FONT_SIZE - 3) * 0.55

                arcade.draw_rect_filled(
                    arcade.LBWH(text_x - text_w - 4, text_y - 2, text_w + 8, (FONT_SIZE - 3) + 6),
                    (0, 0, 0, 60),
                )

                self._slow_popup_text.text = slow_text
                self._slow_popup_text.x = text_x
                self._slow_popup_text.y = text_y
                self._slow_popup_text.draw()

            y -= LINE_HEIGHT 

    # @profile
    def on_update(self, delta_time: float) -> None:
        self._sync_gate_obstacles()
        self._update_entities(delta_time)
        self._update_camera()
        if self._check_collisions():
            return

        if self.chunked_map_manager is not None:
            self.chunked_map_manager.update(self.player.pos)
            white_chunks = self._get_white_chunks()
            if white_chunks:
                self.chunked_map_manager.remove_chunks(white_chunks[:LAZY_CHUNK_PROCESSING_PER_FRAME])

    def _get_white_chunks(self) -> list[tuple[int, int]]:
        if self.chunked_map_manager is None:
            return []
        px, py = self.player.pos
        player_cx = int(px // (CHUNK_SIZE * TILE_SIZE))
        player_cy = int(py // (CHUNK_SIZE * TILE_SIZE))
        simulated_chunks: set[tuple[int, int]] = set()
        for dy in range(-SIMULATION_DISTANCE_RADIUS, SIMULATION_DISTANCE_RADIUS + 1):
            for dx in range(-SIMULATION_DISTANCE_RADIUS, SIMULATION_DISTANCE_RADIUS + 1):
                simulated_chunks.add((player_cx + dx, player_cy + dy))
        simulated_enemy_chunks: set[tuple[int, int]] = set()
        for enemy in self._simulated_enemies:
            for chunk in self._enemy_to_chunks.get(enemy, set()):
                simulated_enemy_chunks.add(chunk)
        white: list[tuple[int, int]] = []
        for cx, cy in self.chunked_map_manager.loaded_chunks:
            if (cx, cy) != (player_cx, player_cy) and (cx, cy) not in simulated_chunks and (cx, cy) not in simulated_enemy_chunks:
                white.append((cx, cy))
        return white

    def _sync_gate_obstacles(self) -> None:
        for gate in self.SGS.gates:
            in_obstacles = gate in self.obstacles
            if gate.is_closed and not in_obstacles:
                self.obstacles.append(gate)
            elif not gate.is_closed and in_obstacles:
                self.obstacles.remove(gate)

    def _update_entities(self, delta_time: float) -> None:
        sword_active = self.loadout.is_sword_active
        if self.player.ghost_mode:
            # In ghost mode: move freely without any collision detection
            self.player.sprite.center_x += self.player.sprite.change_x
            self.player.sprite.center_y += self.player.sprite.change_y
        elif not sword_active:
            # Normal mode
            self.physics_engine.update()
        self.player.on_update(delta_time)

        for crystal in self.crystals:
            crystal.on_update(delta_time)

        for enemy in self.enemies:
            self._update_enemy_chunk_mapping(enemy)

        self._simulated_enemies = self._get_enemies_in_simulation_range()
        for enemy in self._simulated_enemies:
            enemy.speed_multiplier = self._red_effect.get_enemy_speed_multiplier()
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
        for s in set(killed):
            if s in self.enemies:
                self.enemies.remove(s)
            self._unregister_enemy_chunks(s)
            for chunk_sprites in self._sprites_by_chunk.values():
                chunk_sprites.discard(s)
            self._simulated_enemies.discard(s)
        for c in collected:
            self._collect_crystal(c)
        
        # Update active effects
        self._red_effect.update(delta_time)
        self._yellow_effect.update(delta_time)

        if self._red_slow_timer > 0:
            self._red_slow_timer -= delta_time

    def _collect_crystal(self, crystal: Crystal) -> None:
        self.crystals.remove(crystal)
        self.score += 1
        self.score_text.text = f"Score: {self.score}"
        
        # Accumulate crystal and check if effect should trigger
        color = crystal._crystal_color
        self._crystal_counts[color] += 1
        self._inventory[color] += 1
        
        if self._crystal_counts[color] >= CRYSTAL_EFFECT_THRESHOLD:
            CRYSTAL_EFFECTS[color].activate(self, crystal.position[0], crystal.position[1])
            if color == CrystalColor.RED:
                self._red_slow_timer = SLOW_DOWN_TIME
            self._crystal_counts[color] = 0
            self._inventory[color] -= CRYSTAL_EFFECT_THRESHOLD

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
    def _check_collisions(self) -> bool: # was changed to bool, to return True when the player must die, and if so to exit out of the update function to not generate excess chunks, bug fixed
        for crystal in self.crystals[:]:
            if not crystal.collected and arcade.check_for_collision(
                self.player.sprite, crystal
            ):
                crystal.collect()
                self._collect_crystal(crystal)

        # In ghost mode, player doesn't die from enemy or hole collisions
        if not self.player.ghost_mode:
            if any(arcade.check_for_collision(self.player.sprite, s) for s in self._simulated_enemies):
                self._reset_game()
                return True

            px, py = self.player.pos
            if (round(px), round(py)) in self.hole_danger_zone:
                self._reset_game()
                return True

        return False

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        if symbol == arcade.key.ESCAPE:
            self._reset_game()
            return
        if symbol == arcade.key.D:
            px, py = self.player.pos
            self.loadout.use(px, py, self.player.facing)
            return

        if symbol == arcade.key.R:
            self.loadout.cycle()
            return

        if symbol == arcade.key.Q:
            arcade.exit()
            return

        direction = KEY_TO_DIRECTION.get(symbol)
        if direction is not None:
            self.player.on_direction_press(direction)

    def on_key_release(self, symbol: int, modifiers: int) -> None:
        direction = KEY_TO_DIRECTION.get(symbol)
        if direction is not None:
            self.player.on_direction_release(direction)

    def on_map_update(self, new_map: Map, new_chunks: list[tuple[int, int]] | None = None, removed_chunks: list[tuple[int, int]] | None = None) -> None:
        self.map = new_map
        self.world_width = new_map.width * TILE_SIZE
        self.world_height = new_map.height * TILE_SIZE

        if removed_chunks:
            self._deleted_chunks.update(removed_chunks)
            self._remove_chunk_sprites(removed_chunks)

        if new_chunks:
            self._patch_from_new_chunks(new_chunks)
            self.hole_danger_zone = compute_hole_danger_zone(self.holes)

        for enemy in self.enemies:
            enemy.on_map_swap(self.map, self.player, lambda: self.obstacles)

    def _reset_game(self) -> None:
        new_sgs = SwitchGateSystem(self.SGS.switch_configs, self.SGS.gate_configs)
        if self.chunked_map_manager is not None:
            if isinstance(self.chunked_map_manager, TiledChunkedMapManager):
                self.chunked_map_manager._base_sgs = new_sgs
                self.chunked_map_manager.clear_memory()
                self.chunked_map_manager.on_map_update = None
                self.chunked_map_manager.update((0, 0))
                new_map = self.chunked_map_manager._current_map
                if new_map is None:
                    new_map = self.chunked_map_manager.build_map()
                self.window.show_view(
                    GameView(new_map, new_sgs, chunked_map_manager=self.chunked_map_manager)
                )
            else:
                source_map = self.chunked_map_manager._source_map
                if source_map is not None:
                    new_cmm = ChunkedMapManager.from_map(source_map)
                    new_map = new_cmm.build_map()
                else:
                    new_cmm = self.chunked_map_manager
                    new_map = new_cmm.build_map()
                self.window.show_view(
                    GameView(new_map, new_sgs, chunked_map_manager=new_cmm)
                )
        else:
            self.window.show_view(
                GameView(self.map, new_sgs, chunked_map_manager=self.chunked_map_manager)
            )

    # @profile
    def _patch_from_new_chunks(self, chunks: list[tuple[int, int]]) -> None:
        if self.chunked_map_manager is None:
            return
        for chunk_x, chunk_y in chunks:
            chunk = self.chunked_map_manager.get(chunk_x, chunk_y)
            if chunk is None:
                continue

            chunk_sprites: set[arcade.Sprite | Crystal | Hole | Enemy] = set()
            for local_y in range(CHUNK_SIZE):
                for local_x in range(CHUNK_SIZE):
                    abs_x = chunk_x * CHUNK_SIZE + local_x
                    abs_y = chunk_y * CHUNK_SIZE + local_y

                    cell = chunk.get(local_x, local_y)
                    world_x = grid_to_pixels(abs_x)
                    world_y = grid_to_pixels(abs_y)

                    grass = arcade.Sprite(TEXTURE_GRASS, scale=SCALE)
                    grass.position = (world_x, world_y)
                    self.grounds.append(grass)
                    chunk_sprites.add(grass)

                    if cell == GridCell.BUSH:
                        sprite = arcade.Sprite(TEXTURE_BUSH, scale=SCALE)
                        sprite.position = (world_x, world_y)
                        self.static_obstacles.append(sprite)
                        self.obstacles.append(sprite)
                        chunk_sprites.add(sprite)
                    elif cell == GridCell.CRYSTAL:
                        crystal = Crystal(abs_x, abs_y, SCALE, generate_random_crystal_color())
                        self.crystals.append(crystal)
                        chunk_sprites.add(crystal)
                    elif cell in (GridCell.SPINNER_H, GridCell.SPINNER_V):
                        enemy = Spinner(abs_x, abs_y, cell == GridCell.SPINNER_H, self.map, SCALE)
                        self.enemies.append(enemy)
                        self._register_enemy_chunks(enemy)
                        chunk_sprites.add(enemy)
                    elif cell == GridCell.HOLE:
                        hole = Hole(abs_x, abs_y, SCALE)
                        self.holes.append(hole)
                        chunk_sprites.add(hole)
                    elif cell == GridCell.BAT:
                        enemy = Bat(abs_x, abs_y, SCALE)
                        self.enemies.append(enemy)
                        self._register_enemy_chunks(enemy)
                        chunk_sprites.add(enemy)
                    elif cell == GridCell.SLIME:
                        enemy = Slime(abs_x, abs_y, SCALE, self.map, self.player, lambda: self.obstacles)
                        self.enemies.append(enemy)
                        self._register_enemy_chunks(enemy)
                        chunk_sprites.add(enemy)
                    elif cell == GridCell.LAVA:
                        sprite = arcade.Sprite(TEXTURE_GRASS, scale=SCALE)
                        sprite.position = (world_x, world_y)
                        self.lava.append(sprite)
                        chunk_sprites.add(sprite)

            self._sprites_by_chunk[(chunk_x, chunk_y)] = chunk_sprites

    def _remove_chunk_sprites(self, chunks: list[tuple[int, int]]) -> None:
        for chunk_x, chunk_y in chunks:
            chunk_sprites = self._sprites_by_chunk.pop((chunk_x, chunk_y), None)
            if chunk_sprites is None:
                continue
            for obj in chunk_sprites:
                if isinstance(obj, Enemy):
                    if obj in self.enemies:
                        self.enemies.remove(obj)
                    self._unregister_enemy_chunks(obj)
                elif isinstance(obj, Crystal):
                    if obj in self.crystals:
                        self.crystals.remove(obj)
                elif isinstance(obj, Hole):
                    if obj in self.holes:
                        self.holes.remove(obj)
                elif isinstance(obj, arcade.Sprite):
                    if obj in self.grounds:
                        self.grounds.remove(obj)
                    if obj in self.static_obstacles:
                        self.static_obstacles.remove(obj)
                    if obj in self.obstacles:
                        self.obstacles.remove(obj)
                    if obj in self.lava:
                        self.lava.remove(obj)
