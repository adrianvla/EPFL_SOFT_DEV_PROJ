"""Tests for spinner limit computation (pure-Python, no Arcade dependency)."""

from map import GridCell, Map, compute_spinner_limits


def _make_map(width: int, height: int, cells: dict[tuple[int, int], GridCell],
              player: tuple[int, int] = (0, 0)) -> Map:
    """Helper to build a Map with GRASS everywhere except specified cells."""
    grid = [[GridCell.GRASS] * width for _ in range(height)]
    for (x, y), cell in cells.items():
        grid[y][x] = cell
    return Map(width, height, player[0], player[1], grid)


# ── Horizontal spinner tests ────────────────────────────────────────

class TestHorizontalSpinnerLimits:
    def test_open_row(self) -> None:
        """Spinner in an open row spans the full width."""
        m = _make_map(10, 3, {(5, 1): GridCell.SPINNER_H})
        lo, hi = compute_spinner_limits(m, 5, 1, horizontal=True)
        assert lo == 0
        assert hi == 9

    def test_bounded_by_bushes(self) -> None:
        """Spinner between two bushes stops one cell inside each."""
        m = _make_map(10, 3, {
            (2, 1): GridCell.BUSH,
            (5, 1): GridCell.SPINNER_H,
            (8, 1): GridCell.BUSH,
        })
        lo, hi = compute_spinner_limits(m, 5, 1, horizontal=True)
        assert lo == 3
        assert hi == 7

    def test_adjacent_bush_left(self) -> None:
        """Bush directly left of spinner: lo == spinner position."""
        m = _make_map(10, 3, {
            (3, 1): GridCell.BUSH,
            (4, 1): GridCell.SPINNER_H,
        })
        lo, hi = compute_spinner_limits(m, 4, 1, horizontal=True)
        assert lo == 4
        assert hi == 9

    def test_adjacent_bush_right(self) -> None:
        """Bush directly right of spinner: hi == spinner position."""
        m = _make_map(10, 3, {
            (4, 1): GridCell.SPINNER_H,
            (5, 1): GridCell.BUSH,
        })
        lo, hi = compute_spinner_limits(m, 4, 1, horizontal=True)
        assert lo == 0
        assert hi == 4

    def test_at_left_edge(self) -> None:
        """Spinner at x=0 with bush to the right."""
        m = _make_map(5, 3, {
            (0, 1): GridCell.SPINNER_H,
            (3, 1): GridCell.BUSH,
        })
        lo, hi = compute_spinner_limits(m, 0, 1, horizontal=True)
        assert lo == 0
        assert hi == 2

    def test_at_right_edge(self) -> None:
        """Spinner at rightmost column with bush to the left."""
        m = _make_map(5, 3, {
            (1, 1): GridCell.BUSH,
            (4, 1): GridCell.SPINNER_H,
        })
        lo, hi = compute_spinner_limits(m, 4, 1, horizontal=True)
        assert lo == 2
        assert hi == 4

    def test_boxed_in(self) -> None:
        """Spinner with bushes on both adjacent cells: lo == hi == spinner pos."""
        m = _make_map(5, 3, {
            (1, 1): GridCell.BUSH,
            (2, 1): GridCell.SPINNER_H,
            (3, 1): GridCell.BUSH,
        })
        lo, hi = compute_spinner_limits(m, 2, 1, horizontal=True)
        assert lo == 2
        assert hi == 2


# ── Vertical spinner tests ──────────────────────────────────────────

class TestVerticalSpinnerLimits:
    def test_open_column(self) -> None:
        """Spinner in an open column spans the full height."""
        m = _make_map(3, 10, {(1, 5): GridCell.SPINNER_V})
        lo, hi = compute_spinner_limits(m, 1, 5, horizontal=False)
        assert lo == 0
        assert hi == 9

    def test_bounded_by_bushes(self) -> None:
        """Spinner between two bushes stops one cell inside each."""
        m = _make_map(3, 10, {
            (1, 2): GridCell.BUSH,
            (1, 5): GridCell.SPINNER_V,
            (1, 8): GridCell.BUSH,
        })
        lo, hi = compute_spinner_limits(m, 1, 5, horizontal=False)
        assert lo == 3
        assert hi == 7

    def test_adjacent_bush_below(self) -> None:
        """Bush directly below spinner: lo == spinner position."""
        m = _make_map(3, 10, {
            (1, 3): GridCell.BUSH,
            (1, 4): GridCell.SPINNER_V,
        })
        lo, hi = compute_spinner_limits(m, 1, 4, horizontal=False)
        assert lo == 4
        assert hi == 9

    def test_adjacent_bush_above(self) -> None:
        """Bush directly above spinner: hi == spinner position."""
        m = _make_map(3, 10, {
            (1, 4): GridCell.SPINNER_V,
            (1, 5): GridCell.BUSH,
        })
        lo, hi = compute_spinner_limits(m, 1, 4, horizontal=False)
        assert lo == 0
        assert hi == 4

    def test_boxed_in(self) -> None:
        """Spinner with bushes on both adjacent cells vertically."""
        m = _make_map(3, 5, {
            (1, 1): GridCell.BUSH,
            (1, 2): GridCell.SPINNER_V,
            (1, 3): GridCell.BUSH,
        })
        lo, hi = compute_spinner_limits(m, 1, 2, horizontal=False)
        assert lo == 2
        assert hi == 2
