from __future__ import annotations
from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field, ConfigDict

ScenarioType = Literal["commute", "cycling", "farming", "school", "event", "flood_watch"]
AudienceType = Literal[
    "office_worker", "student", "delivery_worker",
    "commuter_cyclist", "recreational_cyclist",
    "farmer", "agronomist",
    "parent", "school_admin",
    "event_organizer", "event_attendee",
    "resident", "ward_officer",
]
LanguageCode = Literal["en", "hi", "bn"]
TimeWindowType = Literal["now", "next_3h", "next_6h", "tomorrow_morning"]
RiskLevel = Literal["low", "medium", "high", "severe"]
RecommendationType = Literal["go", "caution", "delay", "avoid", "monitor"]


class Coordinates(BaseModel):
    lat: float = Field(..., ge=-90, le=90)
    lon: float = Field(..., ge=-180, le=180)


class CommuteContext(BaseModel):
    transport_mode: str = "public_transport"
    urgency: str = "normal"


class CyclingContext(BaseModel):
    ride_type: str = "commute"


class FarmingContext(BaseModel):
    crop_type: str = "general crop"
    irrigation_planned: bool = False
    spraying_planned: bool = False
    field_sensitivity: str = "medium"


class SchoolContext(BaseModel):
    child_age_group: str = "school-age"
    travel_mode: str = "walk"


class EventContext(BaseModel):
    event_type: str = "outdoor"
    crowd_size: int = 50


class FloodWatchContext(BaseModel):
    low_lying_area: bool = False
    drainage_sensitivity: str = "medium"


class ScenarioContext(BaseModel):
    commute: Optional[CommuteContext] = None
    cycling: Optional[CyclingContext] = None
    farming: Optional[FarmingContext] = None
    school: Optional[SchoolContext] = None
    event: Optional[EventContext] = None
    flood_watch: Optional[FloodWatchContext] = None


class AlertRequest(BaseModel):
    location: Coordinates
    scenario: ScenarioType
    audience: AudienceType
    time_window: TimeWindowType
    primary_language: LanguageCode = "en"
    additional_languages: List[LanguageCode] = Field(default_factory=list)
    show_all_translations: bool = False
    context: ScenarioContext = Field(default_factory=ScenarioContext)


class ForecastPoint(BaseModel):
    time_iso: str
    precipitation_mm: float = 0.0
    precipitation_probability: Optional[float] = None
    rain_mm: float = 0.0
    showers_mm: float = 0.0
    weather_code: Optional[int] = None


class ForecastSummary(BaseModel):
    latitude: float
    longitude: float
    timezone: str
    selected_window: TimeWindowType
    points: List[ForecastPoint]
    peak_precipitation_mm: float
    total_precipitation_mm: float
    dominant_intensity_band: str
    concern_hours: List[str] = Field(default_factory=list)


class AudienceProfile(BaseModel):
    scenario: ScenarioType
    audience: AudienceType
    title: str
    concerns: List[str]
    thresholds: Dict[str, float]
    action_text: Dict[str, str]


class DecisionReason(BaseModel):
    code: str
    message: str


class DecisionAssessment(BaseModel):
    risk_score: int = Field(..., ge=0, le=100)
    risk_level: RiskLevel
    recommendation_type: RecommendationType
    rationale: List[DecisionReason]
    scenario_impacts: List[str]
    action_items: List[str]


class LocalizedContent(BaseModel):
    model_config = ConfigDict(extra="forbid")
    language: LanguageCode
    headline: str
    short_summary: str
    detailed_message: str
    action_items: List[str]
    reasoning: List[str]


class MultilingualDecisionOutput(BaseModel):
    primary_language: LanguageCode
    outputs: Dict[LanguageCode, LocalizedContent]


class VerificationStatus(BaseModel):
    is_grounded: bool
    is_schema_valid: bool
    used_fallback: bool
    notes: List[str] = Field(default_factory=list)


class AlertResponse(BaseModel):
    request: AlertRequest
    forecast_summary: ForecastSummary
    audience_profile: AudienceProfile
    decision_assessment: DecisionAssessment
    multilingual_output: MultilingualDecisionOutput
    verification: VerificationStatus
