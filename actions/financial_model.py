
from math import isfinite


def _check_finite(name, value):
    value = float(value)
    if not isfinite(value):
        raise ValueError(f"{name} must be a finite number.")
    return value


def forecast_growth(start_value, growth_rate, years):
    start_value = _check_finite("start_value", start_value)
    growth_rate = _check_finite("growth_rate", growth_rate)

    if start_value < 0:
        raise ValueError("start_value cannot be negative")
    if growth_rate <= -1:
        raise ValueError("growth_rate must be greater than -1")
    if not isinstance(years, int) or isinstance(years, bool) or years < 0:
        raise ValueError("years must be a non-negative integer")

    forecast = []
    current_value = start_value

    for _ in range(years):
        current_value *= (1 + growth_rate)
        forecast.append(current_value)

    return forecast



def calculate_npv(initial_investment, future_cash_flows, discount_rate):
    """NPV for an initial outflow at t=0 and later periodic cash flows."""
    initial_investment = _check_finite(
        "initial_investment", initial_investment
    )
    discount_rate = _check_finite("discount_rate", discount_rate)

    if initial_investment < 0:
        raise ValueError("Initial investment must be non-negative.")
    if discount_rate <= -1:
        raise ValueError("Discount rate must be greater than -100%.")

    cash_flows = [
        _check_finite("cash flow", cf)
        for cf in future_cash_flows
    ]

    return -initial_investment + sum(
        cf / (1 + discount_rate) ** period
        for period, cf in enumerate(cash_flows, start=1)
    )


def calculate_straight_line_depreciation(
    depreciable_basis, residual_value, useful_life
):
    """Annual book depreciation using straight-line assumptions."""
    basis = _check_finite("depreciable_basis", depreciable_basis)
    residual = _check_finite("residual_value", residual_value)

    if basis < 0 or residual < 0 or residual > basis:
        raise ValueError("Check the depreciable basis and residual value.")
    if not isinstance(useful_life, int) or useful_life < 1:
        raise ValueError("Useful life must be a positive integer.")

    return (basis - residual) / useful_life


def calculate_ebit(sales, cash_operating_costs, depreciation):
    """Simplified EBIT = sales - cash operating costs - depreciation."""
    sales = _check_finite("sales", sales)
    costs = _check_finite("cash_operating_costs", cash_operating_costs)
    depreciation = _check_finite("depreciation", depreciation)

    return sales - costs - depreciation


def calculate_illustrative_tax(ebit, tax_rate):
    """Teaching-only tax assumption: tax on positive EBIT."""
    ebit = _check_finite("ebit", ebit)
    tax_rate = _check_finite("tax_rate", tax_rate)

    if not 0 <= tax_rate <= 1:
        raise ValueError("Tax rate must be between 0 and 1.")

    return max(ebit, 0) * tax_rate


def calculate_operating_cash_flow(ebit, cash_tax, depreciation):
    """Simplified OCF = EBIT - cash tax + non-cash depreciation."""
    ebit = _check_finite("ebit", ebit)
    cash_tax = _check_finite("cash_tax", cash_tax)
    depreciation = _check_finite("depreciation", depreciation)

    if cash_tax < 0 or depreciation < 0:
        raise ValueError("Tax and depreciation must be non-negative.")

    return ebit - cash_tax + depreciation
