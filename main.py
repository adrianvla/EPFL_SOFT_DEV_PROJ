import sys
import arcade

from chunked_map import ChunkedMapManager, TiledChunkedMapManager
from constants import MAX_WINDOW_HEIGHT, MAX_WINDOW_WIDTH, TILE_SIZE, WINDOW_TITLE
from gameview import GameView
from map import InvalidMapFileException, load_map_from_file
from switch_gate_system import SwitchGateSystem

DEFAULT_MAP_PATH = "maps/map2.txt"


def main() -> None:
    if len(sys.argv) > 1:
        map_path = sys.argv[1]
        try:
            game_map, sgs = load_map_from_file(map_path)
        except FileNotFoundError:
            print(f"Error: map file '{map_path}' not found.")
            sys.exit(1)
        except InvalidMapFileException as e:
            print(f"Error: invalid map file '{map_path}': {e}")
            sys.exit(1)
        cmm = ChunkedMapManager.from_map(game_map)
        new_map = game_map
    else:
        game_map, sgs = load_map_from_file(DEFAULT_MAP_PATH)
        cmm = TiledChunkedMapManager(game_map, sgs)
        cmm.update((0, 0))
        new_map = cmm._current_map
        if new_map is None:
            new_map = cmm.build_map()

    if cmm._auto_expand:
        window_width = MAX_WINDOW_WIDTH
        window_height = MAX_WINDOW_HEIGHT
    else:
        window_width = min(MAX_WINDOW_WIDTH, game_map.width * TILE_SIZE)
        window_height = min(MAX_WINDOW_HEIGHT, game_map.height * TILE_SIZE)

    window = arcade.Window(window_width, window_height, WINDOW_TITLE)
    game_view = GameView(new_map, sgs, chunked_map_manager=cmm)
    window.show_view(game_view)
    arcade.run()
    # game_view.on_update.print_stats()


if __name__ == "__main__":
    main()
