import pytest

from map import GridCell, InvalidMapFileException, Map, load_map_from_string


def test_load_simple_map() -> None:
    text = (
        "width: 5\n"
        "height: 3\n"
        "---\n"
        "xxxxx\n"
        "x P x\n"
        "xxxxx\n"
        "---\n"
    )
    m = load_map_from_string(text)
    assert m.width == 5
    assert m.height == 3
    assert m.player_start_x == 2
    assert m.player_start_y == 1
    # Borders are bushes
    assert m.get(0, 0) == GridCell.BUSH
    assert m.get(4, 2) == GridCell.BUSH
    # Player start cell is grass
    assert m.get(2, 1) == GridCell.GRASS
    # Interior grass
    assert m.get(1, 1) == GridCell.GRASS


def test_load_map_with_crystals_and_spinners() -> None:
    text = (
        "width: 5\n"
        "height: 3\n"
        "---\n"
        "x*sSx\n"
        "x P x\n"
        "xxxxx\n"
        "---\n"
    )
    m = load_map_from_string(text)
    assert m.get(1, 2) == GridCell.CRYSTAL
    assert m.get(2, 2) == GridCell.SPINNER_H
    assert m.get(3, 2) == GridCell.SPINNER_V


def test_short_lines_padded_with_grass() -> None:
    text = (
        "width: 5\n"
        "height: 3\n"
        "---\n"
        "xxxxx\n"
        "xP\n"
        "xxxxx\n"
        "---\n"
    )
    m = load_map_from_string(text)
    assert m.player_start_x == 1
    assert m.player_start_y == 1
    # Padded positions should be grass
    assert m.get(2, 1) == GridCell.GRASS
    assert m.get(4, 1) == GridCell.GRASS


def test_empty_line_is_all_grass() -> None:
    text = (
        "width: 3\n"
        "height: 3\n"
        "---\n"
        "xxx\n"
        "\n"
        "xPx\n"
        "---\n"
    )
    m = load_map_from_string(text)
    # Middle row (y=1) is all grass
    for x in range(3):
        assert m.get(x, 1) == GridCell.GRASS


def test_missing_width() -> None:
    text = "height: 3\n---\nxxx\nxPx\nxxx\n---\n"
    with pytest.raises(InvalidMapFileException, match="width"):
        load_map_from_string(text)


def test_missing_height() -> None:
    text = "width: 3\n---\nxxx\nxPx\nxxx\n---\n"
    with pytest.raises(InvalidMapFileException, match="height"):
        load_map_from_string(text)


def test_invalid_width() -> None:
    text = "width: abc\nheight: 3\n---\nxxx\nxPx\nxxx\n---\n"
    with pytest.raises(InvalidMapFileException, match="width"):
        load_map_from_string(text)


def test_zero_width() -> None:
    text = "width: 0\nheight: 3\n---\n\n\n\n---\n"
    with pytest.raises(InvalidMapFileException, match="positive"):
        load_map_from_string(text)


def test_negative_height() -> None:
    text = "width: 3\nheight: -1\n---\n---\n"
    with pytest.raises(InvalidMapFileException, match="positive"):
        load_map_from_string(text)


def test_missing_first_separator() -> None:
    text = "width: 3\nheight: 3\nxxx\nxPx\nxxx\n---\n"
    with pytest.raises(InvalidMapFileException):
        load_map_from_string(text)


def test_missing_end_separator() -> None:
    text = "width: 3\nheight: 3\n---\nxxx\nxPx\nxxx\n"
    with pytest.raises(InvalidMapFileException, match="terminator"):
        load_map_from_string(text)


def test_wrong_row_count() -> None:
    text = "width: 3\nheight: 3\n---\nxxx\nxPx\n---\n"
    with pytest.raises(InvalidMapFileException, match="row"):
        load_map_from_string(text)


def test_line_too_long() -> None:
    text = "width: 3\nheight: 1\n---\nxPxxxx\n---\n"
    with pytest.raises(InvalidMapFileException, match="characters"):
        load_map_from_string(text)


def test_unknown_character() -> None:
    text = "width: 3\nheight: 1\n---\nQPx\n---\n"
    with pytest.raises(InvalidMapFileException, match="Unknown"):
        load_map_from_string(text)


def test_no_player() -> None:
    text = "width: 3\nheight: 1\n---\nxxx\n---\n"
    with pytest.raises(InvalidMapFileException, match="player"):
        load_map_from_string(text)


def test_multiple_players() -> None:
    text = "width: 3\nheight: 1\n---\nPPx\n---\n"
    with pytest.raises(InvalidMapFileException, match="Multiple"):
        load_map_from_string(text)


def test_out_of_bounds_get() -> None:
    text = "width: 3\nheight: 1\n---\nxPx\n---\n"
    m = load_map_from_string(text)
    with pytest.raises(IndexError):
        m.get(5, 0)
    with pytest.raises(IndexError):
        m.get(0, 5)
    with pytest.raises(IndexError):
        m.get(-1, 0)
