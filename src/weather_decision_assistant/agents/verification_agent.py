from __future__ import annotations
from weather_decision_assistant.schemas.domain import DecisionAssessment, ForecastSummary, LocalizedContent, VerificationStatus


class VerificationAgent:
    def verify_generation(self, content: LocalizedContent, decision: DecisionAssessment, forecast: ForecastSummary) -> VerificationStatus:
        notes: list[str] = []
        grounded = True
        if content.language != "en":
            notes.append("Primary generation should be English.")
            grounded = False
        if decision.risk_level not in content.short_summary.lower() and decision.risk_level not in content.detailed_message.lower():
            notes.append("Risk wording is not explicit in the generated message.")
        if str(int(round(forecast.peak_precipitation_mm))) not in content.detailed_message and f"{forecast.peak_precipitation_mm:.1f}" not in content.detailed_message:
            notes.append("Peak rainfall value not surfaced in the detailed message.")
        if len(content.action_items) < 2:
            notes.append("Not enough action items.")
            grounded = False
        return VerificationStatus(
            is_grounded=grounded,
            is_schema_valid=True,
            used_fallback=False,
            notes=notes,
        )
