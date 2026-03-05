from __future__ import annotations
from typing import Final

from src.ECS.component import Component, PositionComponent


class MovementComponent(Component):
    name: Final[str] = "movement"
    change_x: float
    change_y: float

    def __init__(self) -> None:
        super().__init__()
        self.change_x = 0.0
        self.change_y = 0.0

    def update(self, dt: float) -> None:
        if self.entity is None:
            return
        pos = self.entity.get_component('pos', PositionComponent)
        if pos is None:
            return
        pos.x += self.change_x
        pos.y += self.change_y