
import json
from pathlib import Path
from typing import Any, Dict, List, Text

from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher


class ActionGetInvestmentStatistics(Action):

    def name(self) -> Text:
        return "action_get_investment_statistics"

    def run(
        self,
        dispatcher: CollectingDispatcher,
        tracker: Tracker,
        domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:

        # Load investment data
        project_root = Path(__file__).resolve().parent.parent
        knowledge_file = project_root / "knowledge" / "investment.json"

        try:
            with knowledge_file.open("r", encoding="utf-8") as file:
                data = json.load(file)

        except (FileNotFoundError, json.JSONDecodeError, OSError) as error:
            dispatcher.utter_message(
                text=f"Could not load investment data: {error}"
            )
            return []

        vietnam = data.get("vietnam_to_cambodia", {})
        cambodia = data.get("cambodia_to_vietnam", {})

        vietnam_projects = vietnam.get("projects", 0)
        vietnam_capital = vietnam.get("registered_capital_usd", 0)

        cambodia_projects = cambodia.get("projects", 0)
        cambodia_capital = cambodia.get("registered_capital_usd", 0)

        sectors = vietnam.get("sectors", [])

        source_url = vietnam.get(
            "source_url", "Source not provided"
        )

        data_note = data.get(
            "data_note",
            "Data accuracy has not been independently verified."
        )

        # Read the user's latest question
        question = (
            tracker.latest_message.get("text", "") or ""
        ).lower()

        def format_usd(amount):
            return f"${amount:,.0f}"

        # Common source and data note
        footer = (
            f"\n\n**Data note:** {data_note}"
            f"\n\n**Source:** {source_url}"
        )

        # 1. Check for unavailable year-specific information
        if "2026" in question or "2025" in question:

            response = (
                "I don't currently have verified investment "
                "statistics for the year you requested. "
                "My knowledge base contains the supplied "
                "investment figures, but does not establish "
                "that they are 2026 or 2025 figures."
                + footer
            )

        # 2. Compare both investment directions
        elif any(word in question for word in [
            "compare", "comparison", "difference",
            "both countries", "bilateral"
        ]):

            response = (
                "**Cambodia–Vietnam Investment Comparison**\n\n"
                "**Vietnamese investment in Cambodia**\n"
                f"- Projects: {vietnam_projects:,}\n"
                f"- Registered capital: {format_usd(vietnam_capital)}\n\n"
                "**Cambodian investment in Vietnam**\n"
                f"- Projects: {cambodia_projects:,}\n"
                f"- Registered capital: {format_usd(cambodia_capital)}\n\n"
                "**Analysis:** Based on the supplied figures, "
                "Vietnamese investment in Cambodia is higher "
                "in both project count and registered capital."
                + footer
            )

        # 3. Questions about investment sectors
        elif any(word in question for word in [
            "sector", "industry", "industries",
            "business areas", "what areas"
        ]):

            sector_list = "\n".join(
                f"- {sector}" for sector in sectors
            )

            response = (
                "**Vietnamese Investment Sectors in Cambodia**\n\n"
                f"{sector_list}"
                + footer
            )

        # 4. Cambodian investment in Vietnam
        elif (
            "cambodia" in question
            and "vietnam" in question
            and any(word in question for word in [
                "invest", "investment", "capital", "projects"
            ])
            and (
                "in vietnam" in question
                or "to vietnam" in question
                or "cambodian investment" in question
            )
        ):

            response = (
                "**Cambodian Investment in Vietnam**\n\n"
                f"- Projects: {cambodia_projects:,}\n"
                f"- Registered capital: "
                f"{format_usd(cambodia_capital)}"
                + footer
            )

        # 5. Vietnamese investment in Cambodia
        elif (
            "vietnam" in question
            and "cambodia" in question
            and any(word in question for word in [
                "invest", "investment", "capital", "projects"
            ])
        ):

            response = (
                "**Vietnamese Investment in Cambodia**\n\n"
                f"- Projects: {vietnam_projects:,}\n"
                f"- Registered capital: "
                f"{format_usd(vietnam_capital)}\n"
                f"- Main sectors: {', '.join(sectors)}"
                + footer
            )

        # 6. Unknown investment question
        else:
            response = (
                "I can help with Cambodia–Vietnam investment "
                "statistics. Could you clarify whether you want "
                "investment amounts, project counts, sectors, "
                "or a comparison?"
            )

        dispatcher.utter_message(text=response)

        return []
