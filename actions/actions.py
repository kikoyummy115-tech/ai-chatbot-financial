from typing import Any, Text, Dict, List, Optional
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet


def run_dcf_model(
    remittance_rate: float = 1.0,
    displacement_rate: float = 0.30,
    fx_growth: float = 1.00,
    sales_multiplier: float = 1.00,
    opex_multiplier: float = 1.00,
    discount_rate: float = 0.10,
    corp_tax_rate: float = 0.20,
    dist_tax_rate: float = 0.05,
    transfer_fee_rate: float = 0.005,
) -> Dict[str, Any]:
    """Deterministic 5-year MekongFresh DCF & Parent VND valuation engine."""
    capex = 1_750_000.0
    working_capital = 250_000.0
    initial_investment_usd = capex + working_capital  # $2,000,000
    depreciation = capex * 0.20  # $350,000/yr straight-line
    residual_value = 400_000.0
    base_fx = 25_000.0

    retained_cash_pool = 0.0
    parent_npv_vnd = -initial_investment_usd * base_fx
    sub_npv_usd = -initial_investment_usd
    yearly_breakdown = []

    for t in range(1, 6):
        gross_sales = (1_600_000.0 * sales_multiplier) * (1.05 ** (t - 1))
        # 50% export share to Vietnam * displacement_rate
        net_incremental_sales = gross_sales * (1.0 - (0.5 * displacement_rate))
        opex = (1_050_000.0 * opex_multiplier) * (1.04 ** (t - 1))

        ebit = net_incremental_sales - opex - depreciation
        tax = max(0.0, ebit * corp_tax_rate)
        sub_ocf = ebit - tax + depreciation

        if t == 5:
            sub_ocf += residual_value + working_capital

        sub_npv_usd += sub_ocf / ((1.0 + discount_rate) ** t)

        # Remittance & Retained Cash tracking
        if t < 5:
            available_to_remit = sub_ocf * remittance_rate
            retained_cash_pool += sub_ocf * (1.0 - remittance_rate)
        else:
            available_to_remit = sub_ocf + retained_cash_pool

        after_dist_tax = available_to_remit * (1.0 - dist_tax_rate)
        net_usd_received = after_dist_tax * (1.0 - transfer_fee_rate)

        fx_t = base_fx * (fx_growth ** t)
        parent_cf_vnd = net_usd_received * fx_t
        pv_vnd = parent_cf_vnd / ((1.0 + discount_rate) ** t)
        parent_npv_vnd += pv_vnd

        yearly_breakdown.append({
            "year": t,
            "sub_ocf": sub_ocf,
            "parent_vnd": parent_cf_vnd,
            "fx": fx_t,
        })

    return {
        "sub_npv_usd": sub_npv_usd,
        "parent_npv_vnd": parent_npv_vnd,
        "parent_npv_bil": parent_npv_vnd / 1e9,
        "yearly": yearly_breakdown,
    }


def parse_percent_or_decimal(val: Any, default: float) -> float:
    """Safely converts '80' or '80%' or '0.8' into 0.80."""
    if val is None:
        return default
    try:
        cleaned = str(val).replace("%", "").strip()
        num = float(cleaned)
        return num / 100.0 if num > 1.5 else num
    except ValueError:
        return default


class ActionCalculateMekongNPV(Action):
    def name(self) -> Text:
        return "action_calculate_mekong_npv"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:

        user_msg = (tracker.latest_message.get("text") or "").lower()
        scenario = (tracker.get_slot("scenario") or "base").lower()

        # Check if user wants all 3 scenarios compared at once
        compare_all = any(
            kw in user_msg
            for kw in ["compare", "all scenarios", "three scenarios", "3 scenarios", "side by side", "all cases"]
        ) or scenario == "all"

        # Read custom overrides from slots
        remittance = parse_percent_or_decimal(tracker.get_slot("remittance_rate"), 1.0)
        displacement = parse_percent_or_decimal(tracker.get_slot("displacement_rate"), 0.30)
        discount_rate = parse_percent_or_decimal(tracker.get_slot("discount_rate"), 0.10)
        sales_mult = float(tracker.get_slot("sales_multiplier") or 1.0)
        opex_mult = float(tracker.get_slot("opex_multiplier") or 1.0)

        if compare_all:
            base = run_dcf_model(
                remittance_rate=1.0,
                displacement_rate=displacement,
                fx_growth=1.00,
                sales_multiplier=sales_mult,
                opex_multiplier=opex_mult,
                discount_rate=discount_rate,
            )
            downside = run_dcf_model(
                remittance_rate=0.80,
                displacement_rate=displacement,
                fx_growth=0.97,
                sales_multiplier=sales_mult,
                opex_multiplier=opex_mult,
                discount_rate=discount_rate,
            )
            upside = run_dcf_model(
                remittance_rate=1.0,
                displacement_rate=displacement,
                fx_growth=1.03,
                sales_multiplier=sales_mult,
                opex_multiplier=opex_mult,
                discount_rate=discount_rate,
            )

            report = (
                f"**MekongFresh 3-Scenario Comparison** "
                f"*(Displacement: {displacement*100:.0f}% | Discount Rate: {discount_rate*100:.1f}%)*\n\n"
                f"| Scenario | Remittance | FX Trend | Subsidiary NPV (USD) | Parent NPV (VND) | Verdict |\n"
                f"| :--- | :---: | :---: | :---: | :---: | :--- |\n"
                f"| **Base Case** | 100% | Fixed 25,000 | ${base['sub_npv_usd']:,.0f} | **{base['parent_npv_bil']:.2f}B VND** | {'✅ Positive' if base['parent_npv_vnd'] > 0 else '❌ Negative'} |\n"
                f"| **Downside** | 80% (Y5 rel.) | -3%/yr ($0.97^t$) | ${downside['sub_npv_usd']:,.0f} | **{downside['parent_npv_bil']:.2f}B VND** | {'✅ Positive' if downside['parent_npv_vnd'] > 0 else '❌ Negative'} |\n"
                f"| **Upside** | 100% | +3%/yr ($1.03^t$) | ${upside['sub_npv_usd']:,.0f} | **{upside['parent_npv_bil']:.2f}B VND** | {'✅ Positive' if upside['parent_npv_vnd'] > 0 else '❌ Negative'} |\n\n"
                f"**Key Takeaway:** Moving from Base to Downside shifts Parent NPV by "
                f"**{(downside['parent_npv_bil'] - base['parent_npv_bil']):+.2f}B VND** due to FX depreciation and 20% retained cash drag.\n"
                f"_Ask me to adjust any parameter (e.g., 'what if discount rate is 14%' or 'what if sales drop 20%')._"
            )
            dispatcher.utter_message(text=report)
            return []

        # Single scenario mode (with user overrides respected!)
        if scenario == "downside":
            # Only default remittance to 0.80 if user didn't explicitly set another value
            if tracker.get_slot("remittance_rate") is None:
                remittance = 0.80
            fx_growth = 0.97
        elif scenario == "upside":
            fx_growth = 1.03
        else:
            scenario = "base"
            fx_growth = 1.00

        res = run_dcf_model(
            remittance_rate=remittance,
            displacement_rate=displacement,
            fx_growth=fx_growth,
            sales_multiplier=sales_mult,
            opex_multiplier=opex_mult,
            discount_rate=discount_rate,
        )

        yearly_lines = [
            f"• **Y{row['year']}:** Sub OCF `${row['sub_ocf']:,.0f}` → Parent `{row['parent_vnd']/1e9:.2f}B VND` *(FX {row['fx']:,.0f})*"
            for row in res["yearly"]
        ]

        verdict = "POSITIVE (Value-Creating)" if res["parent_npv_vnd"] > 0 else "NEGATIVE (Value-Destroying)"
        report = (
            f"**Scenario:** `{scenario.upper()}` | **Remittance:** `{remittance*100:.0f}%` | "
            f"**Displacement:** `{displacement*100:.0f}%` | **Discount Rate:** `{discount_rate*100:.1f}%`\n"
            + "\n".join(yearly_lines)
            + f"\n\n• **Subsidiary NPV (USD):** `${res['sub_npv_usd']:,.0f}`\n"
            + f"• **Parent NPV (VND):** `{res['parent_npv_vnd']:,.0f} VND` (**{res['parent_npv_bil']:.2f} Billion VND**)\n"
            + f"• **Decision Signal:** **{verdict}**\n\n"
            + "_Tip: Say **'compare all scenarios'** for a side-by-side table, or **'reset'** to clear custom overrides._"
        )

        dispatcher.utter_message(text=report)
        return []


class ActionResetParameters(Action):
    def name(self) -> Text:
        return "action_reset_parameters"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:
        dispatcher.utter_message(
            text="All parameters have been reset to the MekongFresh **Base Case** defaults (100% remittance, 30% displacement, 10% discount rate, FX 25,000)."
        )
        return [
            SlotSet("scenario", "base"),
            SlotSet("remittance_rate", None),
            SlotSet("displacement_rate", 0.30),
            SlotSet("discount_rate", 0.10),
            SlotSet("sales_multiplier", 1.0),
            SlotSet("opex_multiplier", 1.0),
        ]


class ActionAuditAssumptions(Action):
    def name(self) -> Text:
        return "action_audit_assumptions"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:
        msg = (
            "**Critical Unverified Assumptions to Investigate (MekongFresh Case):**\n"
            "1. **Unconfirmed Off-Take Agreements:** Two key buyers only signed non-binding expressions of interest.\n"
            "2. **Vietnam Sales Cannibalization:** 30% of Vietnam exports displace existing MFV domestic revenue.\n"
            "3. **Tax & QIP Status:** Cambodian 20% corporate tax and 5% withholding tax are illustrative; check QIP tax holiday eligibility.\n"
            "4. **Underlying Currency Exposure:** Farm-gate mango purchases involve KHR/USD fluctuations even though the model reports in USD.\n"
            "5. **Discount Rate:** 10% reflects MFV's Vietnam cost of capital and does not yet add a Cambodian country-risk premium."
        )
        dispatcher.utter_message(text=msg)
        return []
    
    