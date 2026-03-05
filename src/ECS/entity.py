from __future__ import annotations

from typing import TypeVar

from ..ECS.component import *

_T = TypeVar("_T", bound=Component)

class Entity:
    components: list[Component]
    name: str
    renderSubscribers: list[Component]
    updateSubscribers: list[Component]
    def __init__(self, name:str, components: list[Component]) -> None:
        self.components = []
        self.renderSubscribers = []
        self.updateSubscribers = []
        self.name = name
        for comp in components:
            self.add_component(comp)

    def add_component(self, comp: Component) -> None:
        self.components.append(comp)
        comp.entity = self
        setattr(self, comp.name, comp)
        """
        Small explanation on how setattr works:
        Suppose we have a component that has name="pos". Then setattr(self, comp.name, comp) is equivalent to setattr(self, "pos", comp),
         which is equivalent to self.pos = comp.
          This allows us to access the component directly as an attribute of the entity, e.g. entity.pos instead of having to search through the components list.
        
        This applies to all other components as well, and that's why we have a name property in the Component class.
        """
        if comp.render != Component.render:
            self.renderSubscribers.append(comp)
        if comp.update != Component.update:
            self.updateSubscribers.append(comp)

    def get_component(self, name: str, cls: type[_T]) -> _T | None:
        """Return the component with the given name and type, or None if not found."""
        comp = getattr(self, name, None)
        if isinstance(comp, cls):
            return comp
        return None

    def update(self, dt: float) -> None:
        for component in self.updateSubscribers:
            component.update(dt)

    def render(self) -> None:
        pos = self.get_component('pos', PositionComponent)
        x = pos.x if pos else 0
        y = pos.y if pos else 0
        for component in self.renderSubscribers:
            component.render(x, y)