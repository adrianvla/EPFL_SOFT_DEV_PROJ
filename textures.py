from typing import Final
import arcade
from arcade.hitbox import HitBoxAlgorithm

ORIG_TILE_SIZE = (16, 16)


# Loads a texture grid from a spritesheet.
# file: path to the spritesheet
# columns/rows: grid dimensions
# tile_size: size in px of one element (default 16x16)
# hit_box_algorithm: optional hit box algorithm override
# Returns a flat list of textures where (x,y) is at index (y * columns) + x
def _load_grid(
    file: str,
    columns: int,
    rows: int,
    tile_size: tuple[int, int] = ORIG_TILE_SIZE,
    hit_box_algorithm: HitBoxAlgorithm | None = None,
) -> list[arcade.Texture]:
    spritesheet = arcade.load_spritesheet(file)
    return spritesheet.get_texture_grid(
        tile_size, columns, columns * rows, hit_box_algorithm=hit_box_algorithm
    )


_overworld_grid = _load_grid(
    "assets/Top_Down_Adventure_Pack_v.1.0/Overworld_Tileset.png", 18, 13
)

_dungeon_grid = _load_grid(
    "assets/Top_Down_Adventure_Pack_v.1.0/Dungeon_Tileset.png", 13, 12
)

TEXTURE_GRASS: Final[arcade.Texture] = _overworld_grid[18 * 1 + 6]
TEXTURE_BUSH: Final[arcade.Texture] = _overworld_grid[18 * 3 + 5]
TEXTURE_HOLE: Final[arcade.Texture] = _overworld_grid[18 * 4 + 8]
TEXTURE_GATE_OPEN: Final[arcade.Texture] = _dungeon_grid[13 * 8 + 4]
TEXTURE_GATE_CLOSED_TOP: Final[arcade.Texture] = _dungeon_grid[13 * 8 + 6]
TEXTURE_GATE_CLOSED: Final[arcade.Texture] = _dungeon_grid[13 * 8 + 7]
TEXTURE_SWITCH_OFF: Final[arcade.Texture] = arcade.load_texture(
    ":resources:images/tiles/leverLeft.png"
)
TEXTURE_SWITCH_ON: Final[arcade.Texture] = arcade.load_texture(
    ":resources:images/tiles/leverRight.png"
)


# Loads an animation strip from a line-oriented spritesheet.
# file: path to the spritesheet
# frame_count: number of frames (sub-images) in the animation
# frame_duration: duration of each frame in ms (default 100)
# tile_size: size in px of one frame (default 16x16)
# hit_box_algorithm: optional hit box algorithm override
# Returns an arcade.TextureAnimation with all frames
def _load_animation_strip(
    file: str,
    frame_count: int,
    frame_duration: int = 100,
    tile_size: tuple[int, int] = ORIG_TILE_SIZE,
    hit_box_algorithm: HitBoxAlgorithm | None = None,
) -> arcade.TextureAnimation:
    grid = _load_grid(
        file,
        columns=frame_count,
        rows=1,
        tile_size=tile_size,
        hit_box_algorithm=hit_box_algorithm,
    )
    keyframes = [arcade.TextureKeyframe(frame, frame_duration) for frame in grid]
    return arcade.TextureAnimation(keyframes)


ANIMATION_PLAYER_IDLE_DOWN: Final[arcade.TextureAnimation] = _load_animation_strip(
    "assets/Top_Down_Adventure_Pack_v.1.0/Char_Sprites/char_idle_down_anim_strip_6.png",
    6,
)
ANIMATION_PLAYER_IDLE_UP: Final[arcade.TextureAnimation] = _load_animation_strip(
    "assets/Top_Down_Adventure_Pack_v.1.0/Char_Sprites/char_idle_up_anim_strip_6.png", 6
)
ANIMATION_PLAYER_IDLE_LEFT: Final[arcade.TextureAnimation] = _load_animation_strip(
    "assets/Top_Down_Adventure_Pack_v.1.0/Char_Sprites/char_idle_left_anim_strip_6.png",
    6,
)
ANIMATION_PLAYER_IDLE_RIGHT: Final[arcade.TextureAnimation] = _load_animation_strip(
    "assets/Top_Down_Adventure_Pack_v.1.0/Char_Sprites/char_idle_right_anim_strip_6.png",
    6,
)

ANIMATION_PLAYER_RUN_DOWN: Final[arcade.TextureAnimation] = _load_animation_strip(
    "assets/Top_Down_Adventure_Pack_v.1.0/Char_Sprites/char_run_down_anim_strip_6.png",
    6,
)
ANIMATION_PLAYER_RUN_UP: Final[arcade.TextureAnimation] = _load_animation_strip(
    "assets/Top_Down_Adventure_Pack_v.1.0/Char_Sprites/char_run_up_anim_strip_6.png", 6
)
ANIMATION_PLAYER_RUN_LEFT: Final[arcade.TextureAnimation] = _load_animation_strip(
    "assets/Top_Down_Adventure_Pack_v.1.0/Char_Sprites/char_run_left_anim_strip_6.png",
    6,
)
ANIMATION_PLAYER_RUN_RIGHT: Final[arcade.TextureAnimation] = _load_animation_strip(
    "assets/Top_Down_Adventure_Pack_v.1.0/Char_Sprites/char_run_right_anim_strip_6.png",
    6,
)

ANIMATION_CRYSTAL: Final[arcade.TextureAnimation] = _load_animation_strip(
    "assets/Top_Down_Adventure_Pack_v.1.0/Props_Items_(animated)/crystal_item_anim_strip_6.png",
    6,
)

ANIMATION_SPINNER: Final[arcade.TextureAnimation] = _load_animation_strip(
    "assets/Top_Down_Adventure_Pack_v.1.0/Enemies_Sprites/Spinner_Sprites/spinner_run_attack_anim_all_dir_strip_8.png",
    3,
)

ANIMATION_BAT: Final[arcade.TextureAnimation] = _load_animation_strip(
    "assets/Top_Down_Adventure_Pack_v.1.0/Enemies_Sprites/Pinkbat_Sprites/pinkbat_idle_left_anim_strip_5.png",
    5,
)
ANIMATION_SLIME: Final[arcade.TextureAnimation] = _load_animation_strip(
    "assets/Top_Down_Adventure_Pack_v.1.0/Enemies_Sprites/Pinkslime_Sprites/pinkslime_run_anim_anim_all_dir_strip_6.png",
    6,
)

ANIMATION_BOOMERANG: Final[arcade.TextureAnimation] = _load_animation_strip(
    "assets/provided/boomerang-sheet.png", 8, frame_duration=25
)

_CHAR_SPRITES = "assets/Top_Down_Adventure_Pack_v.1.0/Char_Sprites"

ANIMATION_SWORD_DOWN: Final[arcade.TextureAnimation] = _load_animation_strip(
    f"{_CHAR_SPRITES}/char_attack48_down_anim_strip_6.png",
    6,
    frame_duration=50,
    tile_size=(48, 48),
)
ANIMATION_SWORD_UP: Final[arcade.TextureAnimation] = _load_animation_strip(
    f"{_CHAR_SPRITES}/char_attack48_up_anim_strip_6.png",
    6,
    frame_duration=50,
    tile_size=(48, 48),
)
ANIMATION_SWORD_LEFT: Final[arcade.TextureAnimation] = _load_animation_strip(
    f"{_CHAR_SPRITES}/char_attack48_left_anim_strip_6.png",
    6,
    frame_duration=50,
    tile_size=(48, 48),
)
ANIMATION_SWORD_RIGHT: Final[arcade.TextureAnimation] = _load_animation_strip(
    f"{_CHAR_SPRITES}/char_attack48_right_anim_strip_6.png",
    6,
    frame_duration=50,
    tile_size=(48, 48),
)

# Ghost mode animations
_PHANTOM_SPRITES = "assets/Top_Down_Adventure_Pack_v.1.0/Enemies_Sprites/Phantom_Sprites"

ANIMATION_PHANTOM_IDLE_LEFT: Final[arcade.TextureAnimation] = _load_animation_strip(
    f"{_PHANTOM_SPRITES}/phantom_idle_anim_left_strip_4.png",
    4,
)
ANIMATION_PHANTOM_IDLE_RIGHT: Final[arcade.TextureAnimation] = _load_animation_strip(
    f"{_PHANTOM_SPRITES}/phantom_idle_anim_right_strip_4.png",
    4,
)
ANIMATION_PHANTOM_RUN_LEFT: Final[arcade.TextureAnimation] = _load_animation_strip(
    f"{_PHANTOM_SPRITES}/phantom_run_anim_left_strip_6.png",
    6,
)
ANIMATION_PHANTOM_RUN_RIGHT: Final[arcade.TextureAnimation] = _load_animation_strip(
    f"{_PHANTOM_SPRITES}/phantom_run_anim_right_strip_6.png",
    6,
)

TEXTURE_ICON_BOOMERANG: Final[arcade.Texture] = ANIMATION_BOOMERANG.keyframes[0].texture
TEXTURE_ICON_SWORD: Final[arcade.Texture] = ANIMATION_SWORD_DOWN.keyframes[
    3
].texture  # chose texture number 3 cuz it shows clearly the player swinging the sword, exactly what we want

# Sounds

SOUND_CRYSTAL_COLLECT: Final[arcade.Sound] = arcade.load_sound(
    ":resources:sounds/coin5.wav"
)
