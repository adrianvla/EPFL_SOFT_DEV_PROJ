import math
from enum import Enum

import arcade

from constants import BOOMERANG_MAX_RANGE, BOOMERANG_RETURN_THRESHOLD, BOOMERANG_SPEED, SCALE
from direction import Direction
from textures import ANIMATION_BOOMERANG


class BoomerangState(Enum): #we also used an enum for states here
    INACTIVE = 0
    LAUNCHING = 1
    RETURNING = 2


class Boomerang(arcade.TextureAnimationSprite):
    state: BoomerangState
    _distance_travelled: float
    _dx: float
    _dy: float

    def __init__(self) -> None:
        super().__init__(animation=ANIMATION_BOOMERANG, scale=SCALE)
        self._sprite_list: arcade.SpriteList = arcade.SpriteList()
        self._sprite_list.append(self)
        self.state = BoomerangState.INACTIVE
        self._distance_travelled = 0.0
        self._dx = 0.0
        self._dy = 0.0

    def launch(self, x: float, y: float, direction: Direction) -> None:
        if self.state != BoomerangState.INACTIVE:
            return
        self.center_x = x
        self.center_y = y
        self._dx = direction.dx * BOOMERANG_SPEED
        self._dy = direction.dy * BOOMERANG_SPEED
        self._distance_travelled = 0.0
        self.state = BoomerangState.LAUNCHING

    def on_update(self, delta_time: float, player_x: float, player_y: float,
                  walls: arcade.SpriteList, spinners: list) -> list:
        # we update boomerang position here, we return list of spinners that got killed
        if self.state == BoomerangState.INACTIVE:
            return []

        self.update_animation(delta_time)
        killed: list = []

        if self.state == BoomerangState.LAUNCHING:
            self.center_x += self._dx
            self.center_y += self._dy
            self._distance_travelled += BOOMERANG_SPEED

            # Check if hit a wall
            hit_wall = arcade.check_for_collision_with_list(self, walls)

            # Check if hit a spinner
            for s in spinners:
                if arcade.check_for_collision(self, s):
                    killed.append(s)

            if killed or hit_wall or self._distance_travelled >= BOOMERANG_MAX_RANGE:
                self.state = BoomerangState.RETURNING

        elif self.state == BoomerangState.RETURNING:
            dx = player_x - self.center_x
            dy = player_y - self.center_y
            dist = math.sqrt(dx * dx + dy * dy)

            if dist <= BOOMERANG_RETURN_THRESHOLD:
                self.state = BoomerangState.INACTIVE
                return killed

            # Normalize and move towards player
            self.center_x += (dx / dist) * BOOMERANG_SPEED
            self.center_y += (dy / dist) * BOOMERANG_SPEED

            # Kill spinners on return path too
            for s in spinners:
                if arcade.check_for_collision(self, s):
                    killed.append(s)

        return killed

    def draw(self) -> None:
        if self.state != BoomerangState.INACTIVE:
            self._sprite_list.draw()
