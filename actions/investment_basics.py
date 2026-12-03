
from typing import Any, Dict, List, Text

from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher


class ActionInvestmentBasics(Action):
    def name(self) -> Text:
        return "action_investment_basics"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:

        message = (tracker.latest_message.get("text") or "").lower()

        # Identify the main topic of the user's question.
        if any(word in message for word in [
            "tax", "taxation", "taxes", "double tax"
        ]):
            response = (
                "Cross-border investment may involve corporate "
                "income tax, withholding tax, and tax treaty rules. "
                "The applicable treatment depends on the countries, "
                "business structure, and transaction. Verify current "
                "requirements with the relevant tax authorities "
                "or a qualified tax professional."
            )

        elif any(word in message for word in [
            "currency", "exchange rate", "usd", "vnd", "riel"
        ]):
            response = (
                "Currency risk can affect Cambodia–Vietnam "
                "investments. Consider the currencies used for "
                "investment, operating expenses, revenue, and "
                "repatriated profits. Exchange rates and conversion "
                "fees can change, so verify current rates with "
                "your financial institution."
            )

        elif any(word in message for word in [
            "law", "legal", "regulation", "ownership",
            "license", "licensing", "registration"
        ]):
            response = (
                "Cross-border investment may require company "
                "registration, investment approvals, sector-specific "
                "licenses, and compliance with foreign ownership "
                "rules. Requirements differ between Cambodia and "
                "Vietnam and depend on the industry. Check the "
                "current official rules before investing."
            )

        elif any(word in message for word in [
            "risk", "complication", "challenge", "problem"
        ]):
            response = (
                "Key risks in Cambodia–Vietnam cross-border "
                "investment include regulatory differences, "
                "currency fluctuations, taxation, banking and "
                "payment costs, documentation, and political or "
                "commercial uncertainty. The main risks depend "
                "on the investment sector and business model."
            )

        else:
            response = (
                "I can help you understand Cambodia–Vietnam "
                "investment basics, including legal requirements, "
                "tax considerations, currency risk, and cross-border "
                "business challenges. Which industry are you "
                "interested in, and which country will you invest in?"
            )

        dispatcher.utter_message(text=response)

        return []
