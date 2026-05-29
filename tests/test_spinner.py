# Tests for spinner limit computation (pure-Python, no Arcade dependency)

from chunk import Chunk
from constants import CHUNK_SIZE
from map import GridCell, Map
from spinner import Spinner
from utils import grid_to_pixels
from vector import Vec2i


def _make_map(width: int, height: int, cells: dict[tuple[int, int], GridCell],
              player: tuple[int, int] = (0, 0)) -> Map:
    grid = [[GridCell.GRASS] * width for _ in range(height)]
    for (x, y), cell in cells.items():
        grid[y][x] = cell
    return Map(width, height, player[0], player[1], grid)


def _make_infinite_map(cells: dict[tuple[int, int], GridCell]) -> Map:
    """Build an infinite map from a sparse set of cell coordinates.

    Each coordinate is placed into its appropriate chunk; all other cells
    in those chunks are GRASS. Chunks not containing any cell are omitted,
    so accessing them raises IndexError (simulating unloaded chunks).
    """
    chunks: dict[Vec2i, dict[tuple[int, int], GridCell]] = {}
    for (x, y), cell in cells.items():
        cx = x // CHUNK_SIZE
        cy = y // CHUNK_SIZE
        if Vec2i(cx, cy) not in chunks:
            chunks[Vec2i(cx, cy)] = {}
        chunks[Vec2i(cx, cy)][(x % CHUNK_SIZE, y % CHUNK_SIZE)] = cell

    chunk_objects: dict[Vec2i, Chunk] = {}
    for coord, local_cells in chunks.items():
        grid = [[GridCell.GRASS] * CHUNK_SIZE for _ in range(CHUNK_SIZE)]
        for (lx, ly), cell in local_cells.items():
            grid[ly][lx] = cell
        chunk_objects[coord] = Chunk(coord.x, coord.y, grid)

    return Map.from_chunks(chunk_objects, 0, 0)


# ── Horizontal spinner tests ────────────────────────────────────────

class TestHorizontalSpinnerLimits:
    def test_open_row(self) -> None:
        m = _make_map(10, 3, {(5, 1): GridCell.SPINNER_H})
        boundary = Spinner._compute_boundary(m, 5, 1, horizontal=True)
        assert boundary.left == grid_to_pixels(0)
        assert boundary.right == grid_to_pixels(9)

    def test_bounded_by_bushes(self) -> None:
        m = _make_map(10, 3, {
            (2, 1): GridCell.BUSH,
            (5, 1): GridCell.SPINNER_H,
            (8, 1): GridCell.BUSH,
        })
        boundary = Spinner._compute_boundary(m, 5, 1, horizontal=True)
        assert boundary.left == grid_to_pixels(3)
        assert boundary.right == grid_to_pixels(7)

    def test_adjacent_bush_left(self) -> None:
        m = _make_map(10, 3, {
            (3, 1): GridCell.BUSH,
            (4, 1): GridCell.SPINNER_H,
        })
        boundary = Spinner._compute_boundary(m, 4, 1, horizontal=True)
        assert boundary.left == grid_to_pixels(4)
        assert boundary.right == grid_to_pixels(9)

    def test_adjacent_bush_right(self) -> None:
        m = _make_map(10, 3, {
            (4, 1): GridCell.SPINNER_H,
            (5, 1): GridCell.BUSH,
        })
        boundary = Spinner._compute_boundary(m, 4, 1, horizontal=True)
        assert boundary.left == grid_to_pixels(0)
        assert boundary.right == grid_to_pixels(4)

    def test_at_left_edge(self) -> None:
        m = _make_map(5, 3, {
            (0, 1): GridCell.SPINNER_H,
            (3, 1): GridCell.BUSH,
        })
        boundary = Spinner._compute_boundary(m, 0, 1, horizontal=True)
        assert boundary.left == grid_to_pixels(0)
        assert boundary.right == grid_to_pixels(2)

    def test_at_right_edge(self) -> None:
        m = _make_map(5, 3, {
            (1, 1): GridCell.BUSH,
            (4, 1): GridCell.SPINNER_H,
        })
        boundary = Spinner._compute_boundary(m, 4, 1, horizontal=True)
        assert boundary.left == grid_to_pixels(2)
        assert boundary.right == grid_to_pixels(4)

    def test_boxed_in(self) -> None:
        m = _make_map(5, 3, {
            (1, 1): GridCell.BUSH,
            (2, 1): GridCell.SPINNER_H,
            (3, 1): GridCell.BUSH,
        })
        boundary = Spinner._compute_boundary(m, 2, 1, horizontal=True)
        assert boundary.left == grid_to_pixels(2)
        assert boundary.right == grid_to_pixels(2)


# ── Vertical spinner tests ──────────────────────────────────────────

class TestVerticalSpinnerLimits:
    def test_open_column(self) -> None:
        m = _make_map(3, 10, {(1, 5): GridCell.SPINNER_V})
        boundary = Spinner._compute_boundary(m, 1, 5, horizontal=False)
        assert boundary.bottom == grid_to_pixels(0)
        assert boundary.top == grid_to_pixels(9)

    def test_bounded_by_bushes(self) -> None:
        m = _make_map(3, 10, {
            (1, 2): GridCell.BUSH,
            (1, 5): GridCell.SPINNER_V,
            (1, 8): GridCell.BUSH,
        })
        boundary = Spinner._compute_boundary(m, 1, 5, horizontal=False)
        assert boundary.bottom == grid_to_pixels(3)
        assert boundary.top == grid_to_pixels(7)

    def test_adjacent_bush_below(self) -> None:
        m = _make_map(3, 10, {
            (1, 3): GridCell.BUSH,
            (1, 4): GridCell.SPINNER_V,
        })
        boundary = Spinner._compute_boundary(m, 1, 4, horizontal=False)
        assert boundary.bottom == grid_to_pixels(4)
        assert boundary.top == grid_to_pixels(9)

    def test_adjacent_bush_above(self) -> None:
        m = _make_map(3, 10, {
            (1, 4): GridCell.SPINNER_V,
            (1, 5): GridCell.BUSH,
        })
        boundary = Spinner._compute_boundary(m, 1, 4, horizontal=False)
        assert boundary.bottom == grid_to_pixels(0)
        assert boundary.top == grid_to_pixels(4)

    def test_boxed_in(self) -> None:
        m = _make_map(3, 5, {
            (1, 1): GridCell.BUSH,
            (1, 2): GridCell.SPINNER_V,
            (1, 3): GridCell.BUSH,
        })
        boundary = Spinner._compute_boundary(m, 1, 2, horizontal=False)
        assert boundary.bottom == grid_to_pixels(2)
        assert boundary.top == grid_to_pixels(2)


# ── Infinite map tests ──────────────────────────────────────────────

class TestInfiniteMapSpinnerLimits:
    def test_open_row_infinite(self) -> None:
        m = _make_infinite_map({(8, 8): GridCell.SPINNER_H})
        boundary = Spinner._compute_boundary(m, 8, 8, horizontal=True)
        assert boundary.left == float("-inf")
        assert boundary.right == float("inf")

    def test_bush_on_one_side_infinite(self) -> None:
        m = _make_infinite_map({
            (8, 8): GridCell.SPINNER_H,
            (12, 8): GridCell.BUSH,
        })
        boundary = Spinner._compute_boundary(m, 8, 8, horizontal=True)
        assert boundary.left == float("-inf")
        assert boundary.right == grid_to_pixels(11)

    def test_bush_on_both_sides_infinite(self) -> None:
        m = _make_infinite_map({
            (4, 8): GridCell.BUSH,
            (8, 8): GridCell.SPINNER_H,
            (12, 8): GridCell.BUSH,
        })
        boundary = Spinner._compute_boundary(m, 8, 8, horizontal=True)
        assert boundary.left == grid_to_pixels(5)
        assert boundary.right == grid_to_pixels(11)

    def test_spinner_at_chunk_edge_infinite(self) -> None:
        m = _make_infinite_map({(0, 8): GridCell.SPINNER_H})
        boundary = Spinner._compute_boundary(m, 0, 8, horizontal=True)
        assert boundary.left == float("-inf")
        assert boundary.right == float("inf")

    def test_spinner_near_bush_at_chunk_edge(self) -> None:
        m = _make_infinite_map({
            (0, 8): GridCell.SPINNER_H,
            (3, 8): GridCell.BUSH,
        })
        boundary = Spinner._compute_boundary(m, 0, 8, horizontal=True)
        assert boundary.left == float("-inf")
        assert boundary.right == grid_to_pixels(2)

    def test_vertical_open_column_infinite(self) -> None:
        m = _make_infinite_map({(8, 8): GridCell.SPINNER_V})
        boundary = Spinner._compute_boundary(m, 8, 8, horizontal=False)
        assert boundary.bottom == float("-inf")
        assert boundary.top == float("inf")

    def test_vertical_bush_above_infinite(self) -> None:
        m = _make_infinite_map({
            (8, 8): GridCell.SPINNER_V,
            (8, 12): GridCell.BUSH,
        })
        boundary = Spinner._compute_boundary(m, 8, 8, horizontal=False)
        assert boundary.bottom == float("-inf")
        assert boundary.top == grid_to_pixels(11)

    def test_finite_map_still_uses_edges(self) -> None:
        m = _make_map(5, 3, {(2, 1): GridCell.SPINNER_H})
        boundary = Spinner._compute_boundary(m, 2, 1, horizontal=True)
        assert boundary.left == grid_to_pixels(0)
        assert boundary.right == grid_to_pixels(4)
