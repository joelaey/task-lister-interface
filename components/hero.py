"""Cinematic dark maximalist hero with orbital 3D neural brain & kinetic marquee."""

from __future__ import annotations

import base64
from pathlib import Path

import streamlit as st

_ASSET_PATH = Path(__file__).resolve().parent.parent / "assets" / "neural_brain.jpg"


@st.cache_data(show_spinner=False)
def _load_brain_data_uri() -> str:
    """Encode local neural brain JPEG as a data URI for reliable offline rendering."""
    if not _ASSET_PATH.is_file():
        return ""
    encoded = base64.b64encode(_ASSET_PATH.read_bytes()).decode("ascii")
    return f"data:image/jpeg;base64,{encoded}"


def _fallback_neural_svg() -> str:
    return """
    <div class="af-brain-placeholder">
      <svg viewBox="0 0 320 320" width="280" height="280" fill="none" xmlns="http://www.w3.org/2000/svg">
        <circle cx="160" cy="160" r="108" stroke="#292929" stroke-width="1"/>
        <circle cx="160" cy="160" r="76" stroke="#3F3F46" stroke-width="0.8" stroke-dasharray="3 6"/>
        <line x1="92" y1="145" x2="160" y2="95" stroke="#C7C7C7" stroke-opacity="0.45" stroke-width="0.9"/>
        <line x1="160" y1="95" x2="225" y2="140" stroke="#C7C7C7" stroke-opacity="0.45" stroke-width="0.9"/>
        <line x1="92" y1="145" x2="148" y2="182" stroke="#C7C7C7" stroke-opacity="0.45" stroke-width="0.9"/>
        <line x1="225" y1="140" x2="148" y2="182" stroke="#C7C7C7" stroke-opacity="0.45" stroke-width="0.9"/>
        <circle cx="92" cy="145" r="3" fill="#C7C7C7"/>
        <circle cx="160" cy="95" r="3.5" fill="#F5A623"/>
        <circle cx="225" cy="140" r="3" fill="#C7C7C7"/>
        <circle cx="148" cy="182" r="3.2" fill="#F5F5F5"/>
      </svg>
    </div>
    """


def render_hero(on_start) -> None:
    """Render maximalist editorial hero with watermark typography & orbital neural visual."""
    brain_uri = _load_brain_data_uri()
    visual_html = (
        f'<img src="{brain_uri}" alt="Neural brain visualization" class="af-brain-img" />'
        if brain_uri
        else _fallback_neural_svg()
    )

    with st.container(key="hero_section"):
        st.markdown('<div class="af-hero-watermark">CLARITY</div>', unsafe_allow_html=True)
        left_col, right_col = st.columns([1.06, 1.0], gap="large", vertical_alignment="center")

        with left_col:
            st.markdown(
                """
                <div class="af-hero-copy">
                  <div class="af-eyebrow">
                    <span class="af-eyebrow-dot"></span>
                    00 // AI Academic Task Engine
                  </div>
                  <h1 class="af-hero-title">
                    Your Tasks<span class="af-hero-accent-dot">.</span><br/>
                    <span class="af-hero-serif">Under Control.</span>
                  </h1>
                  <p class="af-hero-sub">
                    Turn overwhelming academic assignments into clear, ordered steps.
                    Focus on one action at a time.
                  </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            cta_primary, cta_secondary, _ = st.columns(
                [1.24, 1.24, 0.32],
                gap="small",
                vertical_alignment="center",
            )
            with cta_primary:
                st.button(
                    "Break Down My Task →",
                    type="primary",
                    use_container_width=True,
                    key="hero_cta_primary",
                    on_click=on_start,
                )
            with cta_secondary:
                st.markdown(
                    '<a href="#how-it-works" class="af-cta-secondary">Explore How It Works</a>',
                    unsafe_allow_html=True,
                )

            st.markdown(
                """
                <div class="af-hero-specs">
                  <span class="af-spec-item"><span class="af-spec-idx">01</span> QWEN-2.5 REMOTE</span>
                  <span class="af-spec-item"><span class="af-spec-idx">02</span> LIVE CHECKLIST</span>
                  <span class="af-spec-item"><span class="af-spec-idx">03</span> JSON · MD · TXT</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with right_col:
            st.markdown(
                f"""
                <div class="af-hero-visual">
                  <div class="af-orbit-ring af-orbit-outer"><span class="af-orbit-node"></span></div>
                  <div class="af-orbit-ring af-orbit-inner"></div>
                  {visual_html}
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_how_it_works() -> None:
    """Render kinetic typography marquee + 3-card maximalist workflow grid."""
    import textwrap

    marquee_items = textwrap.dedent(
        """
        <div class="af-marquee-group">
          <span class="af-mq-display">TASK LISTER</span>
          <span class="af-mq-sep">/</span>
          <span class="af-mq-serif">Structured Execution</span>
          <span class="af-mq-sep">/</span>
          <span class="af-mq-mono">[01] DECOMPOSE COMPLEXITY</span>
          <span class="af-mq-sep">/</span>
          <span class="af-mq-display">STEP BY STEP</span>
          <span class="af-mq-sep">/</span>
          <span class="af-mq-serif">Momentum &amp; Clarity</span>
          <span class="af-mq-sep">/</span>
          <span class="af-mq-mono">[02] TRACK REAL PROGRESS</span>
          <span class="af-mq-sep">/</span>
        </div>
        """
    ).strip()

    st.markdown(
        f'<div class="af-marquee-band" aria-hidden="true">'
        f'<div class="af-marquee-track">{marquee_items}{marquee_items}</div>'
        f"</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        textwrap.dedent(
            """
            <section id="how-it-works" class="af-how-section">
              <div class="af-how-head-row">
                <div>
                  <div class="af-kicker">Workflow // 03 Stages</div>
                  <h2 class="af-how-heading">
                    Built for clarity, <span class="af-page-title-serif">not clutter.</span>
                  </h2>
                </div>
                <span class="af-how-mono-tag">INPUT → INFERENCE → EXECUTION</span>
              </div>
              <div class="af-how-grid">
                <div class="af-how-card">
                  <div class="af-how-watermark">01</div>
                  <span class="af-how-code">01 // CAPTURE</span>
                  <div class="af-how-title">Describe your task</div>
                  <p class="af-how-desc">Paste an assignment prompt or write what you need to finish in plain language.</p>
                </div>
                <div class="af-how-card">
                  <div class="af-how-watermark">02</div>
                  <span class="af-how-code">02 // DECOMPOSE</span>
                  <div class="af-how-title">AI task breakdown</div>
                  <p class="af-how-desc">Your remote fine-tuned Qwen model converts it into realistic, step-by-step subtasks.</p>
                </div>
                <div class="af-how-card">
                  <div class="af-how-watermark">03</div>
                  <span class="af-how-code">03 // EXECUTE</span>
                  <div class="af-how-title">Finish step by step</div>
                  <p class="af-how-desc">Check off each step, track live completion progress, and export your checklist anytime.</p>
                </div>
              </div>
            </section>
            """
        ).strip(),
        unsafe_allow_html=True,
    )
