from __future__ import annotations

import json

from weather_decision_assistant.schemas.config import PromptConfig
from weather_decision_assistant.schemas.domain import (
    AlertRequest,
    AudienceProfile,
    DecisionAssessment,
    ForecastSummary,
    LocalizedContent,
)


def build_generation_prompt(
    request: AlertRequest,
    forecast_summary: ForecastSummary,
    audience_profile: AudienceProfile,
    decision_assessment: DecisionAssessment,
    prompt_config: PromptConfig,
    retry_feedback: str | None = None,
) -> str:
    payload = {
        "request": request.model_dump(),
        "forecast_summary": forecast_summary.model_dump(),
        "audience_profile": audience_profile.model_dump(),
        "decision_assessment": decision_assessment.model_dump(),
        "generation_rules": prompt_config.generation,
    }
    instructions = [
        "Create one practical decision message in English.",
        "Set `language` to `en`.",
        "Write for the specified audience and scenario.",
        "Use only the supplied forecast and decision facts.",
        "Return only JSON matching the schema.",
        "Keep the wording clear and useful.",
    ]
    if retry_feedback:
        instructions.append(f"Repair this issue from a previous attempt: {retry_feedback}")
    return "\n".join(instructions) + "\n\nSTRUCTURED_INPUT\n" + json.dumps(payload, indent=2)


def build_translation_prompt(content: LocalizedContent, target_language: str, prompt_config: PromptConfig) -> str:
    extra_notes = []
    if target_language == "hi":
        extra_notes.append(str(prompt_config.translation.get("hindi_note", "")))
    if target_language == "bn":
        extra_notes.append(str(prompt_config.translation.get("bengali_note", "")))
    payload = {
        "target_language": target_language,
        "content": content.model_dump(),
        "translation_rules": prompt_config.translation,
    }
    instructions = [
        "Translate the supplied English weather decision content into the target language.",
        f"Set `language` to `{target_language}`.",
        "Preserve meaning exactly.",
        "Keep all action items and reasoning points.",
        "Return only JSON matching the schema.",
    ] + [n for n in extra_notes if n]
    return "\n".join(instructions) + "\n\nSTRUCTURED_INPUT\n" + json.dumps(payload, indent=2, ensure_ascii=False)
