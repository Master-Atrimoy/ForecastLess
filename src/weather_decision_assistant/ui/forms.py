
from __future__ import annotations

import streamlit as st

from weather_decision_assistant.schemas.domain import AlertRequest, Coordinates, ScenarioContext

SCENARIO_AUDIENCES = {
    "commute": ["office_worker", "student", "delivery_worker"],
    "cycling": ["commuter_cyclist", "recreational_cyclist"],
    "farming": ["farmer", "agronomist"],
    "school": ["parent", "school_admin"],
    "event": ["event_organizer", "event_attendee"],
    "flood_watch": ["resident", "ward_officer"],
}

SCENARIO_HELP = {
    "commute": "Daily movement decisions like leave now, delay, or carry protection.",
    "cycling": "Evaluate comfort, exposure, and road disruption for a ride window.",
    "farming": "Adjust field work, spraying, irrigation, and runoff-sensitive tasks.",
    "school": "Plan around child movement, school transport, and pickup/drop timing.",
    "event": "Check if the weather threatens turnout, setup, or venue plans.",
    "flood_watch": "Monitor vulnerable zones where rainfall accumulation matters more.",
}

TIME_WINDOW_HELP = {
    "now": "Immediate weather call",
    "next_3h": "Short near-term planning",
    "next_6h": "Half-day planning",
    "tomorrow_morning": "Next-day morning prep",
}

LANGUAGE_LABELS = {"en": "English", "hi": "Hindi", "bn": "Bengali"}


def _label(value: str) -> str:
    return value.replace("_", " ").title()


def _context_summary(scenario: str, context_payload: dict) -> str:
    section = context_payload.get(scenario, {})
    if not section:
        return "Default context"
    parts: list[str] = []
    for key, value in section.items():
        pretty_key = _label(key)
        pretty_value = _label(str(value)) if isinstance(value, str) else ("Yes" if value else "No") if isinstance(value, bool) else str(value)
        parts.append(f"{pretty_key}: {pretty_value}")
    return " · ".join(parts)


def _ensure_state() -> None:
    defaults = {
        "scenario_key": "commute",
        "audience_key": "office_worker",
        "time_window_key": "now",
        "primary_lang_key": "en",
        "show_all_key": True,
        "extra_langs_key": [],
        "commute_transport_mode": "walk",
        "commute_urgency": "normal",
        "cycling_ride_type": "commute",
        "farming_crop_type": "rice",
        "farming_irrigation_planned": False,
        "farming_spraying_planned": False,
        "farming_field_sensitivity": "medium",
        "school_child_age_group": "primary",
        "school_travel_mode": "walk",
        "event_event_type": "outdoor",
        "event_crowd_size": 100,
        "flood_low_lying_area": False,
        "flood_drainage_sensitivity": "medium",
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def _sync_audience_to_scenario() -> None:
    scenario = st.session_state.get("scenario_key", "commute")
    allowed = SCENARIO_AUDIENCES[scenario]
    current = st.session_state.get("audience_key")
    if current not in allowed:
        st.session_state["audience_key"] = allowed[0]


def _build_context_payload(scenario: str) -> dict:
    if scenario == "commute":
        return {
            "commute": {
                "transport_mode": st.session_state.get("commute_transport_mode", "walk"),
                "urgency": st.session_state.get("commute_urgency", "normal"),
            }
        }
    if scenario == "cycling":
        return {
            "cycling": {
                "ride_type": st.session_state.get("cycling_ride_type", "commute"),
            }
        }
    if scenario == "farming":
        return {
            "farming": {
                "crop_type": st.session_state.get("farming_crop_type", "rice"),
                "irrigation_planned": st.session_state.get("farming_irrigation_planned", False),
                "spraying_planned": st.session_state.get("farming_spraying_planned", False),
                "field_sensitivity": st.session_state.get("farming_field_sensitivity", "medium"),
            }
        }
    if scenario == "school":
        return {
            "school": {
                "child_age_group": st.session_state.get("school_child_age_group", "primary"),
                "travel_mode": st.session_state.get("school_travel_mode", "walk"),
            }
        }
    if scenario == "event":
        return {
            "event": {
                "event_type": st.session_state.get("event_event_type", "outdoor"),
                "crowd_size": st.session_state.get("event_crowd_size", 100),
            }
        }
    return {
        "flood_watch": {
            "low_lying_area": st.session_state.get("flood_low_lying_area", False),
            "drainage_sensitivity": st.session_state.get("flood_drainage_sensitivity", "medium"),
        }
    }


def render_request_form(lat: float, lon: float, place_name: str | None = None) -> tuple[AlertRequest, bool]:
    _ensure_state()
    _sync_audience_to_scenario()

    scenario = st.selectbox(
        "Scenario",
        list(SCENARIO_AUDIENCES.keys()),
        key="scenario_key",
        format_func=_label,
        on_change=_sync_audience_to_scenario,
        help="Scenario changes the available audiences and context controls.",
    )
    st.caption(SCENARIO_HELP[scenario])

    c1, c2 = st.columns(2)
    with c1:
        audience = st.selectbox(
            "Audience",
            SCENARIO_AUDIENCES[scenario],
            key="audience_key",
            format_func=_label,
            help="This stays in sync with the selected scenario.",
        )
    with c2:
        time_window = st.selectbox(
            "Time window",
            ["now", "next_3h", "next_6h", "tomorrow_morning"],
            key="time_window_key",
            format_func=_label,
        )
    st.caption(TIME_WINDOW_HELP[time_window])

    c3, c4 = st.columns([1.05, 0.95])
    with c3:
        primary_lang_code = st.selectbox(
            "Primary language",
            ["en", "hi", "bn"],
            key="primary_lang_key",
            format_func=lambda x: LANGUAGE_LABELS[x],
        )
    with c4:
        show_all_translations = st.toggle(
            "Return all translations",
            key="show_all_key",
            help="When enabled, English, Hindi, and Bengali are all returned together.",
        )

    location_display = place_name or "Selected coordinates"
    st.markdown(
        f"""
        <div class="location-chip">
            <strong>Selected location</strong><br/>
            {location_display}<br/>
            <span style="color:#a9bbd8;">{lat:.4f}, {lon:.4f}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    context_tab, translations_tab = st.tabs(["Relevant context", "Language options"])

    with context_tab:
        if scenario == "commute":
            cc1, cc2 = st.columns(2)
            with cc1:
                st.segmented_control(
                    "Transport mode",
                    ["walk", "bike", "car", "public_transport"],
                    key="commute_transport_mode",
                    selection_mode="single",
                    default=st.session_state.get("commute_transport_mode", "walk"),
                )
            with cc2:
                st.segmented_control(
                    "Urgency",
                    ["normal", "urgent"],
                    key="commute_urgency",
                    selection_mode="single",
                    default=st.session_state.get("commute_urgency", "normal"),
                )

        elif scenario == "cycling":
            st.segmented_control(
                "Ride type",
                ["commute", "training", "recreation"],
                key="cycling_ride_type",
                selection_mode="single",
                default=st.session_state.get("cycling_ride_type", "commute"),
            )

        elif scenario == "farming":
            cc1, cc2 = st.columns(2)
            with cc1:
                st.text_input("Crop type", key="farming_crop_type")
                st.selectbox(
                    "Field sensitivity",
                    ["low", "medium", "high"],
                    key="farming_field_sensitivity",
                )
            with cc2:
                st.toggle("Irrigation planned", key="farming_irrigation_planned")
                st.toggle("Spraying planned", key="farming_spraying_planned")

        elif scenario == "school":
            cc1, cc2 = st.columns(2)
            with cc1:
                st.selectbox(
                    "Child age group",
                    ["primary", "middle_school", "high_school"],
                    key="school_child_age_group",
                )
            with cc2:
                st.segmented_control(
                    "Travel mode",
                    ["walk", "cycle", "car", "school_bus"],
                    key="school_travel_mode",
                    selection_mode="single",
                    default=st.session_state.get("school_travel_mode", "walk"),
                )

        elif scenario == "event":
            cc1, cc2 = st.columns(2)
            with cc1:
                st.segmented_control(
                    "Event type",
                    ["indoor", "outdoor"],
                    key="event_event_type",
                    selection_mode="single",
                    default=st.session_state.get("event_event_type", "outdoor"),
                )
            with cc2:
                st.slider("Crowd size", min_value=10, max_value=5000, step=10, key="event_crowd_size")

        elif scenario == "flood_watch":
            cc1, cc2 = st.columns(2)
            with cc1:
                st.toggle("Low-lying area", key="flood_low_lying_area")
            with cc2:
                st.selectbox(
                    "Drainage sensitivity",
                    ["low", "medium", "high"],
                    key="flood_drainage_sensitivity",
                )

    with translations_tab:
        if show_all_translations:
            st.info("This run will return English, Hindi, and Bengali together.")
            additional_languages = [lang for lang in ["en", "hi", "bn"] if lang != primary_lang_code]
        else:
            additional_languages = st.multiselect(
                "Optional extra languages",
                [lang for lang in ["en", "hi", "bn"] if lang != primary_lang_code],
                key="extra_langs_key",
                format_func=lambda x: LANGUAGE_LABELS[x],
                default=st.session_state.get("extra_langs_key", []),
            )

    context_payload = _build_context_payload(scenario)

    st.markdown(
        f"""
        <div class="request-summary-card">
            <strong>Request preview</strong><br/>
            {_label(scenario)} for {_label(audience)} · {_label(time_window)} · {LANGUAGE_LABELS[primary_lang_code]}<br/>
            {location_display}<br/>
            <span style="color:#b6c4de;">{_context_summary(scenario, context_payload)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    run = st.button("Generate decision", type="primary", use_container_width=True)

    context = ScenarioContext.model_validate(context_payload)
    request = AlertRequest(
        location=Coordinates(lat=lat, lon=lon),
        scenario=scenario,
        audience=audience,
        time_window=time_window,
        primary_language=primary_lang_code,
        additional_languages=additional_languages,
        show_all_translations=show_all_translations,
        context=context,
    )
    return request, run
