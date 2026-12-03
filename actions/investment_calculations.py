
def calculate_npv(initial_investment, cash_flows, discount_rate):
    """
    Calculate NPV using annual end-of-period cash flows.

    initial_investment: positive initial cost
    cash_flows: list of future cash flows
    discount_rate: decimal, e.g. 0.10 for 10%
    """
    if initial_investment < 0:
        raise ValueError("Initial investment must be non-negative.")


    if discount_rate <= -1:
        raise ValueError("Discount rate must be greater than -100%.")

    present_value = sum(
        cash_flow / (1 + discount_rate) ** period
        for period, cash_flow in enumerate(cash_flows, start=1)
    )

    return present_value - initial_investment


if __name__ == "__main__":
    npv = calculate_npv(
        initial_investment=10000,
        cash_flows=[4000, 4000, 4000],
        discount_rate=0.10,
    )

    print(f"NPV: ${npv:,.2f}")
