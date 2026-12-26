"""Precision-aligned minimal-to-detailed hover top navigation bar."""

from __future__ import annotations

import html

import streamlit as st

from core.api_client import check_api_health, get_public_config_info

NAV_ITEMS = (
    ("dashboard", "Dashboard"),
    ("breakdown", "Breakdown"),
    ("my_tasks", "My Tasks"),
    ("history", "History"),
)

_STATUS_META = {
    "online": ("Online", "af-status-online"),
    "offline": ("Offline", "af-status-offline"),
    "error": ("Error", "af-status-error"),
    "unconfigured": ("Setup", "af-status-unconfigured"),
}


def _get_cached_health(*, force_refresh: bool = False) -> dict:
    """Cache API health status in session state to avoid polling on every rerun."""
    if force_refresh or "api_health" not in st.session_state:
        st.session_state["api_health"] = check_api_health()
    return st.session_state["api_health"]


def render_top_nav(active_page: str, on_navigate) -> None:
    """Render flat precision navbar: minimal at rest, rich details on hover."""
    health = _get_cached_health(force_refresh=False)
    config_info = get_public_config_info()
    status_key = health.get("status", "error")
    status_label, status_cls = _STATUS_META.get(status_key, _STATUS_META["error"])

    host = health.get("host") or config_info.get("host") or "Not configured"
    latency = f"{health['latency_ms']} ms" if health.get("latency_ms") is not None else "—"
    checked_at = health.get("checked_at") or "—"
    message = health.get("message") or ""

    task_count = len(st.session_state.get("history", []))

    with st.container(key="top_nav_bar"):
        cols = st.columns(
            [1.4, 0.9, 0.95, 0.95, 0.85, 0.95, 0.35],
            gap="small",
            vertical_alignment="center",
        )

        # 1. Brand (minimal at rest -> reveals monospace subtitle on hover)
        with cols[0]:
            st.markdown(
                """
                <div class="af-brand">
                  <span class="af-brand-dot"></span>
                  <span class="af-brand-name">Task Lister</span>
                  <span class="af-brand-tag">AI PLANNER</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # 2..5. Flat nav items (minimal text at rest -> numbered pill on hover)
        for col, (page_key, label) in zip(cols[1:5], NAV_ITEMS):
            display = (
                f"{label} ({task_count})"
                if page_key == "my_tasks" and task_count > 0
                else label
            )
            is_active = active_page == page_key
            with col:
                st.button(
                    display,
                    type="primary" if is_active else "secondary",
                    key=f"nav_{page_key}",
                    on_click=on_navigate,
                    args=(page_key,),
                )

        # 6. Status pill (compact dot+label at rest -> detailed telemetry popover on hover)
        with cols[5]:
            st.markdown(
                f"""
                <div class="af-status-wrap">
                  <span class="af-status-pill {status_cls}">
                    <span class="af-status-dot"></span>
                    <span>{html.escape(status_label)}</span>
                  </span>
                  <div class="af-status-popover">
                    <div class="af-pop-head">
                      <span class="af-pop-title">API TELEMETRY</span>
                      <span class="af-pop-badge {status_cls}">{html.escape(status_label.upper())}</span>
                    </div>
                    <div class="af-pop-row"><span>Host</span><b>{html.escape(host)}</b></div>
                    <div class="af-pop-row"><span>Latency</span><b>{html.escape(latency)}</b></div>
                    <div class="af-pop-row"><span>Checked</span><b>{html.escape(checked_at)}</b></div>
                    <div class="af-pop-msg">{html.escape(message)}</div>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # 7. Refresh button (aligned on exact same 34px axis)
        with cols[6]:
            if st.button(
                "↻",
                type="secondary",
                key="btn_check_api_health",
                help="Re-check API status",
            ):
                _get_cached_health(force_refresh=True)
                st.rerun()
