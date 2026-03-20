from abc import ABC, abstractmethod
from enum import Enum

import arcade

from crystal import Crystal
from direction import Direction
from enemy import Enemy


class ActiveWeapon(Enum):
    """The weapon the player is wielding."""

    BOOMERANG = 0 # index ; used to know which weapon is being used.
    SWORD = 1


class Weapon(ABC):
    """Abstract base class for all player weapons.

    We used this to make weapons actually implement those methods.
    We could have just used a normal class with predefined methods and then in the function just raise a NotImplementedError, but where's the fun in that?
    Let's use python's features!
    """

    @abstractmethod
    def use(self, x: float, y: float, direction: Direction) -> None:
        """Activate the weapon from position (x, y) in the given direction."""

    @abstractmethod
    def tick(
        self,
        delta_time: float,
        player_x: float,
        player_y: float,
        walls: arcade.SpriteList,
        enemies: list[Enemy],
        crystals: list[Crystal],
    ) -> tuple[list[Enemy], list[Crystal]]:
        """Update the weapon state. Return (killed enemies, collected crystals)."""

    @abstractmethod
    def draw(self) -> None:
        """Draw the weapon"""

    @property
    @abstractmethod
    def is_active(self) -> bool:
        """Whether the weapon is currently in use (something happening like animation playing, projectile in flight, etc.)."""

    @property
    @abstractmethod
    def icon_texture(self) -> arcade.Texture:
        """Texture to display in the HUD for this weapon."""


class Loadout:
    """Manages the player's weapons and cycling between them."""

    active_weapon: ActiveWeapon
    weapons: list[Weapon]

    def __init__(self, weapons: list[Weapon]) -> None:
        self.active_weapon = ActiveWeapon.BOOMERANG
        self.weapons = weapons

    @property
    def weapon(self) -> Weapon:
        return self.weapons[self.active_weapon.value]

    @property
    def any_active(self) -> bool:
        """Is a weapon in use currently?"""
        return any(w.is_active for w in self.weapons)

    def cycle(self) -> None:
        """Switch to the next weapon. Blocked while any weapon is active."""
        if self.any_active:
            return
        members = list(ActiveWeapon)
        idx = members.index(self.active_weapon)
        self.active_weapon = members[(idx + 1) % len(members)]

    def use(self, x: float, y: float, direction: Direction) -> None:
        """Use the active weapon, blocked if it's active"""
        if self.weapon.is_active:
            return
        self.weapon.use(x, y, direction)

    def tick(
        self,
        delta_time: float,
        player_x: float,
        player_y: float,
        walls: arcade.SpriteList,
        enemies: list[Enemy],
        crystals: list[Crystal],
    ) -> tuple[list[Enemy], list[Crystal]]:
        """Tick the active weapon and return (killed enemies, collected crystals)."""
        return self.weapon.tick(
            delta_time, player_x, player_y, walls, enemies, crystals
        )

    def draw(self) -> None:
        self.weapon.draw()
