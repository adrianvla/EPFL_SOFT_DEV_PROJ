import arcade

from constants import SPINNER_SPEED
from map import Map, compute_spinner_limits
from textures import ANIMATION_SPINNER
from utils import grid_to_pixels


class Spinner(arcade.TextureAnimationSprite):
    """An enemy that bounces back and forth along one axis."""

    def __init__(
        self, x: int, y: int, horizontal: bool, game_map: Map, scale: float
    ) -> None:
        super().__init__(animation=ANIMATION_SPINNER, scale=scale)
        self.position = (grid_to_pixels(x), grid_to_pixels(y))

        self._sprite_list: arcade.SpriteList = arcade.SpriteList()
        self._sprite_list.append(self)

        lo, hi = compute_spinner_limits(game_map, x, y, horizontal)

        self.boundary_left = 0.0
        self.boundary_right = 0.0
        self.boundary_bottom = 0.0
        self.boundary_top = 0.0

        if horizontal:
            self.change_x = +SPINNER_SPEED
            self.boundary_left = float(grid_to_pixels(lo))
            self.boundary_right = float(grid_to_pixels(hi))
        else:
            self.change_y = +SPINNER_SPEED
            self.boundary_bottom = float(grid_to_pixels(lo))
            self.boundary_top = float(grid_to_pixels(hi))

    def on_update(self, delta_time: float = 1 / 60) -> None:
        self.update_animation(delta_time)

        self.center_x += self.change_x
        self.center_y += self.change_y

        br = float(self.boundary_right or 0) # if we don't float this, typecheck.sh will start shrieking about it
        bl = float(self.boundary_left or 0)
        bt = float(self.boundary_top or 0)
        bb = float(self.boundary_bottom or 0)

        if self.change_x > 0 and self.center_x >= br:
            self.center_x = br
            self.change_x = -self.change_x
        elif self.change_x < 0 and self.center_x <= bl:
            self.center_x = bl
            self.change_x = -self.change_x

        if self.change_y > 0 and self.center_y >= bt:
            self.center_y = bt
            self.change_y = -self.change_y
        elif self.change_y < 0 and self.center_y <= bb:
            self.center_y = bb
            self.change_y = -self.change_y

    def draw(self) -> None:
        self._sprite_list.draw()
