import pytest

from fantasy_football_analyzer.league_data import format_fantasy_points, format_player
from fantasy_football_analyzer.models import Player

players_list = [
    (
        "Ellis",
        "Richardson",
        "TE",
        None,
        "CHI",
        Player(first_name="Ellis", last_name="Richardson", position="TE", team="CHI"),
    ),
    (
        "Tyreek",
        "Hill",
        "WR",
        "Questionable",
        None,
        Player(
            first_name="Tyreek",
            last_name="Hill",
            position="WR",
            injury_status="Questionable",
        ),
    ),
    (
        "David",
        "White",
        "WR",
        None,
        None,
        Player(first_name="David", last_name="White", position="WR"),
    ),
    (
        "Puka",
        "Nacua",
        "WR",
        "IR",
        "LAR",
        Player(
            first_name="Puka",
            last_name="Nacua",
            position="WR",
            injury_status="IR",
            team="LAR",
        ),
    ),
    (
        "Drake",
        "Maye",
        "QB",
        "IR",
        "NE",
        Player(
            first_name="Drake",
            last_name="Maye",
            position="QB",
            injury_status="IR",
            team="NE",
        ),
    ),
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
    "first_name, last_name, position, injury_status, team, expected", players_list
)
def test_format_player(first_name, last_name, position, injury_status, team, expected):
    assert (
        format_player(first_name, last_name, position, injury_status, team) == expected
    )
