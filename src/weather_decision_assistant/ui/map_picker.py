
from __future__ import annotations

from functools import lru_cache

import folium
import requests
import streamlit as st
from streamlit_folium import st_folium


MAP_HEIGHT = 300


def _set_defaults(default_lat: float, default_lon: float) -> None:
    if "selected_lat" not in st.session_state:
        st.session_state.selected_lat = float(default_lat)
    if "selected_lon" not in st.session_state:
        st.session_state.selected_lon = float(default_lon)
    st.session_state.setdefault("selected_place_name", "Central India")


@lru_cache(maxsize=256)
def _reverse_geocode(lat: float, lon: float) -> str | None:
    try:
        response = requests.get(
            "https://nominatim.openstreetmap.org/reverse",
            params={"format": "jsonv2", "lat": lat, "lon": lon, "zoom": 10, "addressdetails": 1},
            headers={"User-Agent": "forecastless-weather-decision-assistant/1.0"},
            timeout=8,
        )
        response.raise_for_status()
        data = response.json()
    except Exception:
        return None

    address = data.get("address", {})
    ordered = [
        address.get("city"),
        address.get("town"),
        address.get("village"),
        address.get("county"),
        address.get("state"),
        address.get("country"),
    ]
    parts: list[str] = []
    for part in ordered:
        if part and part not in parts:
            parts.append(part)
    if parts:
        return ", ".join(parts[:3])
    return data.get("display_name")


def _update_place_name() -> None:
    place_name = _reverse_geocode(round(float(st.session_state.selected_lat), 4), round(float(st.session_state.selected_lon), 4))
    st.session_state.selected_place_name = place_name or "Selected coordinates"


def render_map_picker(default_lat: float, default_lon: float, zoom: int) -> tuple[float, float, str]:
    _set_defaults(default_lat, default_lon)
    _update_place_name()

    m = folium.Map(
        location=[st.session_state.selected_lat, st.session_state.selected_lon],
        zoom_start=zoom,
        control_scale=True,
        tiles="CartoDB positron",
    )

    folium.CircleMarker(
        location=[st.session_state.selected_lat, st.session_state.selected_lon],
        radius=11,
        weight=4,
        color="#ff4b4b",
        fill=True,
        fill_color="#ff6b6b",
        fill_opacity=0.98,
        tooltip=st.session_state.selected_place_name,
    ).add_to(m)

    folium.Circle(
        location=[st.session_state.selected_lat, st.session_state.selected_lon],
        radius=12000,
        weight=1,
        color="#ff4b4b",
        fill=True,
        fill_color="#ff4b4b",
        fill_opacity=0.08,
    ).add_to(m)

    map_data = st_folium(
        m,
        width=None,
        height=MAP_HEIGHT,
        returned_objects=["last_clicked"],
        key="forecastless_map",
    )

    clicked = map_data.get("last_clicked") if map_data else None
    if clicked:
        new_lat = round(float(clicked["lat"]), 6)
        new_lon = round(float(clicked["lng"]), 6)
        if new_lat != round(float(st.session_state.selected_lat), 6) or new_lon != round(float(st.session_state.selected_lon), 6):
            st.session_state.selected_lat = new_lat
            st.session_state.selected_lon = new_lon
            st.session_state.lat_input = new_lat
            st.session_state.lon_input = new_lon
            _update_place_name()
            st.rerun()

    coord_left, coord_right = st.columns(2)
    with coord_left:
        lat_value = st.number_input(
            "Latitude",
            min_value=-90.0,
            max_value=90.0,
            value=float(st.session_state.selected_lat),
            step=0.0001,
            format="%.6f",
            key="lat_input",
        )
    with coord_right:
        lon_value = st.number_input(
            "Longitude",
            min_value=-180.0,
            max_value=180.0,
            value=float(st.session_state.selected_lon),
            step=0.0001,
            format="%.6f",
            key="lon_input",
        )

    if (
        round(float(st.session_state.selected_lat), 6) != round(float(lat_value), 6)
        or round(float(st.session_state.selected_lon), 6) != round(float(lon_value), 6)
    ):
        st.session_state.selected_lat = round(float(lat_value), 6)
        st.session_state.selected_lon = round(float(lon_value), 6)
        _update_place_name()

    st.markdown(
        f"""
        <div class="location-chip">
            <strong>Resolved place</strong><br/>
            {st.session_state.selected_place_name}<br/>
            <span style="color:#a9bbd8;">{st.session_state.selected_lat:.4f}, {st.session_state.selected_lon:.4f}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    return float(st.session_state.selected_lat), float(st.session_state.selected_lon), str(st.session_state.selected_place_name)
