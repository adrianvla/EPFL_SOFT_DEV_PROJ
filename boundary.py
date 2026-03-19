import math
from abc import ABC, abstractmethod


class Boundary(ABC):
    """Abstract base class for a spatial boundary."""

    @abstractmethod
    def contains(self, x: float, y: float) -> bool:
        """Return True if the point (x, y) is inside this boundary."""


class CircleBoundary(Boundary):
    """A circular boundary defined by a center and radius."""

    def __init__(self, center_x: float, center_y: float, radius: float) -> None:
        self._center_x = center_x
        self._center_y = center_y
        self._radius = radius

    @property
    def center_x(self) -> float:
        return self._center_x

    @property
    def center_y(self) -> float:
        return self._center_y

    @property
    def radius(self) -> float:
        return self._radius

    def contains(self, x: float, y: float) -> bool:
        dx = x - self._center_x
        dy = y - self._center_y
        return math.sqrt(dx * dx + dy * dy) <= self._radius
