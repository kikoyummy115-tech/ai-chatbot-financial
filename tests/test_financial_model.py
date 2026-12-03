
import pytest

from actions.financial_model import (
    forecast_growth,
    calculate_npv,
    calculate_straight_line_depreciation,
    calculate_ebit,
    calculate_illustrative_tax,
    calculate_operating_cash_flow,
)


def test_sales_forecast():
    result = forecast_growth(1_600_000, 0.05, 5)
    assert result[0] == pytest.approx(1_680_000)
    assert result[1] == pytest.approx(1_764_000)


def test_npv():
    result = calculate_npv(
        10_000, [4_000, 4_000, 4_000], 0.10
    )
    assert result == pytest.approx(-52.59, abs=0.01)


def test_depreciation():
    result = calculate_straight_line_depreciation(
        1_750_000, 0, 5
    )
    assert result == pytest.approx(350_000)


def test_ebit_tax_and_cash_flow():
    ebit = calculate_ebit(1_600_000, 1_050_000, 350_000)
    tax = calculate_illustrative_tax(ebit, 0.20)
    cash_flow = calculate_operating_cash_flow(
        ebit, tax, 350_000
    )

    assert ebit == pytest.approx(200_000)
    assert tax == pytest.approx(40_000)
    assert cash_flow == pytest.approx(510_000)
