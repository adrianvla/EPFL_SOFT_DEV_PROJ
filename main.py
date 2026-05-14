import sys
import arcade

from chunked_map import ChunkedMapManager
from constants import MAX_WINDOW_HEIGHT, MAX_WINDOW_WIDTH, WINDOW_TITLE
from gameview import GameView
from map import InvalidMapFileException, load_map_from_file
from switch_gate_system import SwitchGateSystem

DEFAULT_MAP_PATH = "maps/map1.txt"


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
    else:
        cmm = ChunkedMapManager()
        cmm.update((0, 0)) # generate chunk (0,0)
        game_map = cmm.build_map()
        sgs = SwitchGateSystem([], [])

    window = arcade.Window(MAX_WINDOW_WIDTH, MAX_WINDOW_HEIGHT, WINDOW_TITLE)
    game_view = GameView(game_map, sgs, chunked_map_manager=cmm)
    window.show_view(game_view)
    arcade.run()
    # game_view.on_update.print_stats()


if __name__ == "__main__":
    main()
