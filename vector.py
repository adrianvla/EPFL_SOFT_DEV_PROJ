from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterator, cast


@dataclass(frozen=True, slots=True)
class Vec2:
    x: float
    y: float

    def __add__(self, other: Vec2) -> Vec2:
        return Vec2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Vec2) -> Vec2:
        return Vec2(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar: float) -> Vec2:
        return Vec2(self.x * scalar, self.y * scalar)

    def __rmul__(self, scalar: float) -> Vec2:
        return self.__mul__(scalar)

    def __neg__(self) -> Vec2:
        return Vec2(-self.x, -self.y)

    def length(self) -> float:
        return math.hypot(self.x, self.y)

    def normalize(self) -> Vec2:
        mag = self.length()
        if mag == 0:
            return Vec2(0.0, 0.0)
        return Vec2(self.x / mag, self.y / mag)

    def __iter__(self) -> Iterator[float]:
        yield self.x
        yield self.y

    def __getitem__(self, index: int) -> float:
        if index == 0:
            return self.x
        if index == 1:
            return self.y
        raise IndexError("Vec2 index out of range")

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Vec2):
            return self.x == other.x and self.y == other.y
        if isinstance(other, tuple) and len(other) == 2:
            return self.x == other[0] and self.y == other[1]
        return NotImplemented

    def __hash__(self) -> int:
        return hash((self.x, self.y))

    def to_tuple(self) -> tuple[float, float]:
        return (self.x, self.y)


@dataclass(frozen=True, slots=True)
class Vec2i:
    x: int
    y: int

    def __add__(self, other: Vec2i) -> Vec2i:
        return Vec2i(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Vec2i) -> Vec2i:
        return Vec2i(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar: int) -> Vec2i:
        return Vec2i(self.x * scalar, self.y * scalar)

    def __rmul__(self, scalar: int) -> Vec2i:
        return self.__mul__(scalar)

    def __neg__(self) -> Vec2i:
        return Vec2i(-self.x, -self.y)

    def __iter__(self) -> Iterator[int]:
        yield self.x
        yield self.y

    def __getitem__(self, index: int) -> int:
        if index == 0:
            return self.x
        if index == 1:
            return self.y
        raise IndexError("Vec2i index out of range")

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Vec2i):
            return self.x == other.x and self.y == other.y
        if isinstance(other, tuple) and len(other) == 2:
            ox, oy = other
            return self.x == ox and self.y == oy
        return NotImplemented

    def __hash__(self) -> int:
        return hash((self.x, self.y))

    def __lt__(self, other: object) -> bool:
        if isinstance(other, Vec2i):
            return (self.x, self.y) < (other.x, other.y)
        if isinstance(other, tuple) and len(other) == 2:
            return (self.x, self.y) < cast(tuple[int, int], other)
        return NotImplemented

    def to_tuple(self) -> tuple[int, int]:
        return (self.x, self.y)
