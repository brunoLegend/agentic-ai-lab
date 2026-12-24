import pytest
from pydantic import ValidationError
from tools import (
    calculate_monthly_revenue,
    calculate_monthly_profit,
    calculate_annual_profit,
)


# Monthly revenue

@pytest.mark.parametrize("customers, price, expected", [
    (500, 19.99, 9995.00),
    (0, 19.99, 0),
    (100, 0, 0),
    (1, 9.99, 9.99),
])
def test_monthly_revenue(customers, price, expected):
    assert calculate_monthly_revenue(customers, price) == expected


@pytest.mark.parametrize("customers, price", [
    (-100, 19.99),
    (100, -19.99),
    (10.5, 19.99),
    ("100", 19.99),
    (100, float("inf")),
    (100, float("nan")),
])
def test_invalid_revenue_arguments(customers, price):
    with pytest.raises(ValidationError):
        calculate_monthly_revenue(customers, price)


# Monthly profit

@pytest.mark.parametrize("revenue, costs, expected", [
    (9995, 3000, 6995),
    (3000, 3000, 0),
    (1000, 3000, -2000),
    (0, 0, 0),
    (0, 1000, -1000),
    (1000, 0, 1000),
])
def test_monthly_profit(revenue, costs, expected):
    assert calculate_monthly_profit(revenue, costs) == expected


@pytest.mark.parametrize("revenue, costs", [
    (-1000, 3000),
    (1000, -3000),
    ("1000", 3000),
    (1000, "3000"),
    (float("inf"), 3000),
    (1000, float("nan")),
])
def test_invalid_profit_arguments(revenue, costs):
    with pytest.raises(ValidationError):
        calculate_monthly_profit(revenue, costs)


# Annual profit

@pytest.mark.parametrize("monthly_profit, expected", [
    (6995, 83940),
    (-2000, -24000),
    (0, 0),
    (1000.50, 12006),
])
def test_annual_profit(monthly_profit, expected):
    assert calculate_annual_profit(monthly_profit) == expected


@pytest.mark.parametrize("monthly_profit", [
    "1000",
    None,
    float("inf"),
    float("-inf"),
    float("nan"),
])
def test_invalid_annual_profit_arguments(monthly_profit):
    with pytest.raises(ValidationError):
        calculate_annual_profit(monthly_profit)