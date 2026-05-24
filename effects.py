"""Game effects system for managing temporary status effects."""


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
