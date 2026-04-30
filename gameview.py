from typing import Final

import arcade

from bat import Bat
from boomerang import Boomerang
from constants import (
    CAMERA_MARGIN,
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
    """Main in-game view: handles rendering, input, and game logic."""

    world_width: Final[int]
    world_height: Final[int]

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

    def __init__(
        self,
        game_map: Map,
        sgs: SwitchGateSystem | None = None,
        *,
        preserve_state_from: GameView | None = None,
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

        for y in range(game_map.height):
            for x in range(
                game_map.width
            ):  # convert every tile to its sprite/object/class/whatever
                cell = game_map.get(x, y)

                grass = arcade.Sprite(TEXTURE_GRASS, scale=SCALE)
                grass.position = (grid_to_pixels(x), grid_to_pixels(y))
                self.grounds.append(grass)

                if cell == GridCell.BUSH:
                    sprite = arcade.Sprite(TEXTURE_BUSH, scale=SCALE)
                    sprite.position = (grid_to_pixels(x), grid_to_pixels(y))
                    self.static_obstacles.append(sprite)
                    self.obstacles.append(sprite)
                elif cell == GridCell.CRYSTAL:
                    crystal = Crystal(x, y, SCALE)
                    self.crystals.append(crystal)
                elif cell in (GridCell.SPINNER_H, GridCell.SPINNER_V):
                    enemy = Spinner(x, y, cell == GridCell.SPINNER_H, game_map, SCALE)
                    self.enemies.append(enemy)
                elif cell == GridCell.HOLE:
                    hole = Hole(x, y, SCALE)
                    self.holes.append(hole)
                elif cell == GridCell.BAT:
                    bat = Bat(x, y, SCALE)
                    self.enemies.append(bat)
                elif cell == GridCell.SLIME:
                    slime = Slime(
                        x, y, SCALE, game_map, self.player, lambda: self.obstacles
                    )
                    self.enemies.append(slime)

        for gate in self.SGS.gates:
            if gate.is_closed:
                self.obstacles.append(gate)

        self.hole_danger_zone = compute_hole_danger_zone(self.holes)

        self.physics_engine = arcade.PhysicsEngineSimple(
            self.player.sprite, self.obstacles
        )

        self.camera = arcade.camera.Camera2D()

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

            self.enemies.clear()
            for enemy in preserve_state_from.enemies:
                if isinstance(enemy, Spinner):
                    enemy.update_map(game_map)
                elif isinstance(enemy, Slime):
                    enemy.update_map(game_map, self.player, lambda: self.obstacles)
                self.enemies.append(enemy)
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
            # Hide player sprite while sword is swinging (optional enhancement)
            if not self.loadout.is_sword_active:
                self.player.draw()
            self.loadout.draw()

            # do not modify the following piece of code, pls. - Adrian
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
            # After this line you can. Thank you for listening. *D# D# E, D# D# D# D# E, D# D# D# D# E* Only a small percentage of people that watch my videos are actually subscribed. So if you end up liking this video, consider subscribing. It's free and you can always change your mind. Enjoy the video.
            # Oh you're actually reading this? Mind boggling. Bonkers. Abysmal. while u r here read more about awesome facts about nature here https://cdn.morisinc.net/10-facts-about-nature/

        # HUD: draw weapon icon in screen space (outside camera)
        self._draw_hud()

    def _draw_hud(self) -> None:
        """Draw the active weapon icon and score."""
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
        self._sync_gate_obstacles()  # before to update entities
        self._update_entities(delta_time)
        self._sync_gate_obstacles()  # after to ensure that it's updated for the collisions
        self._update_camera()
        self._check_collisions()

    def _sync_gate_obstacles(self) -> None:
        for gate in self.SGS.gates:
            in_obstacles = gate in self.obstacles
            if gate.is_closed and not in_obstacles:
                self.obstacles.append(gate)
            elif not gate.is_closed and in_obstacles:
                self.obstacles.remove(gate)

    def _update_entities(self, delta_time: float) -> None:
        # Block player movement while sword is swinging (optional enhancement)
        sword_active = self.loadout.is_sword_active
        if not sword_active:
            self.physics_engine.update()
        self.player.on_update(delta_time)

        for crystal in self.crystals:
            crystal.on_update(delta_time)

        for enemy in self.enemies:
            enemy.on_update(delta_time)

        # ── Weapon update ──────────────────────────────────────────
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
        """Remove a crystal and increment the score."""
        self.crystals.remove(crystal)
        self.score += 1
        self.score_text.text = f"Score: {self.score}"

    def _update_camera(self) -> None:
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

        cam_x = max(vw / 2, min(cam_x, self.world_width - vw / 2))
        cam_y = max(vh / 2, min(cam_y, self.world_height - vh / 2))

        self.camera.position = (cam_x, cam_y)

    def _check_collisions(self) -> None:
        # ── Crystal collision detection ─────────────────────────────
        for crystal in self.crystals[:]:
            if not crystal.collected and arcade.check_for_collision(
                self.player.sprite, crystal
            ):
                crystal.collect()
                self._collect_crystal(crystal)

        # ── Enemy collision detection (player dies) ────────────────
        if any(arcade.check_for_collision(self.player.sprite, s) for s in self.enemies):
            self.window.show_view(GameView(self.map, self.SGS))
            return

        # ── Hole collision detection (player falls) ─────────────────
        px, py = self.player.pos
        if (round(px), round(py)) in self.hole_danger_zone:
            self.window.show_view(GameView(self.map, self.SGS))

    def on_key_press(self, symbol: int, modifiers: int) -> None:
        if symbol == arcade.key.ESCAPE:
            self.window.show_view(GameView(self.map, self.SGS))
            return

        if symbol == arcade.key.T: # test swapping map, must not restart the game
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
        new_view = GameView(new_map, self.SGS, preserve_state_from=self)
        self.window.show_view(new_view)