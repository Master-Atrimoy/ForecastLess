from __future__ import annotations
from weather_decision_assistant.schemas.domain import AudienceProfile, DecisionAssessment, DecisionReason, ForecastSummary


class RiskAgent:
    def run(self, forecast: ForecastSummary, profile: AudienceProfile) -> DecisionAssessment:
        peak = forecast.peak_precipitation_mm
        total = forecast.total_precipitation_mm
        thresholds = profile.thresholds

        if peak >= thresholds["severe"]:
            level = "severe"
            recommendation_type = "avoid" if profile.scenario != "flood_watch" else "monitor"
            base_score = 90
        elif peak >= thresholds["high"]:
            level = "high"
            recommendation_type = "delay"
            base_score = 75
        elif peak >= thresholds["medium"]:
            level = "medium"
            recommendation_type = "caution"
            base_score = 50
        elif peak >= thresholds["low"]:
            level = "low"
            recommendation_type = "go"
            base_score = 20
        else:
            level = "low"
            recommendation_type = "go"
            base_score = 5

        extra = min(int(total * 1.2), 10)
        risk_score = max(0, min(100, base_score + extra))
        rationale = [
            DecisionReason(code="peak_rain", message=f"Peak rainfall in the selected window is {peak:.1f} mm/hr."),
            DecisionReason(code="total_rain", message=f"Total expected rainfall in the selected window is {total:.1f} mm."),
            DecisionReason(code="audience_fit", message=f"This matters for {profile.audience.replace('_', ' ')} because of {', '.join(profile.concerns[:2])}."),
        ]
        impacts = [
            f"Dominant rain band is {forecast.dominant_intensity_band}.",
            f"Main concerns: {', '.join(profile.concerns[:3])}.",
        ]
        action_seed = profile.action_text[level]
        actions = [
            action_seed,
            f"Watch the highest-risk hours: {', '.join(forecast.concern_hours[:3]) if forecast.concern_hours else 'no clear peak hours'}.",
            "Use waterproofing or route changes if you must continue.",
        ]
        return DecisionAssessment(
            risk_score=risk_score,
            risk_level=level,
            recommendation_type=recommendation_type,
            rationale=rationale,
            scenario_impacts=impacts,
            action_items=actions,
        )
