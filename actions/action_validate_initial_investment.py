
from typing import Any, Dict, List, Text

from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher


class ActionValidateInitialInvestment(Action):
    def name(self) -> Text:
        return "action_validate_initial_investment"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:

        total = tracker.get_slot("initial_investment")
        working_capital = tracker.get_slot("working_capital")

        # Validate that both values were collected.
        if total is None or working_capital is None:
            dispatcher.utter_message(
                text=(
                    "I still need both the total investment "
                    "and working capital before I can validate "
                    "the investment breakdown."
                )
            )
            return []

        try:
            total = float(total)
            working_capital = float(working_capital)
        except (TypeError, ValueError):
            dispatcher.utter_message(
                text="Please provide both amounts as valid numbers."
            )
            return []

        if total <= 0:
            dispatcher.utter_message(
                text="The total investment must be greater than zero."
            )
            return []

        if working_capital < 0 or working_capital > total:
            dispatcher.utter_message(
                text=(
                    "Working capital must be zero or greater "
                    "and cannot exceed the total investment. "
                    "Please review your figures."
                )
            )
            return []

        fixed_investment = total - working_capital

        dispatcher.utter_message(
            text=(
                "Initial investment check complete.\n\n"
                f"Total investment: USD {total:,.2f}\n"
                f"Initial working capital: USD {working_capital:,.2f}\n"
                f"Remaining investment: USD {fixed_investment:,.2f}\n\n"
                "Both components belong in the Year 0 cash outflow. "
                "The remaining investment is not automatically "
                "all depreciable: confirm which costs relate to "
                "depreciable assets before calculating depreciation."
            )
        )

        return []
