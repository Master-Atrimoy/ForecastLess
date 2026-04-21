from __future__ import annotations
from weather_decision_assistant.prompts.builders import build_generation_prompt
from weather_decision_assistant.schemas.config import PromptConfig
from weather_decision_assistant.schemas.domain import AlertRequest, AudienceProfile, DecisionAssessment, ForecastSummary, LocalizedContent
from weather_decision_assistant.services.ollama_service import OllamaService


class GenerationAgent:
    def __init__(self, ollama: OllamaService, prompt_config: PromptConfig) -> None:
        self.ollama = ollama
        self.prompt_config = prompt_config

    def run(
        self,
        request: AlertRequest,
        forecast_summary: ForecastSummary,
        audience_profile: AudienceProfile,
        decision_assessment: DecisionAssessment,
        retry_feedback: str | None = None,
    ) -> tuple[LocalizedContent, dict, str]:
        prompt = build_generation_prompt(
            request=request,
            forecast_summary=forecast_summary,
            audience_profile=audience_profile,
            decision_assessment=decision_assessment,
            prompt_config=self.prompt_config,
            retry_feedback=retry_feedback,
        )
        content, raw = self.ollama.generate_structured(prompt, LocalizedContent)
        return content, raw, prompt
