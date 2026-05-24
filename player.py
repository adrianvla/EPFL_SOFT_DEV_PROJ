from typing import Final
import math
import arcade

from constants import ORIG_TILE_SIZE, PLAYER_MOVEMENT_SPEED, SCALE
from direction import Direction
from map import Map
from textures import (
    ANIMATION_PLAYER_IDLE_DOWN,
    ANIMATION_PLAYER_IDLE_LEFT,
    ANIMATION_PLAYER_IDLE_RIGHT,
    ANIMATION_PLAYER_IDLE_UP,
    ANIMATION_PLAYER_RUN_DOWN,
    ANIMATION_PLAYER_RUN_LEFT,
    ANIMATION_PLAYER_RUN_RIGHT,
    ANIMATION_PLAYER_RUN_UP,
    ANIMATION_PHANTOM_IDLE_LEFT,
    ANIMATION_PHANTOM_IDLE_RIGHT,
    ANIMATION_PHANTOM_RUN_LEFT,
    ANIMATION_PHANTOM_RUN_RIGHT,
)
from utils import grid_to_pixels

IDLE_ANIMATIONS: dict[Direction, arcade.TextureAnimation] = {
    Direction.SUD: ANIMATION_PLAYER_IDLE_DOWN,
    Direction.NORD: ANIMATION_PLAYER_IDLE_UP,
    Direction.OUEST: ANIMATION_PLAYER_IDLE_LEFT,
    Direction.EST: ANIMATION_PLAYER_IDLE_RIGHT,
}

RUN_ANIMATIONS: dict[Direction, arcade.TextureAnimation] = {
    Direction.SUD: ANIMATION_PLAYER_RUN_DOWN,
    Direction.NORD: ANIMATION_PLAYER_RUN_UP,
    Direction.OUEST: ANIMATION_PLAYER_RUN_LEFT,
    Direction.EST: ANIMATION_PLAYER_RUN_RIGHT,
}

PHANTOM_IDLE_ANIMATIONS: dict[Direction, arcade.TextureAnimation] = {
    Direction.SUD: ANIMATION_PHANTOM_IDLE_LEFT,
    Direction.NORD: ANIMATION_PHANTOM_IDLE_LEFT, 
    Direction.OUEST: ANIMATION_PHANTOM_IDLE_LEFT,
    Direction.EST: ANIMATION_PHANTOM_IDLE_RIGHT,
}

PHANTOM_RUN_ANIMATIONS: dict[Direction, arcade.TextureAnimation] = {
    Direction.SUD: ANIMATION_PHANTOM_RUN_LEFT,
    Direction.NORD: ANIMATION_PHANTOM_RUN_LEFT,
    Direction.OUEST: ANIMATION_PHANTOM_RUN_LEFT,
    Direction.EST: ANIMATION_PHANTOM_RUN_RIGHT,
}


class Player:
    """The player character, wrapping an animated sprite with input handling."""

    sprite: Final[arcade.TextureAnimationSprite]
    sprite_list: Final[arcade.SpriteList[arcade.TextureAnimationSprite]]
    pressed_directions: list[Direction]
    facing: Direction
    ghost_mode: bool
    ghost_mode_duration: float

    @property  # Quick way to get the player's position.
    def pos(self) -> tuple[float, float]:
        return (self.sprite.center_x, self.sprite.center_y)

    def __init__(self, game_map: Map) -> None:
        self.sprite = arcade.TextureAnimationSprite(
            animation=ANIMATION_PLAYER_IDLE_DOWN,
            scale=SCALE,
            center_x=grid_to_pixels(game_map.player_start_x),
            center_y=grid_to_pixels(game_map.player_start_y),
        )
        self.sprite_list = arcade.SpriteList()
        self.sprite_list.append(self.sprite)
        self.pressed_directions = []
        self.facing = Direction.SUD
        self.ghost_mode = False
        self.ghost_mode_duration = 0.0

    def on_update(self, delta_time: float) -> None:
        self._update_facing()
        self._update_ghost_mode(delta_time)
        self._update_animation()
        self.sprite.update_animation()
        # Rebuild a smaller hitbox every frame (Arcade resets it on texture/animation
        # changes). Full bounding box is ±8 (16px texture); ±7 → 28px game-space,
        # giving 2px clearance on each side of a 32px (1-tile) gap.
        h = ORIG_TILE_SIZE / 2 - 1  # 7.0 in texture space → 14px → 28px at SCALE=2
        self.sprite.hit_box = arcade.hitbox.RotatableHitBox(
            [(-h, -h), (h, -h), (h, h), (-h, h)],
            position=self.sprite.position,
            scale=(self.sprite.scale_x, self.sprite.scale_y),
        )

    def _update_facing(self) -> None:
        if Direction.SUD in self.pressed_directions:
            self.facing = Direction.SUD
        elif Direction.NORD in self.pressed_directions:
            self.facing = Direction.NORD
        elif Direction.OUEST in self.pressed_directions:
            self.facing = Direction.OUEST
        elif Direction.EST in self.pressed_directions:
            self.facing = Direction.EST

    def _update_ghost_mode(self, delta_time: float) -> None:
        if self.ghost_mode:
            self.ghost_mode_duration -= delta_time
            if self.ghost_mode_duration <= 0.0:
                self.ghost_mode = False
                self.ghost_mode_duration = 0.0

    def _update_animation(self) -> None:
        is_moving = self.sprite.change_x != 0 or self.sprite.change_y != 0
        
        if self.ghost_mode:
            anims = PHANTOM_RUN_ANIMATIONS if is_moving else PHANTOM_IDLE_ANIMATIONS
        else:
            anims = RUN_ANIMATIONS if is_moving else IDLE_ANIMATIONS
        
        target = anims[self.facing]
        if self.sprite.animation is not target:
            self.sprite.animation = target

    def on_direction_press(self, direction: Direction) -> None:
        if direction not in self.pressed_directions:
            self.pressed_directions.append(direction)
        self._update_movement()

    def on_direction_release(self, direction: Direction) -> None:
        if direction in self.pressed_directions:
            self.pressed_directions.remove(direction)
        self._update_movement()

    def activate_ghost_mode(self, duration: float = 10.0) -> None:
        """Activate ghost mode fot t <= duration"""
        self.ghost_mode = True
        self.ghost_mode_duration = duration

    def _update_movement(self) -> None:
        has_est = Direction.EST in self.pressed_directions
        has_ouest = Direction.OUEST in self.pressed_directions
        if has_est and has_ouest:
            # Last pressed horizontal direction wins
            last_h = next(
                d
                for d in reversed(self.pressed_directions)
                if d in (Direction.EST, Direction.OUEST)
            )
            self.sprite.change_x = last_h.dx * PLAYER_MOVEMENT_SPEED
        elif has_est:
            self.sprite.change_x = Direction.EST.dx * PLAYER_MOVEMENT_SPEED
        elif has_ouest:
            self.sprite.change_x = Direction.OUEST.dx * PLAYER_MOVEMENT_SPEED
        else:
            self.sprite.change_x = 0

        has_nord = Direction.NORD in self.pressed_directions
        has_sud = Direction.SUD in self.pressed_directions
        if has_nord and has_sud:
            # Last pressed vertical direction wins
            last_v = next(
                d
                for d in reversed(self.pressed_directions)
                if d in (Direction.NORD, Direction.SUD)
            )
            self.sprite.change_y = last_v.dy * PLAYER_MOVEMENT_SPEED
        elif has_nord:
            self.sprite.change_y = Direction.NORD.dy * PLAYER_MOVEMENT_SPEED
        elif has_sud:
            self.sprite.change_y = Direction.SUD.dy * PLAYER_MOVEMENT_SPEED
        else:
            self.sprite.change_y = 0

        if self.sprite.change_x != 0 and self.sprite.change_y != 0:
            factor = PLAYER_MOVEMENT_SPEED / math.hypot(
                self.sprite.change_x, self.sprite.change_y
            )
            self.sprite.change_x *= factor
            self.sprite.change_y *= factor

    @property  # Convenience to get the sprite's velocity.
    def change_x(self) -> float:
        return self.sprite.change_x

    @property
    def change_y(self) -> float:
        return self.sprite.change_y

    @change_x.setter  # Convenience to modify the sprite's velocity.
    def change_x(self, value: float) -> None:
        self.sprite.change_x = value

    @change_y.setter
    def change_y(self, value: float) -> None:
        self.sprite.change_y = value

    def draw(self) -> None:
        self.sprite_list.draw()
