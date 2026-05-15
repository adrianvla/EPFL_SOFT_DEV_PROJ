import arcade

from textures import ANIMATION_CRYSTAL, SOUND_CRYSTAL_COLLECT
from utils import grid_to_pixels


class Crystal(arcade.TextureAnimationSprite):
    """A collectible crystal item."""

    def __init__(self, x: int, y: int, scale: float) -> None:
        super().__init__(animation=ANIMATION_CRYSTAL, scale=scale)
        self.position = (grid_to_pixels(x), grid_to_pixels(y))

        self._sprite_list: arcade.SpriteList = arcade.SpriteList()
        self._sprite_list.append(self)
        self.collected = False

    def on_update(self, delta_time: float = 1 / 60) -> None:
        if self.collected:
            return
        self.update_animation(delta_time)
        self.hit_box = arcade.hitbox.RotatableHitBox(
            self.texture.hit_box_points,
            position=self.position,
            scale=(self.scale_x, self.scale_y),
        )

    def collect(self) -> None:
        """Mark the crystal as collected and play the collection sound."""
        self.collected = True
        arcade.play_sound(SOUND_CRYSTAL_COLLECT)

    def draw(self) -> None:
        if not self.collected:
            self._sprite_list.draw()
