from __future__ import annotations

import streamlit as st

from weather_decision_assistant.schemas.domain import AlertResponse

LANG_LABELS = {"en": "English", "hi": "हिन्दी", "bn": "বাংলা"}
RISK_EMOJI = {"low": "🟢", "medium": "🟡", "high": "🟠", "severe": "🔴"}
RECOMMENDATION_BADGE = {
    "go": "✅ Go",
    "caution": "⚠️ Caution",
    "delay": "🕒 Delay",
    "avoid": "⛔ Avoid",
    "monitor": "👀 Monitor",
}


def _pretty(value: str) -> str:
    return value.replace("_", " ").title()


def render_decision(response: AlertResponse) -> None:
    decision = response.decision_assessment
    forecast = response.forecast_summary
    place_name = st.session_state.get("selected_place_name", "Selected coordinates")

    st.markdown("## Decision report")

    row1_col1, row1_col2 = st.columns(2, gap="large")
    row2_col1, row2_col2 = st.columns(2, gap="large")
    row1_col1.metric("Recommendation", RECOMMENDATION_BADGE.get(decision.recommendation_type, decision.recommendation_type.title()))
    row1_col2.metric("Risk score", f"{decision.risk_score}/100")
    row2_col1.metric("Risk level", f"{RISK_EMOJI.get(decision.risk_level, '')} {_pretty(decision.risk_level)}")
    row2_col2.metric("Peak rain", f"{forecast.peak_precipitation_mm:.1f} mm/hr")

    st.caption(
        f"Location: {place_name} · {forecast.latitude:.4f}, {forecast.longitude:.4f} · "
        f"Scenario: {_pretty(response.request.scenario)} · "
        f"Audience: {_pretty(response.request.audience)} · Window: {_pretty(response.request.time_window)} · "
        f"Timezone: {forecast.timezone}"
    )

    overview_tab, reasoning_tab, actions_tab = st.tabs(["Overview", "Why this call", "Action checklist"])

    with overview_tab:
        c1, c2 = st.columns([1.1, 0.9], gap="large")
        with c1:
            st.markdown("### Decision snapshot")
            st.write(response.multilingual_output.outputs[response.multilingual_output.primary_language].short_summary)
            st.markdown("### Weather summary")
            st.markdown(
                "\n".join(
                    [
                        f"- Dominant intensity band: {_pretty(forecast.dominant_intensity_band)}",
                        f"- Total precipitation: {forecast.total_precipitation_mm:.1f} mm",
                        f"- Peak precipitation: {forecast.peak_precipitation_mm:.1f} mm/hr",
                    ]
                )
            )
        with c2:
            st.markdown("### Concern hours")
            if forecast.concern_hours:
                st.markdown("\n".join(f"- {item}" for item in forecast.concern_hours))
            else:
                st.markdown("- No major concern hours flagged in the selected window.")

    with reasoning_tab:
        left, right = st.columns(2, gap="large")
        with left:
            st.markdown("### Why the engine reached this call")
            for reason in decision.rationale:
                st.markdown(f"- {reason.message}")
        with right:
            st.markdown("### Scenario impacts")
            if decision.scenario_impacts:
                for item in decision.scenario_impacts:
                    st.markdown(f"- {item}")
            else:
                st.markdown("- No extra scenario-specific impacts were produced.")

    with actions_tab:
        st.markdown("### Action checklist")
        for item in decision.action_items:
            st.markdown(f"- {item}")


def render_multilingual_output(response: AlertResponse) -> None:
    st.markdown("## Multilingual output")
    outputs = response.multilingual_output.outputs
    order = [response.multilingual_output.primary_language] + [x for x in outputs.keys() if x != response.multilingual_output.primary_language]
    selected_langs = [lang for lang in order if lang in outputs]
    tabs = st.tabs([LANG_LABELS.get(lang, lang) for lang in selected_langs])

    for tab, lang in zip(tabs, selected_langs):
        content = outputs[lang]
        with tab:
            st.subheader(content.headline)
            st.write(content.short_summary)
            st.write(content.detailed_message)

            c1, c2 = st.columns(2, gap="large")
            with c1:
                st.markdown("**Recommended actions**")
                for item in content.action_items:
                    st.markdown(f"- {item}")
            with c2:
                st.markdown("**Reasoning**")
                for item in content.reasoning:
                    st.markdown(f"- {item}")


def render_verification(response: AlertResponse) -> None:
    with st.expander("Verification and diagnostics"):
        c1, c2, c3 = st.columns(3)
        c1.write(f"Grounded: {'Yes' if response.verification.is_grounded else 'No'}")
        c2.write(f"Schema valid: {'Yes' if response.verification.is_schema_valid else 'No'}")
        c3.write(f"Fallback used: {'Yes' if response.verification.used_fallback else 'No'}")
        if response.verification.notes:
            st.markdown("**Notes**")
            for note in response.verification.notes:
                st.markdown(f"- {note}")
