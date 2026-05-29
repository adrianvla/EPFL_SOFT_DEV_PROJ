from abc import ABC, abstractmethod

import arcade

from crystal import Crystal
from direction import Direction
from enemy import Enemy
from switch_gate_system import Switch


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
        switches: list[Switch],
    ) -> tuple[list[Enemy], list[Crystal]]:
        """Update the weapon state. Return (killed enemies, collected crystals)."""

    @property
    @abstractmethod
    def _sprite(self) -> arcade.TextureAnimationSprite:
        """The weapon's sprite, for collision and drawing."""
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

    active_weapon: type[
        Weapon
    ]  # to switch between weapons, like the class itself (type[Something] is the class).

    def __init__(self, weapons: list[Weapon]) -> None:
        self._weapons: dict[type[Weapon], Weapon] = {type(w): w for w in weapons}
        self._weapon_order: list[type[Weapon]] = [type(w) for w in weapons]
        self.active_weapon: type[Weapon] = self._weapon_order[0]

    @property
    def weapons(self) -> dict[type[Weapon], Weapon]:
        return self._weapons

    @property
    def weapon(self) -> Weapon:
        return self._weapons[self.active_weapon]

    @property
    def any_active(self) -> bool:
        """Is a weapon in use currently?"""
        return any(w.is_active for w in self._weapons.values())

    @property
    def is_sword_active(self) -> bool:
        from sword import Sword

        return self._weapons[Sword].is_active if Sword in self._weapons else False

    def cycle(self) -> None:
        """Switch to the next weapon. Blocked while any weapon is active."""
        if self.any_active:
            return
        idx = self._weapon_order.index(self.active_weapon)
        self.active_weapon = self._weapon_order[(idx + 1) % len(self._weapon_order)]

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
        switches: list[Switch],
    ) -> tuple[list[Enemy], list[Crystal]]:
        """Tick the active weapon and return (killed enemies, collected crystals)."""
        return self.weapon.tick(
            delta_time, player_x, player_y, walls, enemies, crystals, switches
        )

    def draw(self) -> None:
        self.weapon.draw()
