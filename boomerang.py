import math
from enum import Enum, auto

import arcade

from constants import *
from crystal import Crystal
from direction import Direction
from enemy import Enemy
from switch_gate_system import Switch
from textures import ANIMATION_BOOMERANG, TEXTURE_ICON_BOOMERANG
from weapons import Weapon


class BoomerangState(Enum):
    """Possible states of the boomerang projectile."""

    INACTIVE = auto()
    LAUNCHING = auto()
    RETURNING = auto()


class Boomerang(Weapon):
    """A projectile that travels outward, can kill spinners, and returns to the player."""

    state: BoomerangState
    _distance_travelled: float
    _dx: float
    _dy: float
    _hit_switches: set[str]

    def __init__(self) -> None:
        self._sprite = arcade.TextureAnimationSprite(
            animation=ANIMATION_BOOMERANG, scale=SCALE
        )
        self._sprite_list: arcade.SpriteList = arcade.SpriteList()
        self._sprite_list.append(self._sprite)
        self.state = BoomerangState.INACTIVE
        self._distance_travelled = 0.0
        self._dx = 0.0
        self._dy = 0.0
        self._hit_switches = set()

    @property
    def is_active(self) -> bool:
        return self.state != BoomerangState.INACTIVE

    @property
    def icon_texture(self) -> arcade.Texture:
        return TEXTURE_ICON_BOOMERANG

    def use(self, x: float, y: float, direction: Direction) -> None:
        """Launch the boomerang from (x, y) in the given direction. No-op if already active."""
        if self.state != BoomerangState.INACTIVE:
            return
        self._sprite.center_x = x
        self._sprite.center_y = y
        self._dx = direction.dx * BOOMERANG_SPEED
        self._dy = direction.dy * BOOMERANG_SPEED
        self._distance_travelled = 0.0
        self._hit_switches.clear()
        self.state = BoomerangState.LAUNCHING

    def tick(
        self,
        delta_time: float,
        player_x: float,
        player_y: float,
        walls: arcade.SpriteList,
        enemies: list[Enemy],
        crystals: list[Crystal],
        switches: list[Switch],
    ) -> tuple[list[Enemy], list[Crystal]]:
        """Update the boomerang and return (killed enemies, [])."""
        if self.state == BoomerangState.INACTIVE:
            return [], []

        self._sprite.update_animation(delta_time)
        self._sprite.hit_box = arcade.hitbox.RotatableHitBox(
            self._sprite.texture.hit_box_points,
            position=self._sprite.position,
            scale=(self._sprite.scale_x, self._sprite.scale_y),
        )
        killed: set[Enemy] = set()

        if self.state == BoomerangState.LAUNCHING:
            self._sprite.center_x += self._dx
            self._sprite.center_y += self._dy
            self._distance_travelled += BOOMERANG_SPEED

            hit_wall = arcade.check_for_collision_with_list(self._sprite, walls)

            for s in enemies:
                if arcade.check_for_collision(self._sprite, s):
                    killed.add(s)

            for switch in switches:
                if arcade.check_for_collision(self._sprite, switch):
                    if switch.id not in self._hit_switches:
                        switch.toggle_state()
                        self._hit_switches.add(switch.id)
                else:
                    self._hit_switches.discard(switch.id)

            if killed or hit_wall or self._distance_travelled >= BOOMERANG_MAX_RANGE:
                self.state = BoomerangState.RETURNING

        if self.state == BoomerangState.RETURNING:
            dx = player_x - self._sprite.center_x
            dy = player_y - self._sprite.center_y
            dist = math.hypot(dx, dy)

            if dist <= BOOMERANG_RETURN_THRESHOLD:
                self.state = BoomerangState.INACTIVE
                return list(killed), []

            self._sprite.center_x += (dx / dist) * BOOMERANG_SPEED
            self._sprite.center_y += (dy / dist) * BOOMERANG_SPEED

            for s in enemies:
                if s not in killed and arcade.check_for_collision(self._sprite, s):
                    killed.add(s)

            for switch in switches:
                if arcade.check_for_collision(self._sprite, switch):
                    if switch.id not in self._hit_switches:
                        switch.toggle_state()
                        self._hit_switches.add(switch.id)
                else:
                    self._hit_switches.discard(switch.id)

        return list(killed), []

    def draw(self) -> None:
        if self.state != BoomerangState.INACTIVE:
            self._sprite_list.draw()
