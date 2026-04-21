from __future__ import annotations
from weather_decision_assistant.services.weather_service import OpenMeteoService
from weather_decision_assistant.schemas.domain import AlertRequest, ForecastSummary


class ForecastAgent:
    def __init__(self, weather_service: OpenMeteoService) -> None:
        self.weather_service = weather_service

    def run(self, request: AlertRequest) -> ForecastSummary:
        return self.weather_service.fetch_summary(
            lat=request.location.lat,
            lon=request.location.lon,
            time_window=request.time_window,
        )
