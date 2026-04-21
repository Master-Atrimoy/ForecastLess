# 🌧️ ForecastLess

ForecastLess is a context-aware GenAI weather decision engine built with Streamlit, Open-Meteo, Hydra, Pydantic, and local LLMs via Ollama.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35%2B-red?logo=streamlit)
![Ollama](https://img.shields.io/badge/Ollama-local-black)
![Pydantic](https://img.shields.io/badge/Pydantic-v2-green)
![Hydra](https://img.shields.io/badge/Hydra-config-orange)
![Open-Meteo](https://img.shields.io/badge/Open--Meteo-weather%20API-blue)
![License](https://img.shields.io/badge/license-MIT-lightgrey)

---

## Why ForecastLess?

Traditional weather apps provide forecasts.
ForecastLess provides **decisions**.

Instead of asking:

> "Will it rain?"

ForecastLess answers:

> "Should I commute? Should I spray crops? Should I delay?"

It translates raw weather signals into **context-aware, actionable guidance** tailored to user intent.

---

## What it does

ForecastLess transforms raw weather data into **decision-ready guidance**.

Given a location, scenario, and context, it generates:

- Go / No-Go recommendations
- Risk scores and severity levels
- Scenario-specific reasoning (e.g., commute safety, crop spraying timing)
- Actionable checklists
- Multilingual outputs for accessibility

It bridges the gap between **weather signals → real-world decisions**.

---

## What makes this different?

- Not a chatbot → A decision engine
- Not forecast display → Scenario-driven reasoning
- Not generic LLM output → Schema-validated + explainable
- Works fully locally → No external LLM dependency
- Designed as a production-style GenAI pipeline, not a demo chatbot

---

## Pipeline

1. **Forecast retrieval** from Open-Meteo based on user-selected coordinates and time window
2. **Risk assessment** using scenario-specific thresholds and rule-based scoring
3. **Decision generation** through a local LLM via Ollama
4. **Verification** to keep outputs grounded and schema-valid
5. **Multilingual rendering** in English, Hindi, and Bengali

---

## How it works (quick view)

User Input (location + scenario + context)
→ Weather Data (Open-Meteo)
→ Risk Scoring (rules + thresholds)
→ LLM Reasoning (Ollama)
→ Verification (schema + consistency checks)
→ Final Decision Report (UI)

---

## System Architecture

ForecastLess follows a multi-stage decision pipeline:

1. Forecast Retrieval → Structured weather data ingestion
2. Risk Assessment → Scenario-aware scoring (commute, farming, etc.)
3. Decision Generation → LLM-based reasoning (Ollama, local models)
4. Verification Layer → Consistency + sanity checks

All outputs are schema-validated via Pydantic before rendering.

---

## Example Use Case

**Scenario:** Farming (Rice)
**Context:** Spraying planned, low field sensitivity

**Output:**

- Recommendation: Go
- Risk Score: 5/100
- Insight: Light rainfall expected, minimal disruption
- Action: Safe window for spraying before peak rain hours

ForecastLess converts forecast noise into **clear decisions**.

---

## UX highlights

- Map-based coordinate selection
- Compact form layout with scenario-specific context
- Request preview before generation
- Decision dashboard with metrics, rationale, checklist, rain timeline, and translations
- Reliable map marker rendering using vector layers (Streamlit + Folium compatible)

---

## Run locally

```bash
ollama serve
ollama pull <model>

pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Project structure

```text
src/weather_decision_assistant/
├── agents/
├── prompts/
├── schemas/
├── services/
├── ui/
└── utils/
```

## Notes

- Local LLM generation uses Ollama and the model configured under `configs/llm/ollama.yaml`
- Weather data comes from Open-Meteo
- Hydra config composition is used through the app's config loader
