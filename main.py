import sys
import arcade

from chunked_map import ChunkedMapManager
from constants import MAX_WINDOW_HEIGHT, MAX_WINDOW_WIDTH, WINDOW_TITLE
from gameview import GameView
from map import InvalidMapFileException, load_map_from_file

DEFAULT_MAP_PATH = "maps/map1.txt"


def main() -> None:
    map_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_MAP_PATH

    try:
        game_map, sgs = load_map_from_file(map_path)
    except FileNotFoundError:
        print(f"Error: map file '{map_path}' not found.")
        sys.exit(1)
    except InvalidMapFileException as e:
        print(f"Error: invalid map file '{map_path}': {e}")
        sys.exit(1)

    window = arcade.Window(MAX_WINDOW_WIDTH, MAX_WINDOW_HEIGHT, WINDOW_TITLE)
    cmm = ChunkedMapManager.from_map(game_map)
    game_view = GameView(game_map, sgs, chunked_map_manager=cmm)
    window.show_view(game_view)
    arcade.run()


if __name__ == "__main__":
    main()
