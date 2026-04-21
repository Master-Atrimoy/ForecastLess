
from __future__ import annotations

import streamlit as st

from weather_decision_assistant.agents.forecast_agent import ForecastAgent
from weather_decision_assistant.agents.generation_agent import GenerationAgent
from weather_decision_assistant.agents.orchestrator import WeatherDecisionOrchestrator
from weather_decision_assistant.agents.profile_agent import ProfileAgent
from weather_decision_assistant.agents.risk_agent import RiskAgent
from weather_decision_assistant.agents.translation_agent import TranslationAgent
from weather_decision_assistant.agents.verification_agent import VerificationAgent
from weather_decision_assistant.services.ollama_service import OllamaService
from weather_decision_assistant.services.weather_service import OpenMeteoService
from weather_decision_assistant.ui.charts import render_precip_chart
from weather_decision_assistant.ui.forms import render_request_form
from weather_decision_assistant.ui.map_picker import render_map_picker
from weather_decision_assistant.ui.renderers import render_decision, render_multilingual_output, render_verification
from weather_decision_assistant.utils.config_loader import load_config


def build_orchestrator() -> WeatherDecisionOrchestrator:
    config = load_config()
    weather_service = OpenMeteoService(config.weather, config.policy)
    ollama = OllamaService(config.llm)
    return WeatherDecisionOrchestrator(
        config=config,
        forecast_agent=ForecastAgent(weather_service),
        profile_agent=ProfileAgent(config.policy),
        risk_agent=RiskAgent(),
        generation_agent=GenerationAgent(ollama, config.prompts),
        translation_agent=TranslationAgent(ollama, config.prompts),
        verification_agent=VerificationAgent(),
    )


def _inject_css() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background:
                radial-gradient(circle at top left, rgba(80, 115, 255, 0.11), transparent 24%),
                radial-gradient(circle at 90% 0%, rgba(255, 75, 75, 0.07), transparent 18%),
                linear-gradient(180deg, #07101d 0%, #040913 100%);
        }
        .block-container {
            padding-top: 2.2rem;
            padding-bottom: 2rem;
            max-width: 1420px;
        }
        .hero-shell {
            padding: 1.35rem 1.35rem 1.2rem 1.35rem;
            border: 1px solid rgba(255,255,255,0.08);
            border-radius: 24px;
            background: linear-gradient(135deg, rgba(13,25,49,0.98), rgba(7,13,28,0.98));
            margin-bottom: 1rem;
            box-shadow: 0 20px 40px rgba(0,0,0,0.22);
        }
        .hero-grid {
            display: grid;
            grid-template-columns: minmax(0, 1.6fr) minmax(280px, 0.9fr);
            gap: 1rem;
            align-items: stretch;
        }
        .hero-topline {
            color: #7fb3ff;
            font-size: 0.74rem;
            font-weight: 800;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            margin-bottom: 0.55rem;
        }
        .hero-title {
            font-size: 2.35rem;
            line-height: 1.02;
            font-weight: 860;
            margin-bottom: 0.6rem;
            max-width: 780px;
        }
        .hero-subtitle {
            color: #c0cde3;
            font-size: 1rem;
            line-height: 1.55;
            max-width: 850px;
            margin-bottom: 0.95rem;
        }
        .hero-chip-row {
            display: flex;
            gap: 0.5rem;
            flex-wrap: wrap;
            margin-bottom: 0.15rem;
        }
        .hero-chip {
            border-radius: 999px;
            padding: 0.42rem 0.8rem;
            background: rgba(37, 63, 109, 0.38);
            border: 1px solid rgba(127,179,255,0.18);
            color: #eaf2ff;
            font-size: 0.82rem;
        }
        .hero-side {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 0.7rem;
        }
        .mini-stat, .surface-card, .placeholder-card, .location-chip, .request-summary-card {
            border-radius: 18px;
            border: 1px solid rgba(255,255,255,0.08);
            background: rgba(8, 17, 33, 0.78);
            box-shadow: 0 14px 28px rgba(0,0,0,0.16);
        }
        .mini-stat {
            padding: 0.9rem 0.95rem;
        }
        .mini-stat-label {
            color: #90a8cb;
            font-size: 0.76rem;
            margin-bottom: 0.2rem;
        }
        .mini-stat-value {
            color: #ffffff;
            font-size: 1.03rem;
            font-weight: 800;
        }
        .surface-card {
            padding: 1rem 1rem 0.95rem 1rem;
            margin-bottom: 0.85rem;
        }
        .section-kicker {
            color: #7fb3ff;
            font-size: 0.74rem;
            font-weight: 800;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            margin-bottom: 0.3rem;
        }
        .section-title {
            font-size: 1.12rem;
            font-weight: 800;
            margin-bottom: 0.15rem;
        }
        .section-subtitle {
            color: #aab8d3;
            font-size: 0.92rem;
            margin-bottom: 0.15rem;
        }
        .request-summary-card, .location-chip {
            padding: 0.9rem 1rem;
            color: #dfe9fb;
            line-height: 1.5;
        }
        .placeholder-card {
            min-height: 170px;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 1.1rem;
            color: #7fb3ff;
            text-align: center;
        }
        div[data-testid="stMetric"] {
            background: rgba(12, 24, 44, 0.64);
            border: 1px solid rgba(255,255,255,0.07);
            padding: 0.7rem 0.85rem;
            border-radius: 16px;
        }
        div[data-baseweb="select"] > div,
        .stTextInput > div > div > input,
        .stNumberInput > div > div > input {
            background: rgba(255,255,255,0.035);
        }
        @media (max-width: 980px) {
            .hero-grid { grid-template-columns: 1fr; }
            .hero-title { font-size: 1.95rem; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _render_hero() -> None:
    st.markdown(
        """
        <div class="hero-shell">
            <div class="hero-grid">
                <div>
                    <div class="hero-topline">Context-aware GenAI weather decision engine</div>
                    <div class="hero-title">ForecastLess</div>
                    <div class="hero-subtitle">
                        Practical weather decisions for real user intent — not generic forecast summaries.
                        Built around forecast retrieval, risk scoring, grounded generation, verification, and multilingual output.
                    </div>
                    <div class="hero-chip-row">
                        <span class="hero-chip">Forecast retrieval</span>
                        <span class="hero-chip">Risk scoring</span>
                        <span class="hero-chip">Pydantic-validated outputs</span>
                        <span class="hero-chip">Multilingual messaging</span>
                    </div>
                </div>
                <div class="hero-side">
                    <div class="mini-stat">
                        <div class="mini-stat-label">Project focus</div>
                        <div class="mini-stat-value">Decision-ready weather UX</div>
                    </div>
                    <div class="mini-stat">
                        <div class="mini-stat-label">Input modes</div>
                        <div class="mini-stat-value">Map + place + coordinates</div>
                    </div>
                    <div class="mini-stat">
                        <div class="mini-stat-label">Supported languages</div>
                        <div class="mini-stat-value">English · Hindi · Bengali</div>
                    </div>
                    <div class="mini-stat">
                        <div class="mini-stat-label">Core engine</div>
                        <div class="mini-stat-value">4-stage orchestration</div>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _section_card(kicker: str, title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="surface-card">
            <div class="section-kicker">{kicker}</div>
            <div class="section-title">{title}</div>
            <div class="section-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def run_app() -> None:
    st.set_page_config(page_title="ForecastLess", page_icon="🌦️", layout="wide")
    _inject_css()
    _render_hero()

    config = load_config()
    left, right = st.columns([0.95, 1.05], gap="large")

    with left:
        _section_card(
            "Location",
            "Pick the target place",
            "Click on the map or edit the coordinates. The app also resolves a readable place name.",
        )
        lat, lon, place_name = render_map_picker(
            default_lat=float(config.render.map.get("default_lat", 20.5937)),
            default_lon=float(config.render.map.get("default_lon", 78.9629)),
            zoom=int(config.render.map.get("default_zoom", 2)),
        )
        _section_card(
            "Decision setup",
            "Choose scenario, audience, and context",
            "Audience options react immediately to scenario changes, and only relevant context stays visible.",
        )
        request, run = render_request_form(lat, lon, place_name)

    with right:
        _section_card(
            "Decision workspace",
            "Generated recommendation and reasoning",
            "The report, chart, multilingual output, and verification signals appear here after generation.",
        )

    if run:
        orchestrator = build_orchestrator()
        try:
            with st.spinner("Running forecast retrieval, risk assessment, generation, and verification..."):
                response = orchestrator.run(request)
                st.session_state.last_response = response
        except Exception as exc:
            st.error(str(exc))
            st.stop()

    if "last_response" in st.session_state:
        with right:
            response = st.session_state.last_response
            render_decision(response)
            st.markdown("### Rain timeline")
            render_precip_chart(response.forecast_summary)
            render_multilingual_output(response)
            render_verification(response)
    else:
        with right:
            st.markdown(
                '<div class="placeholder-card">No run yet. Generate a decision to populate the dashboard with recommendation, risk score, weather rationale, translations, and verification output.</div>',
                unsafe_allow_html=True,
            )
