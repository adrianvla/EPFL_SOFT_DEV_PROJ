from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Generic, Iterator, Self, TypeVar, cast

T = TypeVar("T", int, float)


@dataclass(frozen=True, slots=True)
class VecBase(Generic[T]):
    x: T
    y: T

    def __add__(self, other: Self) -> Self:
        return type(self)(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Self) -> Self:
        return type(self)(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar: T) -> Self:
        return type(self)(self.x * scalar, self.y * scalar)

    def __rmul__(self, scalar: T) -> Self:
        return self.__mul__(scalar)

    def __neg__(self) -> Self:
        return type(self)(-self.x, -self.y)

    def __iter__(self) -> Iterator[T]:
        yield self.x
        yield self.y

    def __getitem__(self, index: int) -> T:
        if index == 0:
            return self.x
        if index == 1:
            return self.y
        raise IndexError("Vec2 index out of range")

    def __eq__(self, other: object) -> bool:
        if isinstance(other, VecBase) and type(other) is type(self):
            return self.x == other.x and self.y == other.y
        if isinstance(other, tuple) and len(other) == 2:
            return self.x == other[0] and self.y == other[1]
        return NotImplemented

    def __hash__(self) -> int:
        return hash((self.x, self.y))

    def to_tuple(self) -> tuple[T, T]:
        return (self.x, self.y)


class Vec2(VecBase[float]):
    def length(self) -> float:
        return math.hypot(self.x, self.y)

    def normalize(self) -> Vec2:
        mag = self.length()
        if mag == 0:
            return Vec2(0.0, 0.0)
        return Vec2(self.x / mag, self.y / mag)


class Vec2i(VecBase[int]):
    def __lt__(self, other: object) -> bool:
        if isinstance(other, Vec2i):
            return (self.x, self.y) < (other.x, other.y)
        if isinstance(other, tuple) and len(other) == 2:
            return (self.x, self.y) < cast(tuple[int, int], other)
        return NotImplemented
