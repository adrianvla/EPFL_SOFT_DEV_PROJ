import pytest
import arcade
from collections.abc import Iterator


@pytest.fixture(scope="session")
def window() -> Iterator[arcade.Window]:
    """
    Provide a single shared arcade.Window for the entire test session.

    Arcade only supports one Window at a time, and it cannot be destroyed
    and recreated. This fixture creates one invisible window that is
    shared across all tests.
    """
    window = arcade.Window(800, 600, "Test", visible=False, antialiasing=False)
    window.set_vsync(False)
    yield window
    window.close()
