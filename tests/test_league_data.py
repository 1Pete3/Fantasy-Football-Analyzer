import pytest

from fantasy_football_analyzer.league_data import format_fantasy_points, format_player

players_list = [
    (
        "6462",
        "Ellis",
        "Richardson",
        "TE",
        {"6462": {"first_name": "Ellis", "last_name": "Richardson", "position": "TE"}},
    ),
    ("9999", "", "", "", {"9999": {"first_name": "", "last_name": "", "position": ""}}),
]


@pytest.mark.parametrize(
    "int_points, decimal_points, expected",
    [
        (134, 5, 134.05),
        (134, 56, 134.56),
        (0, 0, 0.0),
        (0, 99, 0.99),
    ],
)
def test_format_fantasy_points(int_points, decimal_points, expected):
    result = format_fantasy_points(int_points, decimal_points)
    assert result == pytest.approx(expected)
    assert isinstance(result, float)


@pytest.mark.parametrize(
    "player_id, first_name, last_name, position, expected", players_list
)
def test_format_player(player_id, first_name, last_name, position, expected):
    player_dict = {}
    player_dict[player_id] = {
        "first_name": first_name,
        "last_name": last_name,
        "position": position,
    }
    assert format_player(player_id, first_name, last_name, position) == expected
