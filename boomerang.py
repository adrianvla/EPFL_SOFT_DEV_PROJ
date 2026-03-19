import math
from enum import Enum

import arcade

from constants import *
from crystal import Crystal
from direction import Direction
from spinner import Spinner
from textures import ANIMATION_BOOMERANG, TEXTURE_ICON_BOOMERANG
from weapons import Weapon


class BoomerangState(Enum):
    """Possible states of the boomerang projectile."""

    INACTIVE = 0
    LAUNCHING = 1
    RETURNING = 2


class Boomerang(Weapon):
    """A projectile that travels outward, can kill spinners, and returns to the player."""

    state: BoomerangState
    _distance_travelled: float
    _dx: float
    _dy: float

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
        self.state = BoomerangState.LAUNCHING

    def tick(
        self,
        delta_time: float,
        player_x: float,
        player_y: float,
        walls: arcade.SpriteList,
        spinners: list[Spinner],
        crystals: list[Crystal],
    ) -> tuple[list[Spinner], list[Crystal]]:
        """Update the boomerang and return (killed spinners, [])."""
        if self.state == BoomerangState.INACTIVE:
            return [], []

        self._sprite.update_animation(delta_time)
        killed: set[Spinner] = set()

        if self.state == BoomerangState.LAUNCHING:
            self._sprite.center_x += self._dx
            self._sprite.center_y += self._dy
            self._distance_travelled += BOOMERANG_SPEED

            hit_wall = arcade.check_for_collision_with_list(self._sprite, walls)

            for s in spinners:
                if arcade.check_for_collision(self._sprite, s):
                    killed.add(s)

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

            for s in spinners:
                if s not in killed and arcade.check_for_collision(self._sprite, s):
                    killed.add(s)

        return list(killed), []

    def draw(self) -> None:
        if self.state != BoomerangState.INACTIVE:
            self._sprite_list.draw()
