from constants import TILE_SIZE

def grid_to_pixels(i: int) -> int:
    return i * TILE_SIZE + (TILE_SIZE // 2)

def sign(x: float) -> float:
    return -1 if x < 0 else 1