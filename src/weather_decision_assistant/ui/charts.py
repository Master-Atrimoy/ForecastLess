from __future__ import annotations
import pandas as pd
import altair as alt
import streamlit as st
from weather_decision_assistant.schemas.domain import ForecastSummary


def render_precip_chart(summary: ForecastSummary) -> None:
    df = pd.DataFrame([
        {"time": p.time_iso, "precipitation_mm": p.precipitation_mm, "probability": p.precipitation_probability}
        for p in summary.points
    ])
    if df.empty:
        st.info("No hourly points available for the selected time window.")
        return
    chart = alt.Chart(df).mark_bar().encode(
        x=alt.X("time:N", title="Hour"),
        y=alt.Y("precipitation_mm:Q", title="Precipitation (mm)"),
        tooltip=["time", "precipitation_mm", "probability"],
    ).properties(height=260)
    st.altair_chart(chart, use_container_width=True)
