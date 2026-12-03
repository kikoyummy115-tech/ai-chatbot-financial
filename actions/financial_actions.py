from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import SlotSet
import math
from actions.investment_calculations import calculate_npv


def parse_number(value):
    if value is None:
        raise ValueError("A required financial input is missing.")

    cleaned = str(value).replace(",", "").strip()

    number = float(cleaned)

    if not math.isfinite(number):
        raise ValueError("Enter a valid finite number.")

    return number


class ActionCalculateInvestmentAppraisal(Action):

    def name(self):
        return "action_calculate_investment_appraisal"

    def run(self, dispatcher, tracker, domain):

        try:
            investment = parse_number(
                tracker.get_slot("initial_investment")
            )

            revenue = parse_number(
                tracker.get_slot("annual_revenue")
            )

            operating_cost = parse_number(
                tracker.get_slot("annual_operating_cost")
            )

            years = int(
                parse_number(tracker.get_slot("project_years"))
            )

            if investment <= 0 or years <= 0:
                raise ValueError(
                    "Investment and project duration must be positive."
                )

            if revenue < 0 or operating_cost < 0:
                raise ValueError(
                    "Revenue and costs cannot be negative."
                )

            annual_cash_flow = revenue - operating_cost

            cash_flows = [annual_cash_flow] * years

            npv = calculate_npv(
                initial_investment=investment,
                cash_flows=cash_flows,
                discount_rate=0.10
            )

            dispatcher.utter_message(
                text=(
                    f"Estimated NPV: ${npv:,.2f}\n"
                    f"Annual operating cash flow: "
                    f"${annual_cash_flow:,.2f}"
                )
            )

            return [SlotSet("investment_npv", npv)]

        except (ValueError, TypeError) as error:

            dispatcher.utter_message(
                text=f"I could not complete the calculation: {error}"
            )

            return []