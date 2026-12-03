import pytest

from actions.investment_calculations import calculate_npv


def test_npv_positive():

    result = calculate_npv(
        initial_investment=1000,
        cash_flows=[600, 600],
        discount_rate=0.10
    )

    assert result == pytest.approx(41.32, abs=0.01)


def test_npv_negative():

    result = calculate_npv(
        initial_investment=2000,
        cash_flows=[500, 500],
        discount_rate=0.10
    )

    assert result < 0


def test_invalid_discount_rate():

    with pytest.raises(ValueError):
        calculate_npv(
            initial_investment=1000,
            cash_flows=[500],
            discount_rate=-1
        )