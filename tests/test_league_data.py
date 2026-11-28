import pytest

from fantasy_football_analyzer.league_data import format_fantasy_points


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
