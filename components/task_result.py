"""Premium dark task breakdown overview, recommendation, exports, and raw output."""

from __future__ import annotations

import html

import streamlit as st

from core.output_parser import TaskBreakdown
from utils.export import (
    breakdown_to_json,
    breakdown_to_markdown,
    breakdown_to_text,
    export_filename,
)

_PRIORITY_BADGES = {
    "High": '<span class="af-badge af-badge-high">High Priority</span>',
    "Medium": '<span class="af-badge af-badge-medium">Medium Priority</span>',
    "Low": '<span class="af-badge af-badge-low">Low Priority</span>',
}


def render_overview(breakdown: TaskBreakdown) -> None:
    """Render Task Overview card containing only fields returned by the API."""
    title = html.escape(breakdown.title or "Task Breakdown")

    summary_html = (
        f'<p class="af-overview-summary">{html.escape(breakdown.summary)}</p>'
        if breakdown.summary
        else ""
    )

    meta_items: list[str] = []
    if breakdown.priority in _PRIORITY_BADGES:
        meta_items.append(_PRIORITY_BADGES[breakdown.priority])
    if breakdown.deadline:
        meta_items.append(
            f'<span class="af-meta-pill">Deadline <b>{html.escape(breakdown.deadline)}</b></span>'
        )
    if breakdown.total_minutes > 0:
        meta_items.append(
            f'<span class="af-meta-pill">Estimated <b>{breakdown.total_minutes} min</b></span>'
        )
    if breakdown.step_count > 0:
        meta_items.append(
            f'<span class="af-meta-pill">Steps <b>{breakdown.step_count}</b></span>'
        )

    meta_html = f'<div class="af-meta-row">{"".join(meta_items)}</div>' if meta_items else ""

    duration_note = ""
    if (
        breakdown.total_minutes > 0
        and breakdown.total_step_minutes > 0
        and breakdown.total_minutes != breakdown.total_step_minutes
    ):
        duration_note = (
            f'<div class="af-meta-note">'
            f"Combined subtask duration: {breakdown.total_step_minutes} min.</div>"
        )

    st.markdown('<div class="af-kicker" style="margin-top:1.75rem">Breakdown</div>', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="af-card">
          <h2 class="af-overview-title">{title}</h2>
          {summary_html}
          {meta_html}
          {duration_note}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_encouragement(breakdown: TaskBreakdown) -> None:
    """Display AI recommendation/encouragement only when returned by the model."""
    if not breakdown.encouragement:
        return
    st.markdown(
        f"""
        <div class="af-rec">
          <div class="af-rec-label">AI Recommendation</div>
          <div class="af-rec-text">{html.escape(breakdown.encouragement)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_exports(breakdown: TaskBreakdown, source_input: str) -> None:
    """Render minimal export bar for JSON, Markdown, and plain text."""
    st.markdown(
        '<div class="af-section-header">'
        '<span class="af-section-title">Export Plan</span>'
        "</div>",
        unsafe_allow_html=True,
    )

    json_data = breakdown_to_json(breakdown, source_input)
    markdown_data = breakdown_to_markdown(breakdown, source_input)
    text_data = breakdown_to_text(breakdown, source_input)

    col_json, col_md, col_txt = st.columns(3, gap="small")
    with col_json:
        st.download_button(
            "Download JSON",
            data=json_data,
            file_name=export_filename("task-lister", "json"),
            mime="application/json",
            use_container_width=True,
            key="dl_json",
        )
    with col_md:
        st.download_button(
            "Download Markdown",
            data=markdown_data,
            file_name=export_filename("task-lister", "md"),
            mime="text/markdown",
            use_container_width=True,
            key="dl_md",
        )
    with col_txt:
        st.download_button(
            "Download TXT",
            data=text_data,
            file_name=export_filename("task-lister", "txt"),
            mime="text/plain",
            use_container_width=True,
            key="dl_txt",
        )


def render_raw_output(breakdown: TaskBreakdown) -> None:
    """Collapsible raw output inspector for debugging."""
    st.markdown('<div style="height:10px"></div>', unsafe_allow_html=True)
    with st.expander("Raw model output"):
        if breakdown.warnings:
            for warning in breakdown.warnings:
                st.warning(warning, icon="⚠️")
        if breakdown.extra_fields:
            st.caption("Additional API fields:")
            st.json(breakdown.extra_fields)
        st.code(breakdown.raw or "(empty)", language="text")
