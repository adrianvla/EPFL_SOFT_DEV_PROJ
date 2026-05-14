import math
from abc import ABC, abstractmethod


class Boundary(ABC):
    """Abstract base class for a spatial boundary."""

    @abstractmethod
    def contains(self, x: float, y: float) -> bool:
        """Return True if the point (x, y) is inside this boundary."""

    @abstractmethod
    def clamp(self, x: float, y: float) -> tuple[float, float]:
        """Return the nearest point to (x, y) that lies inside this boundary."""

    @abstractmethod
    def recenter(self, x: float, y: float) -> None:
        """Recenter the boundary on (x, y) without changing its size."""

    @abstractmethod
    def AABB(self) -> tuple[float, float, float, float]:
        ...


class RectangularBoundary(Boundary):
    """An axis-aligned rectangular boundary defined by left/right/bottom/top edges."""

    def __init__(self, left: float, right: float, bottom: float, top: float) -> None:
        self._left = left
        self._right = right
        self._bottom = bottom
        self._top = top

    @property
    def left(self) -> float:
        return self._left

    @property
    def right(self) -> float:
        return self._right

    @property
    def bottom(self) -> float:
        return self._bottom

    @property
    def top(self) -> float:
        return self._top

    def contains(self, x: float, y: float) -> bool:
        return self._left <= x <= self._right and self._bottom <= y <= self._top

    def clamp(self, x: float, y: float) -> tuple[float, float]:
        """Return (x, y) clamped to the boundary edges."""
        return (
            max(self._left, min(x, self._right)),
            max(self._bottom, min(y, self._top)),
        )

    def recenter(self, x: float, y: float) -> None:
        half_w = (self._right - self._left) / 2
        half_h = (self._top - self._bottom) / 2
        self._left = x - half_w
        self._right = x + half_w
        self._bottom = y - half_h
        self._top = y + half_h

    def AABB(self) -> tuple[float, float, float, float]:
        return (self._left, self._right, self._bottom, self._top)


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

    def clamp(self, x: float, y: float) -> tuple[float, float]:
        dx = x - self._center_x
        dy = y - self._center_y
        dist = math.sqrt(dx * dx + dy * dy)
        if dist == 0.0:
            return (self._center_x + self._radius, self._center_y)
        scale = self._radius / dist
        return (self._center_x + dx * scale, self._center_y + dy * scale)

    def recenter(self, x: float, y: float) -> None:
        self._center_x = x
        self._center_y = y

    def AABB(self) -> tuple[float, float, float, float]:
        return (
            self._center_x - self._radius,
            self._center_x + self._radius,
            self._center_y - self._radius,
            self._center_y + self._radius,
        )
