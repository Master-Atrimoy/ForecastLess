from __future__ import annotations
from typing import Any, Dict, List
from pydantic import BaseModel, Field, HttpUrl


class AppConfig(BaseModel):
    app_name: str
    max_retry_attempts: int = 2
    supported_languages: List[str] = Field(default_factory=lambda: ["en", "hi", "bn"])
    default_primary_language: str = "en"
    fallback_language: str = "en"


class LLMConfig(BaseModel):
    base_url: HttpUrl
    model: str
    translation_model: str
    timeout_seconds: int = 180
    temperature: float = 0.1
    top_p: float = 0.9
    system_prompt_generation: str
    system_prompt_translation: str


class WeatherConfig(BaseModel):
    base_url: HttpUrl
    forecast_days: int = 2
    hourly_variables: List[str]
    request_timeout_seconds: int = 45


class PolicyConfig(BaseModel):
    intensity_bands: Dict[str, Dict[str, Any]]
    scenario_profiles: Dict[str, Dict[str, Any]]
    audience_rules: Dict[str, Dict[str, Any]]


class PromptConfig(BaseModel):
    generation: Dict[str, Any] = Field(default_factory=dict)
    translation: Dict[str, Any] = Field(default_factory=dict)


class RenderConfig(BaseModel):
    show_debug: bool = False
    map: Dict[str, Any] = Field(default_factory=dict)


class RootConfig(BaseModel):
    app: AppConfig
    llm: LLMConfig
    weather: WeatherConfig
    policy: PolicyConfig
    prompts: PromptConfig
    render: RenderConfig
