import arcade

from constants import SCALE, SWORD_TOTAL_DURATION
from crystal import Crystal
from direction import Direction
from enemy import Enemy
from switch_gate_system import Switch
from textures import (
    ANIMATION_SWORD_DOWN,
    ANIMATION_SWORD_LEFT,
    ANIMATION_SWORD_RIGHT,
    ANIMATION_SWORD_UP,
    TEXTURE_ICON_SWORD,
)
from weapons import Weapon

SWORD_ANIMATIONS: dict[Direction, arcade.TextureAnimation] = {
    Direction.SUD: ANIMATION_SWORD_DOWN,
    Direction.NORD: ANIMATION_SWORD_UP,
    Direction.OUEST: ANIMATION_SWORD_LEFT,
    Direction.EST: ANIMATION_SWORD_RIGHT,
}


class Sword(Weapon):
    _timer: float
    _active: bool
    _hit_switches: set[str]

    def __init__(self) -> None:
        self._sprite = arcade.TextureAnimationSprite(
            animation=ANIMATION_SWORD_DOWN, scale=SCALE
        )
        self._sprite_list: arcade.SpriteList = arcade.SpriteList()
        self._sprite_list.append(self._sprite)
        self._active = False
        self._timer = 0.0
        self._hit_switches = set()

    @property
    def is_active(self) -> bool:
        return self._active

    @property
    def icon_texture(self) -> arcade.Texture:
        return TEXTURE_ICON_SWORD

    def use(self, x: float, y: float, direction: Direction) -> None:
        if self._active:
            return
        self._sprite.animation = SWORD_ANIMATIONS[direction]
        self._sprite.center_x = x
        self._sprite.center_y = y
        self._timer = 0.0
        self._active = True
        self._hit_switches.clear()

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
        if not self._active:
            return [], []

        self._timer += delta_time
        self._sprite.update_animation(delta_time)
        # Fix bug: doesn't update the hitbox when the animation frame changes, so we rebuild it from the current texture's points.
        self._sprite.hit_box = arcade.hitbox.RotatableHitBox(
            self._sprite.texture.hit_box_points,
            position=self._sprite.position,
            scale=(self._sprite.scale_x, self._sprite.scale_y),
        )

        if self._timer >= SWORD_TOTAL_DURATION:
            self._active = False
            return [], []

        killed: set[Enemy] = set()
        collected: list[Crystal] = []

        for s in enemies:
            if arcade.check_for_collision(self._sprite, s):
                killed.add(s)

        for c in crystals:
            if not c.collected and arcade.check_for_collision(self._sprite, c):
                c.collect()
                collected.append(c)

        for switch in switches:
            if arcade.check_for_collision(self._sprite, switch):
                if switch.id not in self._hit_switches:
                    switch.toggle_state()
                    self._hit_switches.add(switch.id)
            else:
                self._hit_switches.discard(switch.id)

        return list(killed), collected

    def draw(self) -> None:
        if self._active:
            self._sprite_list.draw()
            # self._sprite_list.draw_hit_boxes()
