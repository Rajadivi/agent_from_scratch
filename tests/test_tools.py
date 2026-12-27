from datetime import datetime
from unittest.mock import patch
from zoneinfo import ZoneInfo

import pytest

from agent_from_scratch.tools import calculate, get_current_time


@pytest.mark.parametrize(
    "expression, a, b, expected",
    [
        ("add", 2, 3, 5),
        ("subtract", 10, 4, 6),
        ("multiply", 3, 4, 12),
        ("divide", 10, 2, 5),
    ],
)
def test_calculate(expression, a, b, expected):
    # Act
    result = calculate(expression, a, b)

    # Assert
    assert result == expected


def test_calculate_divide_by_zero():
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        calculate("divide", 10, 0)


def test_calculate_unknown_operation():
    with pytest.raises(ValueError, match="Unknown operation: power"):
        calculate("power", 2, 3)


def test_get_current_time_invalid_timezone():
    with pytest.raises(ValueError, match="Invalid timezone: invalid"):
        get_current_time("invalid")


def test_get_current_time_format():
    result = get_current_time("America/Chicago")
    parsed_time = datetime.strptime(result, "%Y-%m-%d %H:%M:%S")
    assert parsed_time.strftime("%Y-%m-%d %H:%M:%S") == result


def test_get_current_time_mocked():
    # Arrange
    fixed_time = datetime(2026, 1, 15, 10, 30, 0)

    with patch("agent_from_scratch.tools.datetime") as mock_datetime:
        mock_datetime.now.return_value = fixed_time

        # Act
        result = get_current_time("America/Chicago")

        # Assert
        assert result == "2026-01-15 10:30:00"
        mock_datetime.now.assert_called_once_with(ZoneInfo("America/Chicago"))
