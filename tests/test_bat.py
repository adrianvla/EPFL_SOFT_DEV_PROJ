"""Tests for the Bat enemy: initialisation, movement, boundary enforcement, and steering."""

import math
import random
from unittest.mock import MagicMock

import arcade
import pytest

from bat import Bat
from boundary import CircleBoundary
from constants import BAT_BOUNDARY_RADIUS, BAT_SPEED
from utils import grid_to_pixels


# ── RNG helpers ──────────────────────────────────────────────────────


def _no_steer_rng() -> random.Random:
    """RNG whose random() always returns a value above the direction-change threshold."""
    rng: random.Random = MagicMock(spec=random.Random)
    rng.random.return_value = 1.0
    return rng


def _always_steer_rng(delta: float) -> random.Random:
    """RNG that always triggers a direction change by a fixed delta angle."""
    rng: random.Random = MagicMock(spec=random.Random)
    rng.random.return_value = 0.0  # 0.0 < BAT_CHANGE_DIRECTION_PROBABILITY
    rng.gauss.return_value = delta
    return rng


# ── Initialisation ───────────────────────────────────────────────────


class TestBatInitialization:
    def test_spawns_at_correct_pixel_position(self, window: arcade.Window) -> None:
        bat = Bat(3, 4, scale=1.0, rng=_no_steer_rng())
        assert bat.center_x == pytest.approx(grid_to_pixels(3))
        assert bat.center_y == pytest.approx(grid_to_pixels(4))

    def test_boundary_is_circle_centered_on_spawn(self, window: arcade.Window) -> None:
        bat = Bat(3, 4, scale=1.0, rng=_no_steer_rng())
        assert isinstance(bat.boundary, CircleBoundary)
        assert bat.boundary.center_x == pytest.approx(grid_to_pixels(3))
        assert bat.boundary.center_y == pytest.approx(grid_to_pixels(4))

    def test_boundary_has_correct_radius(self, window: arcade.Window) -> None:
        bat = Bat(3, 4, scale=1.0, rng=_no_steer_rng())
        assert isinstance(bat.boundary, CircleBoundary)
        assert bat.boundary.radius == pytest.approx(BAT_BOUNDARY_RADIUS)

    def test_initial_direction_is_east(self, window: arcade.Window) -> None:
        bat = Bat(5, 5, scale=1.0, rng=_no_steer_rng())
        assert bat.direction.angle == pytest.approx(0.0)


# ── Movement ─────────────────────────────────────────────────────────


class TestBatMovement:
    def test_moves_bat_speed_east_per_frame(self, window: arcade.Window) -> None:
        # Without steering or bounce the bat advances BAT_SPEED pixels east.
        bat = Bat(5, 5, scale=1.0, rng=_no_steer_rng())
        x0, y0 = float(bat.center_x), float(bat.center_y)

        bat.on_update(1 / 60)

        assert bat.center_x == pytest.approx(x0 + BAT_SPEED)
        assert bat.center_y == pytest.approx(y0)

    def test_stays_within_boundary_over_many_frames(
        self, window: arcade.Window
    ) -> None:
        # Regardless of random steering, the bat must never leave its flight zone.
        bat = Bat(5, 5, scale=1.0, rng=random.Random(42))
        cx = float(grid_to_pixels(5))
        cy = float(grid_to_pixels(5))

        for _ in range(300):
            bat.on_update(1 / 60)
            dist = math.hypot(bat.center_x - cx, bat.center_y - cy)
            assert dist <= BAT_BOUNDARY_RADIUS


# ── Boundary bounce ───────────────────────────────────────────────────


class TestBatBounce:
    def test_reverses_direction_when_next_step_exits_boundary(
        self, window: arcade.Window
    ) -> None:
        # Place bat one pixel inside the eastern edge so the next step exits.
        bat = Bat(5, 5, scale=1.0, rng=_no_steer_rng())
        cx = float(grid_to_pixels(5))
        cy = float(grid_to_pixels(5))
        bat.center_x = cx + BAT_BOUNDARY_RADIUS - 1
        bat.center_y = cy

        bat.on_update(1 / 60)

        # Bounced: now heading west (angle ≈ π)
        assert bat.direction.angle == pytest.approx(math.pi)

    def test_position_stays_inside_after_bounce(self, window: arcade.Window) -> None:
        bat = Bat(5, 5, scale=1.0, rng=_no_steer_rng())
        cx = float(grid_to_pixels(5))
        cy = float(grid_to_pixels(5))
        bat.center_x = cx + BAT_BOUNDARY_RADIUS - 1
        bat.center_y = cy

        bat.on_update(1 / 60)

        dist = math.hypot(bat.center_x - cx, bat.center_y - cy)
        assert dist <= BAT_BOUNDARY_RADIUS


# ── Steering ─────────────────────────────────────────────────────────


class TestBatSteering:
    def test_direction_changes_when_rng_fires(self, window: arcade.Window) -> None:
        # When rng.random() < threshold, direction is nudged by the Gaussian sample.
        delta = math.pi / 12.0
        bat = Bat(5, 5, scale=1.0, rng=_always_steer_rng(delta))
        initial_angle = bat.direction.angle

        bat.on_update(1 / 60)

        assert bat.direction.angle == pytest.approx(initial_angle + delta)

    def test_direction_unchanged_when_rng_does_not_fire(
        self, window: arcade.Window
    ) -> None:
        bat = Bat(5, 5, scale=1.0, rng=_no_steer_rng())
        initial_angle = bat.direction.angle

        bat.on_update(1 / 60)

        assert bat.direction.angle == pytest.approx(initial_angle)
