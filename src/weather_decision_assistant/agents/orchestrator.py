from __future__ import annotations
from weather_decision_assistant.agents.forecast_agent import ForecastAgent
from weather_decision_assistant.agents.profile_agent import ProfileAgent
from weather_decision_assistant.agents.risk_agent import RiskAgent
from weather_decision_assistant.agents.generation_agent import GenerationAgent
from weather_decision_assistant.agents.translation_agent import TranslationAgent
from weather_decision_assistant.agents.verification_agent import VerificationAgent
from weather_decision_assistant.schemas.config import RootConfig
from weather_decision_assistant.schemas.domain import AlertRequest, AlertResponse, MultilingualDecisionOutput, VerificationStatus


class WeatherDecisionOrchestrator:
    def __init__(
        self,
        config: RootConfig,
        forecast_agent: ForecastAgent,
        profile_agent: ProfileAgent,
        risk_agent: RiskAgent,
        generation_agent: GenerationAgent,
        translation_agent: TranslationAgent,
        verification_agent: VerificationAgent,
    ) -> None:
        self.config = config
        self.forecast_agent = forecast_agent
        self.profile_agent = profile_agent
        self.risk_agent = risk_agent
        self.generation_agent = generation_agent
        self.translation_agent = translation_agent
        self.verification_agent = verification_agent

    def run(self, request: AlertRequest) -> AlertResponse:
        forecast = self.forecast_agent.run(request)
        profile = self.profile_agent.run(request)
        decision = self.risk_agent.run(forecast, profile)

        english_content = None
        last_verification = None
        feedback = None
        for _ in range(self.config.app.max_retry_attempts):
            english_content, _, _ = self.generation_agent.run(request, forecast, profile, decision, feedback)
            last_verification = self.verification_agent.verify_generation(english_content, decision, forecast)
            if last_verification.is_grounded:
                break
            feedback = "; ".join(last_verification.notes) or "Please make the message more grounded and explicit."

        if english_content is None:
            raise RuntimeError("Generation failed before producing any content.")

        outputs = {"en": english_content}
        used_fallback = False
        notes = list(last_verification.notes if last_verification else [])
        target_languages = set(request.additional_languages)
        if request.primary_language != "en":
            target_languages.add(request.primary_language)
        for lang in target_languages:
            try:
                translated, _ = self.translation_agent.run(english_content, lang)
                outputs[lang] = translated
            except Exception as exc:
                used_fallback = True
                notes.append(f"Translation failed for {lang}: {exc}. English kept as fallback.")

        verification = VerificationStatus(
            is_grounded=bool(last_verification.is_grounded if last_verification else False),
            is_schema_valid=True,
            used_fallback=used_fallback,
            notes=notes,
        )

        multilingual_output = MultilingualDecisionOutput(
            primary_language=request.primary_language,
            outputs=outputs,
        )
        return AlertResponse(
            request=request,
            forecast_summary=forecast,
            audience_profile=profile,
            decision_assessment=decision,
            multilingual_output=multilingual_output,
            verification=verification,
        )
