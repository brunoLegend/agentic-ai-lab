def calculate_monthly_revenue(customers: int,monthly_price: float) -> float:
    """Calculate monthly revenue from paying customers."""
    return round(customers * monthly_price, 2)

def calculate_monthly_profit(revenue: float, costs: float) -> float:
    # Your implementation
    return round(revenue - costs, 2)
def calculate_annual_profit(monthly_profit: float) -> float:
    # Your implementation
    return round(monthly_profit * 12, 2)