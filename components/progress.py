"""Minimal orange-accented progress tracking bar."""

from __future__ import annotations

import streamlit as st

from core.output_parser import TaskBreakdown


def render_progress(breakdown: TaskBreakdown) -> None:
    """Display live completion count, percentage, and progress bar."""
    done = breakdown.completed_count
    total = breakdown.step_count
    percent = breakdown.progress_percent

    if total == 0:
        return

    done_cls = " done" if percent == 100 else ""
    st.markdown(
        f"""
        <div class="af-progress-wrap">
          <div class="af-progress-top">
            <span class="af-progress-label">Progress</span>
            <div>
              <span class="af-progress-counts">{done} / {total} completed</span>
              <span class="af-progress-pct{done_cls}">{percent}%</span>
            </div>
          </div>
          <div class="af-progress-track">
            <div class="af-progress-fill{done_cls}" style="width:{percent}%"></div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
