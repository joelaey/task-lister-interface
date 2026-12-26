"""Interactive dark subtask checklist."""

from __future__ import annotations

import html

import streamlit as st

from core.output_parser import TaskBreakdown


def render_checklist(breakdown: TaskBreakdown, task_id: str) -> None:
    """Render each subtask as a distinct interactive dark checklist card."""
    st.markdown(
        '<div class="af-section-header">'
        '<span class="af-section-title">Subtask Checklist</span>'
        f'<span class="af-section-meta">{breakdown.completed_count} of {breakdown.step_count} completed</span>'
        "</div>",
        unsafe_allow_html=True,
    )

    for subtask in breakdown.subtasks:
        state_key = f"check_{task_id}_{subtask.index}"
        if state_key not in st.session_state:
            st.session_state[state_key] = subtask.done

        with st.container(key=f"subtask_card_{task_id}_{subtask.index}", border=True):
            check_col, content_col = st.columns(
                [0.055, 0.945],
                gap="small",
                vertical_alignment="top",
            )
            with check_col:
                checked = st.checkbox(
                    f"Complete step {subtask.index}",
                    key=state_key,
                    label_visibility="collapsed",
                )
            with content_col:
                done_cls = " done" if checked else ""
                desc_html = (
                    f'<div class="af-subtask-desc{done_cls}">{html.escape(subtask.description)}</div>'
                    if subtask.description
                    else ""
                )
                duration_html = (
                    f'<span class="af-subtask-duration{done_cls}">{subtask.minutes} min</span>'
                    if subtask.minutes > 0
                    else ""
                )
                num_label = f"{subtask.index:02d}"
                st.markdown(
                    f"""
                    <div class="af-subtask-row">
                      <div class="af-subtask-main">
                        <div class="af-subtask-head">
                          <span class="af-subtask-num{done_cls}">{num_label}</span>
                          <div class="af-subtask-title{done_cls}">{html.escape(subtask.text)}</div>
                        </div>
                        {desc_html}
                      </div>
                      {duration_html}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        subtask.done = bool(checked)
