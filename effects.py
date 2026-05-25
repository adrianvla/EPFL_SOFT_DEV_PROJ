"""Game effects system for managing temporary status effects."""

import arcade


class EffectsManager:
    """Manages temporary effects on ennemies due to crystals"""
    
    _enemy_slowdown_multiplier: float
    _enemy_slowdown_duration: float
    
    def __init__(self) -> None:
        """Initialize the effects manager."""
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
    
    def apply_slowdown_effect(self, duration: float, multiplier: float) -> None:
        """Apply a slowdown effect to all enemies.
        """
        self._enemy_slowdown_duration = duration
        self._enemy_slowdown_multiplier = multiplier

class CircleMarker:
    """Draws a circle around the player"""
    
    def __init__(self, center_x: float, center_y: float, radius: float, duration: float) -> None:
        self.center_x = center_x
        self.center_y = center_y
        self.radius = radius
        self.duration = duration
    
    def update(self, delta_time: float) -> None:
        self.duration -= delta_time
    
    def is_lazer_on(self) -> bool:
        return self.duration > 0
    
    def draw(self) -> None:
        arcade.draw_circle_outline(self.center_x, self.center_y, self.radius, arcade.color.YELLOW, 2)
