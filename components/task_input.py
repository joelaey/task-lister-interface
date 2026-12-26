"""Focused, distraction-free task input workspace."""

from __future__ import annotations

import streamlit as st

TASK_PLACEHOLDER = (
    "Example: I need to write an AI research paper with 10 journal references by Friday..."
)

#: UI label -> internal priority value (default empty to never fabricate priority).
PRIORITY_LABELS = {
    "Not specified": "",
    "High": "High",
    "Medium": "Medium",
    "Low": "Low",
    "Tidak ditentukan": "",
    "Tinggi": "High",
    "Sedang": "Medium",
    "Rendah": "Low",
}
PRIORITY_CHOICES = ["Not specified", "High", "Medium", "Low"]


def render_task_input(*, is_generating: bool = False) -> dict:
    """Render a direct, single-focus task input card."""
    with st.container(key="breakdown_input_card", border=True):
        task_text = st.text_area(
            "Task description",
            placeholder=TASK_PLACEHOLDER,
            height=132,
            key="task_text",
            label_visibility="collapsed",
            disabled=is_generating,
        )

        # Keep restored Indonesian priority labels compatible with selectbox choices.
        current_prio = st.session_state.get("priority_choice", "Not specified")
        if current_prio not in PRIORITY_CHOICES:
            st.session_state["priority_choice"] = {
                "Tidak ditentukan": "Not specified",
                "Tinggi": "High",
                "Sedang": "Medium",
                "Rendah": "Low",
            }.get(current_prio, "Not specified")

        char_count = len((task_text or "").strip())
        char_hint = f"{char_count} characters" if char_count > 0 else "Plain language works best"
        st.markdown(
            f"""
            <div class="af-input-foot">
              <span>Describe the deliverable, constraints, or deadline in one go.</span>
              <span class="af-input-mono-count">{char_hint}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.expander("Add deadline or priority (optional)", expanded=False):
            left, right = st.columns([1.4, 1.0], gap="medium")
            with left:
                deadline = st.text_input(
                    "Deadline",
                    placeholder="e.g., Friday, Dec 25, 2026",
                    key="deadline",
                    disabled=is_generating,
                )
            with right:
                priority_choice = st.selectbox(
                    "Priority",
                    PRIORITY_CHOICES,
                    key="priority_choice",
                    disabled=is_generating,
                )

        button_label = "Generating breakdown..." if is_generating else "Generate Task Breakdown →"
        submitted = st.button(
            button_label,
            type="primary",
            use_container_width=True,
            key="btn_analyze",
            disabled=is_generating,
        )

    return {
        "task_text": task_text or "",
        "deadline": (deadline or "").strip(),
        "priority": PRIORITY_LABELS.get(priority_choice, ""),
        "submitted": submitted,
    }
