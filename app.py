"""Task Lister — Premium Dark AI Academic Productivity Platform.

Pages:
- dashboard: Cinematic hero + How It Works
- breakdown: Dedicated task input workspace + AI task breakdown results
- my_tasks: Active & completed tasks from this session
- history: Chronological archive of generated task breakdowns
"""

from __future__ import annotations

from datetime import datetime

import streamlit as st

from components.hero import render_hero, render_how_it_works
from components.progress import render_progress
from components.task_checklist import render_checklist
from components.task_input import PRIORITY_LABELS, render_task_input
from components.task_result import (
    render_encouragement,
    render_exports,
    render_overview,
    render_raw_output,
)
from components.topnav import render_top_nav
from components.views import render_history_view, render_my_tasks_view
from core.api_client import APIClientError, generate_task
from core.output_parser import apply_context, parse_api_result
from utils.theme import inject_theme

st.set_page_config(
    page_title="Task Lister",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="collapsed",
)

inject_theme()

_PRIORITY_TO_LABEL = {
    "High": "High",
    "Medium": "Medium",
    "Low": "Low",
    "": "Not specified",
}
_LOADING_MESSAGE = "Analyzing your task and building a focused plan..."


# --------------------------------------------------------------------------------------
# State & Navigation
# --------------------------------------------------------------------------------------


def _init_state() -> None:
    st.session_state.setdefault("active_page", "dashboard")
    st.session_state.setdefault("task_text", "")
    st.session_state.setdefault("deadline", "")
    st.session_state.setdefault("priority_choice", "Not specified")
    st.session_state.setdefault("breakdown", None)
    st.session_state.setdefault("source_input", "")
    st.session_state.setdefault("history", [])
    st.session_state.setdefault("task_counter", 0)
    st.session_state.setdefault("task_id", "0")
    st.session_state.setdefault("error", "")
    st.session_state.setdefault("raw_error_output", "")
    st.session_state.setdefault("is_generating", False)
    st.session_state.setdefault("pending_request", None)
    st.session_state.setdefault("pending_toast", None)


def _navigate(page: str) -> None:
    st.session_state["active_page"] = page


def _open_breakdown() -> None:
    """Open the dedicated Breakdown workspace page."""
    st.session_state["active_page"] = "breakdown"


def _new_task() -> None:
    """Reset workspace fields and open the Breakdown page for a new task."""
    st.session_state["active_page"] = "breakdown"
    st.session_state["task_text"] = ""
    st.session_state["deadline"] = ""
    st.session_state["priority_choice"] = "Not specified"
    st.session_state["breakdown"] = None
    st.session_state["source_input"] = ""
    st.session_state["error"] = ""
    st.session_state["raw_error_output"] = ""


def _open_task(index: int) -> None:
    """Load a saved task from My Tasks or History onto the Breakdown page."""
    history = st.session_state.get("history", [])
    if not 0 <= index < len(history):
        return

    entry = history[index]
    st.session_state["breakdown"] = entry["breakdown"]
    st.session_state["source_input"] = entry["source_input"]
    st.session_state["task_text"] = entry["source_input"]
    st.session_state["deadline"] = entry["deadline"]
    st.session_state["priority_choice"] = entry.get("priority_label", "Not specified")
    st.session_state["task_id"] = entry["task_id"]
    st.session_state["error"] = ""
    st.session_state["raw_error_output"] = ""
    st.session_state["active_page"] = "breakdown"


def _flush_toast() -> None:
    toast_data = st.session_state.pop("pending_toast", None)
    if toast_data:
        st.toast(toast_data["message"], icon=toast_data.get("icon"))


# --------------------------------------------------------------------------------------
# Remote API Analysis
# --------------------------------------------------------------------------------------


def _process_pending_request() -> None:
    req = st.session_state.get("pending_request")
    if not req:
        st.session_state["is_generating"] = False
        return

    task_text = req["task_text"]
    deadline = req["deadline"]
    priority = req["priority"]

    try:
        with st.status(_LOADING_MESSAGE, expanded=True) as status:
            status.write("Sending your assignment to the remote Qwen inference API...")
            try:
                api_response = generate_task(task_text)
            except APIClientError as exc:
                status.update(label="Unable to complete task breakdown.", state="error")
                st.session_state["error"] = str(exc)
                st.session_state["raw_error_output"] = exc.raw_output or ""
                st.session_state["pending_toast"] = {
                    "message": "Task breakdown failed. Review the details below.",
                    "icon": "⚠️",
                }
                return
            except Exception as exc:  # noqa: BLE001
                status.update(label="Unexpected error.", state="error")
                st.session_state["error"] = f"Unexpected error while processing your task: {exc}"
                st.session_state["raw_error_output"] = ""
                st.session_state["pending_toast"] = {
                    "message": "Unexpected error while processing your task.",
                    "icon": "⚠️",
                }
                return

            status.write("Structuring your checklist...")
            raw_output = api_response.get("raw_output", "")
            breakdown = parse_api_result(
                api_response.get("result"),
                raw_output,
            )

            # Jika server Colab mengirim success=false (gagal parse JSON di backend) dan
            # raw_output juga tidak memuat daftar langkah, tampilkan error yang jelas.
            if api_response.get("fallback_from_raw"):
                if not breakdown.subtasks:
                    status.update(label="Model output could not be structured.", state="error")
                    st.session_state["error"] = (
                        "Server AI tidak menghasilkan daftar langkah tugas yang terstruktur (`success: false`). "
                        "Coba tulis instruksi tugas yang lebih ringkas dan spesifik (misalnya: "
                        "\"Saya harus membuat makalah tentang Generative AI dengan 10 referensi sebelum Jumat.\")."
                    )
                    st.session_state["raw_error_output"] = raw_output
                    st.session_state["pending_toast"] = {
                        "message": "Could not extract subtasks from model response.",
                        "icon": "⚠️",
                    }
                    return
                breakdown.warnings.append(
                    "Backend Colab mengembalikan `success: false` (non-JSON); "
                    "daftar langkah diuraikan langsung dari keluaran teks model (`raw_output`)."
                )

            status.update(label="Breakdown ready.", state="complete")

        breakdown = apply_context(breakdown, deadline, priority)

        st.session_state["task_counter"] += 1
        task_id = str(st.session_state["task_counter"])
        st.session_state["task_id"] = task_id
        st.session_state["breakdown"] = breakdown
        st.session_state["source_input"] = task_text
        st.session_state["error"] = ""
        st.session_state["raw_error_output"] = ""

        history = st.session_state.get("history", [])
        history.insert(
            0,
            {
                "title": breakdown.title,
                "source_input": task_text,
                "deadline": deadline,
                "priority_label": _PRIORITY_TO_LABEL.get(priority, "Not specified"),
                "created": datetime.now(),
                "task_id": task_id,
                "breakdown": breakdown,
            },
        )
        st.session_state["history"] = history
        st.session_state["pending_toast"] = {
            "message": "Task breakdown ready.",
            "icon": "✅",
        }
    finally:
        st.session_state["is_generating"] = False
        st.session_state["pending_request"] = None


# --------------------------------------------------------------------------------------
# Pages
# --------------------------------------------------------------------------------------


def _render_dashboard() -> None:
    """Clean landing Dashboard: hero centerpiece + concise How It Works section."""
    render_hero(on_start=_open_breakdown)
    render_how_it_works()


def _render_result(breakdown, source_input: str, task_id: str) -> None:
    render_overview(breakdown)

    if breakdown.subtasks:
        render_checklist(breakdown, task_id)
        render_progress(breakdown)
    else:
        st.warning(
            "No readable subtasks were returned by the model. "
            "Expand 'Raw model output' below to inspect the API response.",
            icon="⚠️",
        )

    render_encouragement(breakdown)
    render_exports(breakdown, source_input)
    render_raw_output(breakdown)

    st.markdown('<div style="height:10px"></div>', unsafe_allow_html=True)
    _, right = st.columns([3.0, 1.0])
    with right:
        st.button(
            "+ New Task",
            type="secondary",
            use_container_width=True,
            key="btn_new_task",
            on_click=_new_task,
            disabled=bool(st.session_state.get("is_generating", False)),
        )


def _render_breakdown_page() -> None:
    """Dedicated Breakdown workspace: simple, centered, and straight to the point."""
    with st.container(key="breakdown_page_wrap"):
        st.markdown(
            """
            <div class="af-bd-head">
              <div class="af-bd-kicker">Workspace // Task Breakdown</div>
              <h1 class="af-bd-title">
                What do you need to <span class="af-page-title-serif">accomplish?</span>
              </h1>
              <p class="af-bd-sub">
                Type your assignment below to break it into clear, timed steps.
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        is_generating = bool(st.session_state.get("is_generating", False))
        inputs = render_task_input(is_generating=is_generating)

        if inputs["submitted"] and not is_generating:
            task_text = inputs["task_text"].strip()
            if not task_text:
                st.session_state["error"] = "Please describe your task first before generating a breakdown."
                st.session_state["raw_error_output"] = ""
                st.toast("Task description is empty.", icon="⚠️")
            else:
                st.session_state["error"] = ""
                st.session_state["raw_error_output"] = ""
                st.session_state["pending_request"] = {
                    "task_text": task_text,
                    "deadline": inputs["deadline"],
                    "priority": PRIORITY_LABELS.get(inputs["priority"], inputs["priority"]),
                }
                st.session_state["is_generating"] = True
                st.rerun()

        if st.session_state.get("is_generating") and st.session_state.get("pending_request"):
            _process_pending_request()
            st.rerun()

        if st.session_state.get("error"):
            st.error(st.session_state["error"], icon="⚠️")
            if st.session_state.get("raw_error_output"):
                with st.expander("Raw output details for debugging"):
                    st.code(st.session_state["raw_error_output"], language="text")

        breakdown = st.session_state.get("breakdown")
        if breakdown is not None:
            _render_result(
                breakdown,
                st.session_state.get("source_input", ""),
                st.session_state.get("task_id", "0"),
            )


def main() -> None:
    _init_state()
    _flush_toast()

    active_page = st.session_state.get("active_page", "dashboard")
    render_top_nav(active_page=active_page, on_navigate=_navigate)

    if active_page == "breakdown":
        _render_breakdown_page()
    elif active_page == "my_tasks":
        render_my_tasks_view(on_open_task=_open_task, on_create_new=_new_task)
    elif active_page == "history":
        render_history_view(on_open_task=_open_task, on_create_new=_new_task)
    else:
        _render_dashboard()


if __name__ == "__main__":
    main()
