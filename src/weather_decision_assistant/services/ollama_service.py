from __future__ import annotations
import json
from typing import Any, Dict, Type, TypeVar
import requests
from requests.exceptions import ConnectionError, ReadTimeout, RequestException
from pydantic import BaseModel
from weather_decision_assistant.schemas.config import LLMConfig

T = TypeVar("T", bound=BaseModel)


class OllamaService:
    def __init__(self, config: LLMConfig) -> None:
        self.config = config
        self.session = requests.Session()

    def generate_structured(self, prompt: str, schema_model: Type[T], translation: bool = False) -> tuple[T, Dict[str, Any]]:
        url = str(self.config.base_url).rstrip("/") + "/api/generate"
        payload = {
            "model": self.config.translation_model if translation else self.config.model,
            "prompt": prompt,
            "system": self.config.system_prompt_translation if translation else self.config.system_prompt_generation,
            "stream": False,
            "format": schema_model.model_json_schema(),
            "options": {
                "temperature": self.config.temperature,
                "top_p": self.config.top_p,
            },
        }
        try:
            response = self.session.post(url, json=payload, timeout=(10, self.config.timeout_seconds))
            response.raise_for_status()
        except ReadTimeout as exc:
            raise RuntimeError("Ollama timed out. Warm the model first or increase timeout_seconds.") from exc
        except ConnectionError as exc:
            raise RuntimeError("Could not connect to Ollama. Check that Ollama is running.") from exc
        except RequestException as exc:
            raise RuntimeError(f"Ollama request failed: {exc}") from exc

        body = response.json()
        raw_text = body.get("response", "").strip()
        if not raw_text:
            raise RuntimeError(f"Empty Ollama response: {body}")
        try:
            parsed = schema_model.model_validate_json(raw_text)
        except Exception:
            parsed = schema_model.model_validate(json.loads(self._extract_json(raw_text)))
        return parsed, body

    @staticmethod
    def _extract_json(raw_text: str) -> str:
        start = raw_text.find("{")
        end = raw_text.rfind("}")
        if start == -1 or end == -1 or end <= start:
            raise ValueError(f"No valid JSON object found in model output: {raw_text}")
        return raw_text[start:end+1]
