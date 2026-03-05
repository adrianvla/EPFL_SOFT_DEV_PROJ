from __future__ import annotations

import arcade
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from .entity import Entity

class Component:
    name: str = "base_component"
    entity: Entity | None  # back-reference to the owning Entity, set by Entity.add_component
    def __init__(self) -> None:
        self.entity = None
    def update(self, dt: float) -> None:
        pass
    def render(self, x: int, y: int) -> None:
        pass

class PositionComponent(Component):
    x: int # Position of the entity
    y: int
    name: Final[str] = "pos"
    def __init__(self, x:int, y:int) -> None:
        super().__init__()
        self.x = x
        self.y = y

class SpriteListComponent(Component):
    name: Final[str] = "spriteList"
    spriteList: arcade.SpriteList = arcade.SpriteList(use_spatial_hash=True) # we ain't gonna use a simple list because CPU<->GPU bottleneck issues, we don't want a lot of draw calls for one single thing.
    def __init__(self, spritelist:arcade.SpriteList) -> None:
        super().__init__()
        self.spriteList = spritelist
    def update(self, dt: float) -> None:
        self.spriteList.update_animation(dt)
    def render(self, x: int, y: int) -> None:
        self.spriteList.draw()
    def append(self, sprite: arcade.Sprite) -> None:
        self.spriteList.append(sprite)

class SpriteComponent(Component):
    sprite: arcade.Sprite
    name: Final[str] = "sprite"
    def __init__(self, sprite: arcade.Sprite) -> None:
        super().__init__()
        self.sprite = sprite
        self._sprite_list = arcade.SpriteList()
        self._sprite_list.append(sprite)
    def render(self, x: int, y: int) -> None:
        self.sprite.position = (x, y)
        self._sprite_list.draw()

class AnimatedSpriteComponent(Component):
    sprite: arcade.TextureAnimationSprite
    name: Final[str] = "sprite"
    def __init__(self, animation: arcade.TextureAnimation, scale: float = 1.0) -> None:
        super().__init__()
        self.sprite = arcade.TextureAnimationSprite(animation=animation, scale=scale)
        self._sprite_list = arcade.SpriteList()
        self._sprite_list.append(self.sprite)
    def update(self, dt: float) -> None:
        self.sprite.update_animation(dt)
    def render(self, x: int, y: int) -> None:
        self.sprite.position = (x, y)
        self._sprite_list.draw()
