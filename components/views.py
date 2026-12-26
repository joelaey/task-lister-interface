"""My Tasks and History views using real session data only."""

from __future__ import annotations

import html

import streamlit as st

_PRIORITY_BADGE_CLS = {
    "High": "af-badge-high",
    "Medium": "af-badge-medium",
    "Low": "af-badge-low",
}


def _task_status(breakdown) -> tuple[str, str]:
    total = breakdown.step_count
    done = breakdown.completed_count
    if total == 0:
        return "No steps", "af-badge-neutral"
    if done == total:
        return "Completed", "af-badge-low"
    if done > 0:
        return "In progress", "af-badge-accent"
    return "Not started", "af-badge-neutral"


def _sync_entry_progress(entry: dict) -> None:
    task_id = entry["task_id"]
    breakdown = entry["breakdown"]
    for subtask in breakdown.subtasks:
        state_key = f"check_{task_id}_{subtask.index}"
        if state_key in st.session_state:
            subtask.done = bool(st.session_state[state_key])


def _render_empty_action(
    title: str,
    description: str,
    button_label: str,
    key: str,
    on_create_new,
) -> None:
    st.markdown(
        f"""
        <div class="af-empty">
          <div class="af-empty-title">{html.escape(title)}</div>
          <div class="af-empty-text">{html.escape(description)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)
    _, center, _ = st.columns([1.2, 1.0, 1.2])
    with center:
        st.button(
            button_label,
            type="primary",
            use_container_width=True,
            key=key,
            on_click=on_create_new,
        )


def _render_task_card(entry: dict, history_index: int, on_open_task, key_prefix: str) -> None:
    _sync_entry_progress(entry)
    breakdown = entry["breakdown"]
    title = html.escape(breakdown.title or entry.get("title") or "Task Breakdown")
    stamp = entry["created"].strftime("%d %b %Y · %H:%M")
    status_label, status_cls = _task_status(breakdown)
    pct = breakdown.progress_percent
    done = breakdown.completed_count
    total = breakdown.step_count
    done_cls = " done" if pct == 100 and total > 0 else ""

    meta_bits: list[str] = [f'<span class="af-badge {status_cls}">{status_label}</span>']
    if breakdown.priority in _PRIORITY_BADGE_CLS:
        meta_bits.append(
            f'<span class="af-badge {_PRIORITY_BADGE_CLS[breakdown.priority]}">{breakdown.priority}</span>'
        )
    if breakdown.deadline:
        meta_bits.append(f"<span>Due {html.escape(breakdown.deadline)}</span>")
    if breakdown.total_minutes > 0:
        meta_bits.append(f"<span>{breakdown.total_minutes} min</span>")
    meta_bits.append(f"<span>{html.escape(stamp)}</span>")

    progress_html = (
        f'<div class="af-mini-track"><div class="af-mini-fill{done_cls}" style="width:{pct}%"></div></div>'
        if total > 0
        else ""
    )
    progress_text = f"{done} / {total} completed ({pct}%)" if total > 0 else "0 steps"

    with st.container(border=True):
        info_col, action_col = st.columns([0.82, 0.18], gap="medium")
        with info_col:
            st.markdown(
                f"""
                <div class="af-list-title">{title}</div>
                <div class="af-list-meta">{"".join(meta_bits)}</div>
                {progress_html}
                <div class="af-meta-note">{progress_text}</div>
                """,
                unsafe_allow_html=True,
            )
        with action_col:
            st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)
            st.button(
                "Open",
                type="secondary",
                use_container_width=True,
                key=f"{key_prefix}_open_{history_index}",
                on_click=on_open_task,
                args=(history_index,),
            )


def render_my_tasks_view(on_open_task, on_create_new) -> None:
    """Display active and completed tasks generated during this session."""
    st.markdown(
        """
        <div class="af-page-header">
          <div class="af-kicker">Workspace</div>
          <h1 class="af-page-title">My <span class="af-page-title-serif">Tasks</span></h1>
          <p class="af-page-sub">Track and resume every academic task you have broken down in this session.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    history = st.session_state.get("history", [])
    if not history:
        _render_empty_action(
            title="No tasks yet",
            description="Describe your first academic assignment to turn it into a clear, actionable checklist.",
            button_label="Break Down My Task",
            key="btn_empty_create_my_tasks",
            on_create_new=on_create_new,
        )
        return

    filter_choice = st.radio(
        "Filter tasks",
        ["All", "In progress", "Completed"],
        horizontal=True,
        label_visibility="collapsed",
        key="my_tasks_filter",
    )

    filtered: list[tuple[int, dict]] = []
    for idx, entry in enumerate(history):
        _sync_entry_progress(entry)
        bd = entry["breakdown"]
        is_complete = bd.step_count > 0 and bd.completed_count == bd.step_count
        if filter_choice == "Completed" and not is_complete:
            continue
        if filter_choice == "In progress" and is_complete:
            continue
        filtered.append((idx, entry))

    if not filtered:
        st.markdown(
            """
            <div class="af-empty">
              <div class="af-empty-title">No tasks match this filter</div>
              <div class="af-empty-text">Switch the filter above to inspect your other tasks.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    for idx, entry in filtered:
        _render_task_card(entry, idx, on_open_task, key_prefix="mytask")


def render_history_view(on_open_task, on_create_new) -> None:
    """Display chronological history of real generated tasks."""
    st.markdown(
        """
        <div class="af-page-header">
          <div class="af-kicker">Archive</div>
          <h1 class="af-page-title">Task <span class="af-page-title-serif">History</span></h1>
          <p class="af-page-sub">Real task breakdowns created in this browser session.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    history = st.session_state.get("history", [])
    if not history:
        _render_empty_action(
            title="No history yet",
            description="Your generated task breakdowns will appear here automatically once you create one.",
            button_label="Break Down My Task",
            key="btn_empty_create_history",
            on_create_new=on_create_new,
        )
        return

    st.markdown(
        '<div class="af-section-header">'
        '<span class="af-section-title">Saved Breakdowns</span>'
        f'<span class="af-section-meta">{len(history)} total</span>'
        "</div>",
        unsafe_allow_html=True,
    )

    for idx, entry in enumerate(history):
        _render_task_card(entry, idx, on_open_task, key_prefix="hist")
