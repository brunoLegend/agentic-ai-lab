from typing import Annotated
from pydantic import Field, validate_call


@validate_call
def calculate_monthly_revenue(
    customers: Annotated[int, Field(ge=0, strict=True)],
    monthly_price: Annotated[float, Field(ge=0, strict=True, allow_inf_nan=False)]
) -> float:
    """Calculate monthly revenue from paying customers."""
    return round(customers * monthly_price, 2)


@validate_call
def calculate_monthly_profit(
    revenue: Annotated[float, Field(ge=0, strict=True, allow_inf_nan=False)],
    costs: Annotated[float, Field(ge=0, strict=True, allow_inf_nan=False)]
) -> float:
    """Calculate monthly profit from revenue and costs."""
    return round(revenue - costs, 2)


@validate_call
def calculate_annual_profit(
    monthly_profit: Annotated[float, Field(strict=True, allow_inf_nan=False)]
) -> float:
    """Calculate annual profit from monthly profit."""
    return round(monthly_profit * 12, 2)