from __future__ import annotations
from weather_decision_assistant.prompts.builders import build_translation_prompt
from weather_decision_assistant.schemas.config import PromptConfig
from weather_decision_assistant.schemas.domain import LocalizedContent
from weather_decision_assistant.services.ollama_service import OllamaService


class TranslationAgent:
    def __init__(self, ollama: OllamaService, prompt_config: PromptConfig) -> None:
        self.ollama = ollama
        self.prompt_config = prompt_config

    def run(self, english_content: LocalizedContent, target_language: str) -> tuple[LocalizedContent, dict]:
        prompt = build_translation_prompt(english_content, target_language, self.prompt_config)
        return self.ollama.generate_structured(prompt, LocalizedContent, translation=True)
