from __future__ import annotations
from datetime import datetime
import requests
from requests import RequestException
from weather_decision_assistant.schemas.config import WeatherConfig, PolicyConfig
from weather_decision_assistant.schemas.domain import ForecastPoint, ForecastSummary, TimeWindowType


class OpenMeteoService:
    def __init__(self, config: WeatherConfig, policy: PolicyConfig) -> None:
        self.config = config
        self.policy = policy
        self.session = requests.Session()

    def fetch_summary(self, lat: float, lon: float, time_window: TimeWindowType) -> ForecastSummary:
        params = {
            "latitude": lat,
            "longitude": lon,
            "hourly": ",".join(self.config.hourly_variables),
            "forecast_days": self.config.forecast_days,
            "timezone": "auto",
        }
        try:
            resp = self.session.get(str(self.config.base_url), params=params, timeout=(10, self.config.request_timeout_seconds))
            resp.raise_for_status()
        except RequestException as exc:
            raise RuntimeError(f"Open-Meteo request failed: {exc}") from exc
        data = resp.json()
        hourly = data.get("hourly", {})
        points = self._slice_points(hourly, time_window)
        peak = max((p.precipitation_mm for p in points), default=0.0)
        total = round(sum(p.precipitation_mm for p in points), 2)
        concern_hours = [p.time_iso for p in points if p.precipitation_mm >= max(peak * 0.7, 2.5)]
        return ForecastSummary(
            latitude=float(data.get("latitude", lat)),
            longitude=float(data.get("longitude", lon)),
            timezone=str(data.get("timezone", "auto")),
            selected_window=time_window,
            points=points,
            peak_precipitation_mm=round(peak, 2),
            total_precipitation_mm=total,
            dominant_intensity_band=self._band_for_peak(peak),
            concern_hours=concern_hours,
        )

    def _slice_points(self, hourly: dict, time_window: TimeWindowType) -> list[ForecastPoint]:
        times = hourly.get("time", [])
        precip = hourly.get("precipitation", [])
        prob = hourly.get("precipitation_probability", [None] * len(times))
        rain = hourly.get("rain", [0] * len(times))
        showers = hourly.get("showers", [0] * len(times))
        codes = hourly.get("weather_code", [None] * len(times))
        now = datetime.now()
        if time_window == "now":
            start, count = 0, 1
        elif time_window == "next_3h":
            start, count = 0, 3
        elif time_window == "next_6h":
            start, count = 0, 6
        else:
            indices = [i for i, t in enumerate(times) if 6 <= datetime.fromisoformat(t).hour <= 11]
            start = indices[0] if indices else 0
            count = len(indices) if indices else 6
        selected = []
        for i in range(start, min(start + count, len(times))):
            selected.append(ForecastPoint(
                time_iso=times[i],
                precipitation_mm=float(precip[i] or 0),
                precipitation_probability=(None if prob[i] is None else float(prob[i])),
                rain_mm=float(rain[i] or 0),
                showers_mm=float(showers[i] or 0),
                weather_code=codes[i],
            ))
        return selected

    def _band_for_peak(self, peak: float) -> str:
        for name, band in self.policy.intensity_bands.items():
            if band["min_mm_per_hr"] <= peak <= band["max_mm_per_hr"]:
                return name
        return "none"
