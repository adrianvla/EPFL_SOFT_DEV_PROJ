import arcade
from typing import Final

class Component:
    # name: Final[str] = "base_component" # each class should have a name
    entity: object  # back-reference to the owning Entity, set by Entity.add_component
    def __init__(self) -> None:
        self.entity = None
    def update(self, dt: float):
        pass
    def render(self, x:int, y:int):
        pass

class PositionComponent(Component):
    x: int # Position of the entity
    y: int
    name: Final[str] = "pos"
    def __init__(self, x, y) -> None:
        super().__init__()
        self.x = x
        self.y = y

class SpriteListComponent(Component):
    name: Final[str] = "spriteList"
    spriteList: arcade.SpriteList = arcade.SpriteList(use_spatial_hash=True) # we ain't gonna use a simple list because CPU<->GPU bottleneck issues, we don't want a lot of draw calls for one single thing.
    def __init__(self, spritelist:arcade.SpriteList) -> None:
        super().__init__()
        self.spriteList = spritelist
    def render(self, x:int, y:int):
        self.spriteList.draw()
    def append(self, sprite: arcade.Sprite):
        self.spriteList.append(sprite)

class SpriteComponent(Component):
    sprite: arcade.Sprite
    name: Final[str] = "sprite"
    def __init__(self, sprite: arcade.Sprite) -> None:
        super().__init__()
        self.sprite = sprite
    def render(self, x:int, y:int):
        self.sprite.position = (x, y)
        arcade.draw_sprite(self.sprite)
