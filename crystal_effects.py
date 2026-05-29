from abc import ABC, abstractmethod
from typing import TYPE_CHECKING
import random

import arcade

from crystal import CrystalColor
from utils import grid_to_pixels

from constants import SLOW_DOWN_TIME, TILE_SIZE

if TYPE_CHECKING:
    from gameview import GameView


class CrystalEffect(ABC):
    """Base class for crystal effects."""

    @abstractmethod
    def activate(self, game_view: "GameView", crystal_x: float, crystal_y: float) -> None:
        """Trigger the effect. Subclasses implement their specific behavior."""
        pass

    def update(self, delta_time: float) -> None:
        """Update the effect state. Subclasses override if they have stateful behavior."""
        pass

    def draw(self) -> None:
        """Draw the effect. Subclasses override if they have visual representation."""
        pass

    def get_enemy_speed_multiplier(self) -> float:
        """Return the enemy speed multiplier. Defaults to 1.0 (no effect)."""
        return 1.0

    @property
    def timer(self) -> float:
        """Return the remaining effect timer. Defaults to 0.0."""
        return 0.0


class YellowCrystalEffect(CrystalEffect):
    """Slowdown effect: 25% speed for 10 seconds"""
    
    def __init__(self) -> None:
        self._enemy_slowdown_multiplier = 1.0
        self._enemy_slowdown_duration = 0.0
    
    def update(self, delta_time: float) -> None:
        if self._enemy_slowdown_duration > 0:
            self._enemy_slowdown_duration -= delta_time
            if self._enemy_slowdown_duration <= 0:
                self._enemy_slowdown_duration = 0
                self._enemy_slowdown_multiplier = 1.0
    
    def get_enemy_speed_multiplier(self) -> float:
        return self._enemy_slowdown_multiplier

    @property
    def timer(self) -> float:
        return self._enemy_slowdown_duration

    def activate(self, game_view: "GameView", crystal_x: float, crystal_y: float) -> None:
        self._enemy_slowdown_duration = SLOW_DOWN_TIME
        self._enemy_slowdown_multiplier = 0.25


class RedCrystalEffect(CrystalEffect):
    """Ghost mode: the player becomes a phantom for 10 seconds"""

    def activate(self, game_view: "GameView", crystal_x: float, crystal_y: float) -> None:
        game_view.player.activate_ghost_mode(duration=10.0)


class GreenCrystalEffect(CrystalEffect):
    """Kill enemies within a radius."""
    
    def __init__(self) -> None:
        self.center_x = 0.0
        self.center_y = 0.0
        self.radius = 0.0
        self.duration = 0.0
    
    def update(self, delta_time: float) -> None:
        self.duration -= delta_time
    
    def is_active(self) -> bool:
        return self.duration > 0
    
    def draw(self) -> None:
        if self.is_active():
            arcade.draw_circle_outline(self.center_x, self.center_y, self.radius, arcade.color.GREEN, 2)

    def activate(self, game_view: "GameView", crystal_x: float, crystal_y: float) -> None:
        from constants import GREEN_CRYSTAL_KILL_RADIUS
        
        enemies_to_kill = []
        for enemy in game_view.enemies:
            ex, ey = enemy.position
            distance = ((ex - crystal_x) ** 2 + (ey - crystal_y) ** 2) ** 0.5
            if distance <= GREEN_CRYSTAL_KILL_RADIUS:
                enemies_to_kill.append(enemy)

        for enemy in enemies_to_kill:
            game_view._remove_enemy(enemy)

        self.center_x = crystal_x
        self.center_y = crystal_y
        self.radius = GREEN_CRYSTAL_KILL_RADIUS
        self.duration = 0.5


class BlueCrystalEffect(CrystalEffect):
    """Teleports the player to a random explored chunk."""

    def activate(self, game_view: "GameView", crystal_x: float, crystal_y: float) -> None:
        from cell_types import GridCell
        from constants import CHUNK_SIZE

        if game_view.chunked_map_manager is None:
            return

        explored = list(game_view.chunked_map_manager.explored_chunks)
        if not explored:
            return

        random.shuffle(explored)
        for chunk_coord in explored:
            chunk = game_view.chunked_map_manager.get(chunk_coord.x, chunk_coord.y)
            if chunk is None:
                continue
            grass_cells = [] # we don't want to tp the player into a wall. If the player gets teleported to an enemy by chance it's the player's fault
            for local_y in range(CHUNK_SIZE):
                for local_x in range(CHUNK_SIZE):
                    if chunk.get(local_x, local_y) == GridCell.GRASS:
                        abs_x, abs_y = chunk.local_to_global(local_x, local_y)
                        grass_cells.append((abs_x, abs_y))
            if grass_cells:
                x, y = random.choice(grass_cells)
                game_view.player.sprite.center_x = grid_to_pixels(x)
                game_view.player.sprite.center_y = grid_to_pixels(y)
                game_view.chunked_map_manager.force_update((game_view.player.sprite.center_x, game_view.player.sprite.center_y))
                return


# Map colors to their effects
CRYSTAL_EFFECTS = {
    CrystalColor.YELLOW: YellowCrystalEffect(),
    CrystalColor.RED: RedCrystalEffect(),
    CrystalColor.GREEN: GreenCrystalEffect(),
    CrystalColor.BLUE: BlueCrystalEffect(),
}


def create_crystal_effects() -> dict[CrystalColor, CrystalEffect]:
    return {
        CrystalColor.YELLOW: YellowCrystalEffect(),
        CrystalColor.RED: RedCrystalEffect(),
        CrystalColor.GREEN: GreenCrystalEffect(),
        CrystalColor.BLUE: BlueCrystalEffect(),
    }
