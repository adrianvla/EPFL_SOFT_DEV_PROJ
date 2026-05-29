import arcade

from constants import CHUNK_SIZE, TILE_SIZE

def grid_to_pixels(i: int) -> int:
    return i * TILE_SIZE + (TILE_SIZE // 2)

def sign(x: float) -> float:
    return -1 if x < 0 else 1

def world_to_chunk_coord(px: float, py: float) -> tuple[int, int]:
    return int(px // (CHUNK_SIZE * TILE_SIZE)), int(py // (CHUNK_SIZE * TILE_SIZE))

def rebuild_hitbox(sprite: arcade.Sprite, points: list[tuple[float, float]] | None = None) -> None:
    sprite.hit_box = arcade.hitbox.RotatableHitBox(
        points if points is not None else sprite.texture.hit_box_points,
        position=sprite.position,
        scale=(sprite.scale_x, sprite.scale_y),
    )