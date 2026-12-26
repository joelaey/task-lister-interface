"""Dark Editorial Maximalism Design System for Task Lister.

Typography system (4 expressive voices):
- Syne (700/800): monumental geometric display headlines & watermark statements
- Instrument Serif (italic): dramatic editorial contrast words
- Inter (400/500/600): crisp, calm UI body & controls
- JetBrains Mono (400/500/600): technical indices, duration pills, telemetry tags

Palette: `#080808` obsidian canvas, `#111111` / `#191919` surfaces, `#292929` borders,
`#F5F5F5` / `#E4E4E7` / `#A1A1AA` inks, `#C7C7C7` silver, and `#F5A623` amber accent.
"""

from __future__ import annotations

PALETTE = {
    "bg": "#080808",
    "surface": "#111111",
    "surface_alt": "#191919",
    "text": "#F5F5F5",
    "text_secondary": "#A1A1AA",
    "text_muted": "#71717A",
    "border": "#292929",
    "border_hover": "#3F3F46",
    "accent": "#F5A623",
    "accent_hover": "#E59617",
    "accent_soft": "rgba(245, 166, 35, 0.12)",
    "accent_border": "rgba(245, 166, 35, 0.52)",
    "silver": "#C7C7C7",
    "success": "#22C55E",
    "success_soft": "rgba(34, 197, 94, 0.12)",
    "danger": "#EF4444",
    "danger_soft": "rgba(239, 68, 68, 0.12)",
}

THEME_CSS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500;600&family=Syne:wght@600;700;800&display=swap');

  :root {
    --bg: #080808;
    --surface: #111111;
    --surface-alt: #191919;
    --text: #F5F5F5;
    --text-nav: #E4E4E7;
    --text-secondary: #A1A1AA;
    --text-muted: #71717A;
    --border: #292929;
    --border-hover: #3F3F46;
    --accent: #F5A623;
    --accent-hover: #E59617;
    --accent-soft: rgba(245, 166, 35, 0.12);
    --accent-border: rgba(245, 166, 35, 0.55);
    --silver: #C7C7C7;
    --success: #22C55E;
    --success-soft: rgba(34, 197, 94, 0.12);
    --danger: #EF4444;
    --danger-soft: rgba(239, 68, 68, 0.12);
    --font-display: 'Syne', 'Inter', sans-serif;
    --font-serif: 'Instrument Serif', Georgia, serif;
    --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace;
    --radius-sm: 8px;
    --radius-md: 12px;
    --radius-lg: 16px;
    --radius-pill: 999px;
    --ease-out: cubic-bezier(0.16, 1, 0.3, 1);
  }

  /* ---------- Kinetic Keyframes ---------- */
  @keyframes afFadeSlideUp {
    from { opacity: 0; transform: translateY(12px); }
    to { opacity: 1; transform: translateY(0); }
  }
  @keyframes afBrainFloat {
    0%, 100% { transform: translateY(0px) scale(1); filter: contrast(1.08) brightness(1.0); }
    50% { transform: translateY(-7px) scale(1.015); filter: contrast(1.12) brightness(1.05); }
  }
  @keyframes afOrbitCW {
    from { transform: translate(-50%, -50%) rotate(0deg); }
    to { transform: translate(-50%, -50%) rotate(360deg); }
  }
  @keyframes afOrbitCCW {
    from { transform: translate(-50%, -50%) rotate(360deg); }
    to { transform: translate(-50%, -50%) rotate(0deg); }
  }
  @keyframes afMarquee {
    0% { transform: translateX(0); }
    100% { transform: translateX(-50%); }
  }
  @keyframes afPulseRing {
    0%, 100% { box-shadow: 0 0 0 0 rgba(245, 166, 35, 0.55); }
    50% { box-shadow: 0 0 0 6px rgba(245, 166, 35, 0); }
  }
  @keyframes afOnlinePulse {
    0%, 100% { box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.5); }
    50% { box-shadow: 0 0 0 5px rgba(34, 197, 94, 0); }
  }
  @keyframes afShimmerBar {
    0% { background-position: 200% 0; }
    100% { background-position: -200% 0; }
  }
  @keyframes afLineDraw {
    from { transform: scaleX(0); }
    to { transform: scaleX(1); }
  }

  /* ---------- Global Base & Maximalist Grid Canvas ---------- */
  html, body, .stApp {
    background-color: var(--bg) !important;
    background-image:
      radial-gradient(ellipse 80% 45% at 50% -10%, rgba(245, 166, 35, 0.065) 0%, transparent 65%),
      radial-gradient(ellipse 55% 40% at 85% 22%, rgba(255, 255, 255, 0.035) 0%, transparent 60%),
      linear-gradient(to right, rgba(255, 255, 255, 0.022) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(255, 255, 255, 0.022) 1px, transparent 1px) !important;
    background-size: 100% 100%, 100% 100%, 72px 72px, 72px 72px !important;
    color: var(--text) !important;
    font-family: var(--font-sans) !important;
    scroll-behavior: smooth;
    overflow-x: hidden;
  }

  [data-testid="stSidebar"],
  [data-testid="collapsedControl"],
  [data-testid="stSidebarCollapsedControl"] {
    display: none !important;
  }
  header[data-testid="stHeader"] {
    background: transparent !important;
    height: 0.65rem !important;
    pointer-events: none;
  }
  header[data-testid="stHeader"] [data-testid="stToolbar"] {
    opacity: 0.35;
    pointer-events: auto;
    transition: opacity 0.2s ease;
  }
  header[data-testid="stHeader"] [data-testid="stToolbar"]:hover { opacity: 1; }
  footer { display: none !important; }

  .main .block-container {
    max-width: 1140px !important;
    padding: 0.9rem 2.25rem 4.5rem 2.25rem !important;
  }

  h1, h2, h3, h4 {
    color: var(--text);
    font-family: var(--font-display);
    letter-spacing: -0.03em;
  }
  p, label { color: var(--text-secondary); }
  button p, button span, button div { color: inherit !important; }
  a { color: var(--silver); text-decoration: none !important; }

  /* ---------- Maximalist Hero ---------- */
  .st-key-hero_section {
    position: relative;
    padding: 1.8rem 0 2.5rem 0;
    margin-bottom: 0;
    overflow: hidden;
    animation: afFadeSlideUp 0.45s var(--ease-out) both;
  }
  .st-key-hero_section [data-testid="stHorizontalBlock"] {
    align-items: center !important;
    position: relative;
    z-index: 2;
  }
  .af-hero-watermark {
    position: absolute;
    top: 4%;
    left: -1%;
    font-family: var(--font-display);
    font-weight: 800;
    font-size: clamp(4.8rem, 11.5vw, 9.8rem);
    line-height: 0.88;
    letter-spacing: -0.05em;
    color: transparent;
    -webkit-text-stroke: 1px rgba(255, 255, 255, 0.055);
    user-select: none;
    pointer-events: none;
    z-index: 0;
    white-space: nowrap;
  }
  .af-hero-copy {
    position: relative;
    z-index: 2;
    padding-top: 0.2rem;
  }
  .af-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 0.55rem;
    font-family: var(--font-mono);
    font-size: 0.7rem;
    font-weight: 500;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--silver);
    background: rgba(17, 17, 20, 0.92);
    border: 1px solid #303038;
    border-radius: var(--radius-pill);
    padding: 0.36rem 0.9rem;
    margin-bottom: 1.35rem;
  }
  .af-eyebrow-dot {
    width: 6px;
    height: 6px;
    border-radius: 999px;
    background: var(--accent);
    animation: afPulseRing 2.5s ease-in-out infinite;
  }
  .af-hero-title {
    font-family: var(--font-display);
    font-size: clamp(2.85rem, 5.4vw, 4.55rem);
    font-weight: 800;
    line-height: 0.98;
    letter-spacing: -0.045em;
    color: #FFFFFF;
    margin: 0 0 1.15rem 0;
  }
  .af-hero-serif {
    font-family: var(--font-serif);
    font-style: italic;
    font-weight: 400;
    letter-spacing: -0.015em;
    font-size: 1.16em;
    color: var(--silver);
    position: relative;
    display: inline-block;
  }
  .af-hero-serif::after {
    content: "";
    position: absolute;
    left: 0;
    right: 4%;
    bottom: 0.06em;
    height: 2px;
    background: linear-gradient(90deg, var(--accent), rgba(245, 166, 35, 0));
    transform-origin: left;
    animation: afLineDraw 0.9s var(--ease-out) 0.25s both;
  }
  .af-hero-accent-dot { color: var(--accent); }
  .af-hero-sub {
    font-family: var(--font-sans);
    font-size: 1.02rem;
    line-height: 1.62;
    color: #B4B4BC;
    max-width: 455px;
    margin: 0 0 1.65rem 0;
    font-weight: 400;
  }
  .st-key-hero_cta_primary button {
    min-height: 46px !important;
    height: 46px !important;
    border-radius: var(--radius-pill) !important;
    background: var(--accent) !important;
    border: 1px solid var(--accent) !important;
    font-family: var(--font-sans) !important;
    font-size: 0.88rem !important;
    font-weight: 600 !important;
    padding: 0 1.35rem !important;
    white-space: nowrap !important;
    position: relative;
    overflow: hidden;
    transition: transform 0.2s var(--ease-out), background-color 0.2s ease, box-shadow 0.22s ease !important;
  }
  .st-key-hero_cta_primary button p {
    color: #080808 !important;
    font-weight: 600 !important;
    margin: 0 !important;
    white-space: nowrap !important;
  }
  .st-key-hero_cta_primary button:hover {
    background: var(--accent-hover) !important;
    border-color: var(--accent-hover) !important;
    transform: translateY(-2px);
    box-shadow: 0 10px 28px rgba(245, 166, 35, 0.28);
  }
  .af-cta-secondary,
  .af-cta-secondary:visited {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 100%;
    height: 46px;
    background: rgba(17, 17, 20, 0.9);
    color: #F5F5F5 !important;
    text-decoration: none !important;
    font-size: 0.87rem;
    font-weight: 500;
    padding: 0 1.25rem;
    border-radius: var(--radius-pill);
    border: 1px solid #32323A;
    white-space: nowrap;
    transition: border-color 0.2s ease, background-color 0.2s ease, transform 0.2s var(--ease-out);
  }
  .af-cta-secondary:hover {
    background: #1C1C22;
    border-color: #52525E;
    color: #FFFFFF !important;
    text-decoration: none !important;
    transform: translateY(-2px);
  }
  .af-hero-specs {
    display: flex;
    flex-wrap: wrap;
    gap: 0.55rem 1.15rem;
    margin-top: 1.5rem;
    padding-top: 1.15rem;
    border-top: 1px solid #1E1E24;
  }
  .af-spec-item {
    font-family: var(--font-mono);
    font-size: 0.71rem;
    letter-spacing: 0.05em;
    color: var(--text-secondary);
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
  }
  .af-spec-idx {
    color: var(--accent);
    font-weight: 600;
  }

  /* Orbital Neural Frame */
  .af-hero-visual {
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 390px;
    position: relative;
  }
  .af-orbit-ring {
    position: absolute;
    top: 50%;
    left: 50%;
    border-radius: 999px;
    pointer-events: none;
  }
  .af-orbit-outer {
    width: 390px;
    height: 390px;
    border: 1px dashed rgba(199, 199, 199, 0.16);
    animation: afOrbitCW 48s linear infinite;
  }
  .af-orbit-inner {
    width: 318px;
    height: 318px;
    border: 1px solid rgba(245, 166, 35, 0.14);
    border-top-color: rgba(245, 166, 35, 0.45);
    border-right-color: transparent;
    animation: afOrbitCCW 30s linear infinite;
  }
  .af-orbit-node {
    position: absolute;
    top: -3px;
    left: 50%;
    width: 6px;
    height: 6px;
    border-radius: 999px;
    background: var(--accent);
    box-shadow: 0 0 10px rgba(245, 166, 35, 0.7);
  }
  .af-brain-img {
    width: 100%;
    max-width: 440px;
    height: auto;
    display: block;
    object-fit: contain;
    position: relative;
    z-index: 2;
    mix-blend-mode: lighten;
    -webkit-mask-image: radial-gradient(ellipse 72% 72% at 50% 50%, #000 58%, transparent 98%);
    mask-image: radial-gradient(ellipse 72% 72% at 50% 50%, #000 58%, transparent 98%);
    animation: afBrainFloat 7s ease-in-out infinite;
    user-select: none;
    pointer-events: none;
  }

  /* ---------- Kinetic Typography Marquee ---------- */
  .af-marquee-band {
    width: 100%;
    overflow: hidden;
    border-top: 1px solid #222228;
    border-bottom: 1px solid #222228;
    background: rgba(14, 14, 18, 0.85);
    padding: 0.78rem 0;
    margin: 0.25rem 0 2.1rem 0;
    position: relative;
    -webkit-mask-image: linear-gradient(90deg, transparent 0%, #000 7%, #000 93%, transparent 100%);
    mask-image: linear-gradient(90deg, transparent 0%, #000 7%, #000 93%, transparent 100%);
  }
  .af-marquee-track {
    display: flex;
    width: max-content;
    animation: afMarquee 32s linear infinite;
  }
  .af-marquee-band:hover .af-marquee-track {
    animation-play-state: paused;
  }
  .af-marquee-group {
    display: inline-flex;
    align-items: center;
    gap: 1.6rem;
    padding-right: 1.6rem;
    white-space: nowrap;
  }
  .af-mq-display {
    font-family: var(--font-display);
    font-weight: 700;
    font-size: 0.85rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #F5F5F5;
  }
  .af-mq-serif {
    font-family: var(--font-serif);
    font-style: italic;
    font-size: 1.15rem;
    color: var(--silver);
  }
  .af-mq-mono {
    font-family: var(--font-mono);
    font-size: 0.72rem;
    letter-spacing: 0.1em;
    color: var(--accent);
  }
  .af-mq-sep {
    color: #3F3F48;
    font-family: var(--font-mono);
    font-size: 0.78rem;
  }

  /* ---------- How It Works Maximalist Bento ---------- */
  .af-how-section {
    padding: 0.5rem 0 2.4rem 0;
    margin-bottom: 1.5rem;
    animation: afFadeSlideUp 0.55s var(--ease-out) both;
  }
  .af-how-head-row {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    flex-wrap: wrap;
    gap: 1rem;
    margin-bottom: 1.35rem;
  }
  .af-how-heading {
    font-family: var(--font-display);
    font-size: clamp(1.65rem, 3vw, 2.25rem);
    font-weight: 700;
    letter-spacing: -0.03em;
    color: #FFFFFF;
    margin: 0;
    line-height: 1.08;
  }
  .af-how-mono-tag {
    font-family: var(--font-mono);
    font-size: 0.72rem;
    letter-spacing: 0.1em;
    color: var(--text-muted);
    text-transform: uppercase;
  }
  .af-how-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 1rem;
  }
  .af-how-card {
    position: relative;
    overflow: hidden;
    background: linear-gradient(180deg, #131317 0%, #0E0E11 100%);
    border: 1px solid #282830;
    border-radius: var(--radius-lg);
    padding: 1.4rem 1.35rem 1.45rem 1.35rem;
    transition: border-color 0.24s ease, transform 0.24s var(--ease-out), box-shadow 0.24s ease;
  }
  .af-how-card::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 2px;
    background: linear-gradient(90deg, var(--accent), transparent);
    opacity: 0;
    transition: opacity 0.24s ease;
  }
  .af-how-card:hover {
    border-color: rgba(245, 166, 35, 0.45);
    transform: translateY(-4px);
    box-shadow: 0 16px 36px rgba(0, 0, 0, 0.48);
  }
  .af-how-card:hover::before {
    opacity: 1;
  }
  .af-how-watermark {
    position: absolute;
    top: -10px;
    right: 12px;
    font-family: var(--font-display);
    font-weight: 800;
    font-size: 4.5rem;
    line-height: 1;
    color: transparent;
    -webkit-text-stroke: 1px rgba(255, 255, 255, 0.06);
    pointer-events: none;
    user-select: none;
  }
  .af-how-code {
    font-family: var(--font-mono);
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    color: var(--accent);
    margin-bottom: 0.85rem;
    display: block;
  }
  .af-how-title {
    font-family: var(--font-display);
    font-size: 1.08rem;
    font-weight: 700;
    color: #FFFFFF;
    margin: 0 0 0.4rem 0;
    letter-spacing: -0.02em;
  }
  .af-how-desc {
    font-family: var(--font-sans);
    font-size: 0.84rem;
    line-height: 1.55;
    color: #A1A1AA;
    margin: 0;
  }

  /* ---------- Section & Page Headers ---------- */
  .af-kicker {
    font-family: var(--font-mono);
    font-size: 0.69rem;
    font-weight: 500;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--accent);
    margin: 0 0 0.45rem 0;
  }
  .af-page-header {
    padding: 0.5rem 0 1.35rem 0;
    border-bottom: 1px solid #1E1E24;
    margin-bottom: 1.5rem;
    animation: afFadeSlideUp 0.35s var(--ease-out) both;
  }
  .af-page-title {
    font-family: var(--font-display);
    font-size: clamp(1.85rem, 3.2vw, 2.45rem);
    font-weight: 700;
    letter-spacing: -0.035em;
    color: #FFFFFF;
    margin: 0 0 0.35rem 0;
    line-height: 1.1;
  }
  .af-page-title-serif {
    font-family: var(--font-serif);
    font-style: italic;
    font-weight: 400;
    font-size: 1.14em;
    color: var(--silver);
    letter-spacing: -0.01em;
  }
  .af-page-sub {
    font-size: 0.92rem;
    color: var(--text-secondary);
    margin: 0;
    line-height: 1.55;
  }
  .af-section-header {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 0.75rem;
    margin: 1.75rem 0 0.75rem 0;
  }
  .af-section-title {
    font-family: var(--font-mono);
    font-size: 0.74rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--silver);
    margin: 0;
  }
  .af-section-meta {
    font-family: var(--font-mono);
    font-size: 0.75rem;
    color: var(--text-muted);
  }

  /* ---------- Breakdown Page (Focused, Maximalist Typography, To The Point) ---------- */
  .st-key-breakdown_page_wrap {
    max-width: 750px;
    margin: 0.65rem auto 0 auto;
    animation: afFadeSlideUp 0.36s var(--ease-out) both;
  }
  .af-bd-head {
    text-align: center;
    margin-bottom: 1.35rem;
  }
  .af-bd-kicker {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    font-family: var(--font-mono);
    font-size: 0.68rem;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--accent);
    background: var(--accent-soft);
    border: 1px solid rgba(245, 166, 35, 0.28);
    border-radius: var(--radius-pill);
    padding: 0.24rem 0.75rem;
    margin-bottom: 0.85rem;
  }
  .af-bd-title {
    font-family: var(--font-display);
    font-size: clamp(1.9rem, 3.6vw, 2.65rem);
    font-weight: 700;
    letter-spacing: -0.035em;
    color: #FFFFFF;
    line-height: 1.08;
    margin: 0 0 0.5rem 0;
  }
  .af-bd-sub {
    font-size: 0.94rem;
    color: #A1A1AA;
    margin: 0;
    line-height: 1.5;
  }
  .st-key-breakdown_input_card {
    position: relative;
    background: linear-gradient(180deg, #131317 0%, #0F0F12 100%) !important;
    border: 1px solid #32323B !important;
    border-radius: var(--radius-lg) !important;
    padding: 0.35rem !important;
    box-shadow: 0 18px 42px rgba(0, 0, 0, 0.52);
    transition: border-color 0.24s ease, box-shadow 0.24s ease !important;
  }
  .st-key-breakdown_input_card:focus-within {
    border-color: var(--accent) !important;
    box-shadow: 0 18px 46px rgba(245, 166, 35, 0.12) !important;
  }

  /* ---------- Dark Surfaces & Streamlit Bordered Containers ---------- */
  .af-card {
    background: linear-gradient(180deg, #131317 0%, #101013 100%);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 1.4rem 1.55rem;
    margin-bottom: 1rem;
    animation: afFadeSlideUp 0.36s var(--ease-out) both;
  }
  div[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-lg) !important;
    transition: border-color 0.2s ease, transform 0.2s var(--ease-out) !important;
  }
  div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: var(--border-hover) !important;
  }

  /* ---------- Task Input Controls ---------- */
  .af-input-foot {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.75rem;
    flex-wrap: wrap;
    font-size: 0.76rem;
    color: var(--text-muted);
    margin: 0.2rem 0 0.75rem 0;
  }
  .af-input-mono-count {
    font-family: var(--font-mono);
    font-size: 0.72rem;
    color: var(--silver);
  }
  .stTextArea textarea {
    background: #09090B !important;
    border: 1px solid #2C2C34 !important;
    border-radius: var(--radius-md) !important;
    color: #F5F5F5 !important;
    font-family: var(--font-sans) !important;
    font-size: 0.96rem !important;
    line-height: 1.6 !important;
    padding: 0.95rem 1.05rem !important;
    transition: border-color 0.18s ease, box-shadow 0.18s ease !important;
  }
  .stTextArea textarea::placeholder { color: #71717A !important; }
  .stTextArea textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 1px var(--accent) !important;
  }
  .stTextInput input,
  .stSelectbox div[data-baseweb="select"] > div {
    background: #09090B !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-sm) !important;
    color: var(--text) !important;
    font-size: 0.875rem !important;
  }
  .stTextInput input:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 1px var(--accent) !important;
  }

  /* ---------- Global Buttons (High Contrast Guaranteed) ---------- */
  .stButton > button {
    border-radius: var(--radius-pill);
    border: 1px solid var(--border);
    background: var(--surface);
    color: var(--text);
    font-weight: 500;
    font-size: 0.88rem;
    padding: 0.52rem 1.2rem;
    min-height: 42px;
    transition: background-color 0.18s ease, border-color 0.18s ease, color 0.18s ease, transform 0.18s var(--ease-out), box-shadow 0.2s ease;
  }
  .stButton > button:hover:not(:disabled) {
    background: var(--surface-alt);
    border-color: var(--border-hover);
    color: #FFFFFF;
  }
  .stButton > button:active:not(:disabled) { transform: translateY(1px); }
  .stButton > button[kind="primary"],
  .stButton > button[data-testid="stBaseButton-primary"] {
    background: var(--accent);
    border-color: var(--accent);
    color: #080808;
    font-weight: 600;
  }
  .stButton > button[kind="primary"] p,
  .stButton > button[data-testid="stBaseButton-primary"] p {
    color: #080808 !important;
    font-weight: 600 !important;
  }
  .stButton > button[kind="primary"]:hover:not(:disabled),
  .stButton > button[data-testid="stBaseButton-primary"]:hover:not(:disabled) {
    background: var(--accent-hover);
    border-color: var(--accent-hover);
    color: #080808;
    transform: translateY(-1px);
    box-shadow: 0 8px 24px rgba(245, 166, 35, 0.26);
  }
  .stButton > button[kind="primary"]:hover:not(:disabled) p,
  .stButton > button[data-testid="stBaseButton-primary"]:hover:not(:disabled) p {
    color: #080808 !important;
  }
  .stButton > button:disabled {
    background: #141417 !important;
    border-color: #24242A !important;
    color: var(--text-muted) !important;
    cursor: not-allowed !important;
    opacity: 0.9 !important;
  }
  .stButton > button:disabled p { color: var(--text-muted) !important; }

  .stDownloadButton > button {
    border-radius: var(--radius-sm) !important;
    border: 1px solid var(--border) !important;
    background: var(--surface) !important;
    color: var(--silver) !important;
    font-family: var(--font-mono) !important;
    font-weight: 500 !important;
    font-size: 0.78rem !important;
    min-height: 38px !important;
    transition: all 0.18s ease !important;
  }
  .stDownloadButton > button:hover {
    background: var(--surface-alt) !important;
    border-color: var(--border-hover) !important;
    color: #FFFFFF !important;
    transform: translateY(-1px);
  }

  /* ---------- Precision Minimal-to-Detailed Hover Navbar ---------- */
  .st-key-top_nav_bar {
    position: relative;
    z-index: 50;
    overflow: visible !important;
    background: rgba(13, 13, 16, 0.88);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid #23232A;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.04), 0 8px 24px rgba(0, 0, 0, 0.45);
    border-radius: var(--radius-pill);
    padding: 0.35rem 0.6rem 0.35rem 1.05rem !important;
    margin-bottom: 1.75rem;
    animation: afFadeSlideUp 0.3s var(--ease-out) both;
    transition: border-color 0.25s ease, background-color 0.25s ease, box-shadow 0.25s ease;
  }
  .st-key-top_nav_bar:hover {
    background: rgba(17, 17, 22, 0.96);
    border-color: #383844;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.07), 0 14px 36px rgba(0, 0, 0, 0.62);
  }
  .st-key-top_nav_bar > div,
  .st-key-top_nav_bar [data-testid="stVerticalBlock"],
  .st-key-top_nav_bar [data-testid="stHorizontalBlock"],
  .st-key-top_nav_bar [data-testid="column"],
  .st-key-top_nav_bar [data-testid="stColumn"],
  .st-key-top_nav_bar [data-testid="stElementContainer"],
  .st-key-top_nav_bar [data-testid="stMarkdownContainer"],
  .st-key-top_nav_bar .stButton {
    overflow: visible !important;
  }
  .st-key-top_nav_bar [data-testid="stHorizontalBlock"] {
    display: flex !important;
    flex-direction: row !important;
    align-items: center !important;
    justify-content: flex-start !important;
    flex-wrap: nowrap !important;
    gap: 0.28rem !important;
    min-height: 38px !important;
    margin: 0 !important;
    padding: 0 !important;
  }
  .st-key-top_nav_bar [data-testid="column"],
  .st-key-top_nav_bar [data-testid="stColumn"] {
    flex: 0 0 auto !important;
    width: auto !important;
    min-width: 0 !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    margin: 0 !important;
    padding: 0 !important;
  }
  /* Dorong grup nav ke tengah dan grup status ke kanan secara presisi */
  .st-key-top_nav_bar [data-testid="stHorizontalBlock"] > [data-testid="column"]:nth-child(2),
  .st-key-top_nav_bar [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(2) {
    margin-left: auto !important;
  }
  .st-key-top_nav_bar [data-testid="stHorizontalBlock"] > [data-testid="column"]:nth-child(6),
  .st-key-top_nav_bar [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(6) {
    margin-left: auto !important;
  }
  .st-key-top_nav_bar [data-testid="column"] > div,
  .st-key-top_nav_bar [data-testid="stColumn"] > div {
    width: auto !important;
    display: flex !important;
    align-items: center !important;
    margin: 0 !important;
    padding: 0 !important;
  }
  .st-key-top_nav_bar [data-testid="stElementContainer"],
  .st-key-top_nav_bar [data-testid="stMarkdownContainer"],
  .st-key-top_nav_bar .stButton {
    height: 34px !important;
    min-height: 34px !important;
    display: flex !important;
    align-items: center !important;
    margin: 0 !important;
    padding: 0 !important;
    width: auto !important;
  }
  .st-key-top_nav_bar .stMarkdown p {
    margin: 0 !important;
    padding: 0 !important;
    line-height: 1 !important;
  }

  /* Brand: minimal di kondisi diam, tampilkan tag monospace saat di-hover */
  .af-brand {
    display: inline-flex;
    align-items: center;
    gap: 0.52rem;
    height: 34px;
    line-height: 1;
    cursor: default;
  }
  .af-brand-dot {
    width: 8px;
    height: 8px;
    border-radius: 999px;
    background: var(--accent);
    display: inline-block;
    flex: 0 0 auto;
    transition: transform 0.22s var(--ease-out), box-shadow 0.22s ease;
  }
  .st-key-top_nav_bar:hover .af-brand-dot {
    box-shadow: 0 0 10px rgba(245, 166, 35, 0.65);
    transform: scale(1.1);
  }
  .af-brand-name {
    font-family: var(--font-display);
    font-size: 0.94rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: #FFFFFF;
    white-space: nowrap;
  }
  .af-brand-tag {
    font-family: var(--font-mono);
    font-size: 0.64rem;
    font-weight: 500;
    letter-spacing: 0.1em;
    color: var(--accent);
    background: var(--accent-soft);
    border: 1px solid rgba(245, 166, 35, 0.3);
    border-radius: var(--radius-pill);
    padding: 0.16rem 0.5rem;
    white-space: nowrap;
    max-width: 0;
    opacity: 0;
    padding-left: 0;
    padding-right: 0;
    border-width: 0;
    overflow: hidden;
    transition: max-width 0.3s var(--ease-out), opacity 0.25s ease, padding 0.25s ease, border-width 0.2s ease;
  }
  .st-key-top_nav_bar:hover .af-brand-tag {
    max-width: 96px;
    opacity: 1;
    padding: 0.16rem 0.52rem;
    border-width: 1px;
  }

  /* Nav items: minimalis tanpa bingkai ketika diam, berindeks & bercahaya saat di-hover */
  .st-key-top_nav_bar .stButton > button {
    border-radius: var(--radius-pill) !important;
    min-height: 34px !important;
    height: 34px !important;
    padding: 0 0.78rem !important;
    font-family: var(--font-sans) !important;
    font-size: 0.82rem !important;
    line-height: 1 !important;
    white-space: nowrap !important;
    width: auto !important;
    box-shadow: none !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    transition: background-color 0.2s ease, border-color 0.2s ease, color 0.2s ease, padding 0.22s var(--ease-out), transform 0.18s var(--ease-out) !important;
  }
  .st-key-top_nav_bar .stButton > button p {
    font-size: 0.82rem !important;
    line-height: 1 !important;
    margin: 0 !important;
    padding: 0 !important;
    white-space: nowrap !important;
    display: inline-flex !important;
    align-items: center !important;
  }
  /* Inactive tab: minimal clean text */
  .st-key-top_nav_bar .stButton > button[kind="secondary"],
  .st-key-top_nav_bar .stButton > button[data-testid="stBaseButton-secondary"] {
    background: transparent !important;
    border: 1px solid transparent !important;
    color: #A1A1AA !important;
    font-weight: 500 !important;
  }
  .st-key-top_nav_bar .stButton > button[kind="secondary"] p,
  .st-key-top_nav_bar .stButton > button[data-testid="stBaseButton-secondary"] p {
    color: #B4B4BE !important;
    font-weight: 500 !important;
  }
  .st-key-top_nav_bar .stButton > button[kind="secondary"]:hover,
  .st-key-top_nav_bar .stButton > button[data-testid="stBaseButton-secondary"]:hover {
    background: #1B1B22 !important;
    border-color: #353542 !important;
    color: #FFFFFF !important;
    padding: 0 0.92rem !important;
  }
  .st-key-top_nav_bar .stButton > button[kind="secondary"]:hover p,
  .st-key-top_nav_bar .stButton > button[data-testid="stBaseButton-secondary"]:hover p {
    color: #FFFFFF !important;
  }

  /* Active tab: minimal dot + white text di diam -> pill border amber saat di-hover */
  .st-key-top_nav_bar .stButton > button[kind="primary"],
  .st-key-top_nav_bar .stButton > button[data-testid="stBaseButton-primary"] {
    background: rgba(255, 255, 255, 0.04) !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    color: #FFFFFF !important;
    font-weight: 600 !important;
  }
  .st-key-top_nav_bar .stButton > button[kind="primary"] p,
  .st-key-top_nav_bar .stButton > button[data-testid="stBaseButton-primary"] p {
    color: #FFFFFF !important;
    font-weight: 600 !important;
  }
  .st-key-top_nav_bar .stButton > button[kind="primary"] p::before,
  .st-key-top_nav_bar .stButton > button[data-testid="stBaseButton-primary"] p::before {
    content: "";
    display: inline-block;
    width: 6px;
    height: 6px;
    border-radius: 999px;
    background: var(--accent);
    margin-right: 7px;
    flex: 0 0 auto;
  }
  .st-key-top_nav_bar:hover .stButton > button[kind="primary"],
  .st-key-top_nav_bar:hover .stButton > button[data-testid="stBaseButton-primary"] {
    background: #1F1F26 !important;
    border-color: rgba(245, 166, 35, 0.62) !important;
    box-shadow: 0 0 0 1px rgba(245, 166, 35, 0.14) inset !important;
  }

  /* Indeks monospace (01..04) muncul dinamis saat tab di-hover */
  .st-key-nav_dashboard button[kind="secondary"] p::before,
  .st-key-nav_dashboard button[data-testid="stBaseButton-secondary"] p::before { content: "01"; }
  .st-key-nav_breakdown button[kind="secondary"] p::before,
  .st-key-nav_breakdown button[data-testid="stBaseButton-secondary"] p::before { content: "02"; }
  .st-key-nav_my_tasks button[kind="secondary"] p::before,
  .st-key-nav_my_tasks button[data-testid="stBaseButton-secondary"] p::before { content: "03"; }
  .st-key-nav_history button[kind="secondary"] p::before,
  .st-key-nav_history button[data-testid="stBaseButton-secondary"] p::before { content: "04"; }

  .st-key-top_nav_bar .stButton > button[kind="secondary"] p::before,
  .st-key-top_nav_bar .stButton > button[data-testid="stBaseButton-secondary"] p::before {
    font-family: var(--font-mono);
    font-size: 0.66rem;
    font-weight: 600;
    color: var(--accent);
    display: inline-block;
    max-width: 0;
    opacity: 0;
    margin-right: 0;
    overflow: hidden;
    transition: max-width 0.24s var(--ease-out), opacity 0.2s ease, margin-right 0.22s ease;
  }
  .st-key-top_nav_bar .stButton > button[kind="secondary"]:hover p::before,
  .st-key-top_nav_bar .stButton > button[data-testid="stBaseButton-secondary"]:hover p::before {
    max-width: 22px;
    opacity: 1;
    margin-right: 6px;
  }

  /* Status pill (minimal dot+label di diam -> floating telemetry card saat di-hover) */
  .af-status-wrap {
    position: relative;
    display: inline-flex;
    align-items: center;
    height: 34px;
  }
  .af-status-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.42rem;
    height: 32px;
    font-family: var(--font-mono);
    font-size: 0.71rem;
    font-weight: 600;
    padding: 0 0.72rem;
    border-radius: var(--radius-pill);
    border: 1px solid #2A2A32;
    background: rgba(20, 20, 25, 0.8);
    color: #E4E4E7;
    white-space: nowrap;
    line-height: 1;
    cursor: default;
    transition: border-color 0.2s ease, background-color 0.2s ease;
  }
  .af-status-dot {
    width: 6px;
    height: 6px;
    border-radius: 999px;
    display: inline-block;
    flex: 0 0 auto;
  }
  .af-status-online { color: #DCFCE7; border-color: rgba(34, 197, 94, 0.36); background: rgba(34, 197, 94, 0.10); }
  .af-status-online .af-status-dot { background: var(--success); animation: afOnlinePulse 2.8s ease-in-out infinite; }
  .af-status-offline { color: #FECACA; border-color: rgba(239, 68, 68, 0.36); background: rgba(239, 68, 68, 0.11); }
  .af-status-offline .af-status-dot { background: var(--danger); }
  .af-status-error { color: #FDE68A; border-color: var(--accent-border); background: var(--accent-soft); }
  .af-status-error .af-status-dot { background: var(--accent); }
  .af-status-unconfigured { color: var(--text-nav); }
  .af-status-unconfigured .af-status-dot { background: var(--text-muted); }

  /* Floating Telemetry Popover on Status Hover */
  .af-status-popover {
    position: absolute;
    top: calc(100% + 10px);
    right: -36px;
    width: 272px;
    background: rgba(16, 16, 20, 0.98);
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
    border: 1px solid #32323C;
    border-radius: 14px;
    padding: 0.85rem 0.95rem;
    box-shadow: 0 18px 44px rgba(0, 0, 0, 0.72);
    opacity: 0;
    visibility: hidden;
    transform: translateY(-6px) scale(0.98);
    pointer-events: none;
    transition: opacity 0.2s ease, transform 0.22s var(--ease-out), visibility 0.2s ease;
    z-index: 999;
  }
  .af-status-wrap:hover .af-status-popover {
    opacity: 1;
    visibility: visible;
    transform: translateY(0) scale(1);
    pointer-events: auto;
  }
  .af-pop-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 0.55rem;
    margin-bottom: 0.55rem;
    border-bottom: 1px solid #24242C;
  }
  .af-pop-title {
    font-family: var(--font-mono);
    font-size: 0.66rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    color: var(--text-muted);
  }
  .af-pop-badge {
    font-family: var(--font-mono);
    font-size: 0.64rem;
    font-weight: 600;
    padding: 0.14rem 0.48rem;
    border-radius: var(--radius-pill);
    border: 1px solid transparent;
  }
  .af-pop-row {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 0.75rem;
    font-family: var(--font-mono);
    font-size: 0.7rem;
    padding: 0.2rem 0;
  }
  .af-pop-row span { color: var(--text-muted); }
  .af-pop-row b {
    color: #F5F5F5;
    font-weight: 500;
    text-align: right;
    overflow: hidden;
    text-overflow: ellipsis;
    max-width: 170px;
    white-space: nowrap;
  }
  .af-pop-msg {
    font-family: var(--font-sans);
    font-size: 0.74rem;
    line-height: 1.45;
    color: var(--text-secondary);
    margin-top: 0.55rem;
    padding-top: 0.5rem;
    border-top: 1px solid #24242C;
  }

  /* Refresh button aligned on exact 34px centerline */
  .st-key-top_nav_bar .st-key-btn_check_api_health button {
    min-height: 32px !important;
    height: 32px !important;
    width: 32px !important;
    padding: 0 !important;
    border-radius: var(--radius-pill) !important;
    background: transparent !important;
    border: 1px solid #2B2B33 !important;
    color: #A1A1AA !important;
    display: inline-flex !important;
    align-items: center !important;
    justify-content: center !important;
    transition: background-color 0.2s ease, border-color 0.2s ease, transform 0.3s var(--ease-out) !important;
  }
  .st-key-top_nav_bar .st-key-btn_check_api_health button p {
    color: #A1A1AA !important;
    font-size: 0.92rem !important;
    line-height: 1 !important;
    margin: 0 !important;
  }
  .st-key-top_nav_bar .st-key-btn_check_api_health button:hover {
    background: #22222A !important;
    border-color: #484854 !important;
    transform: rotate(180deg);
  }
  .st-key-top_nav_bar .st-key-btn_check_api_health button:hover p { color: #FFFFFF !important; }

  /* ---------- Task Breakdown Overview ---------- */
  .af-overview-title {
    font-family: var(--font-display);
    font-size: clamp(1.35rem, 2.5vw, 1.72rem);
    font-weight: 700;
    letter-spacing: -0.03em;
    color: #FFFFFF;
    line-height: 1.2;
    margin: 0;
  }
  .af-overview-summary {
    font-size: 0.93rem;
    line-height: 1.6;
    color: var(--text-secondary);
    margin: 0.5rem 0 0 0;
  }
  .af-meta-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-top: 1.05rem;
  }
  .af-meta-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.38rem;
    font-family: var(--font-mono);
    font-size: 0.72rem;
    color: var(--text-secondary);
    background: var(--surface-alt);
    border: 1px solid var(--border);
    border-radius: var(--radius-pill);
    padding: 0.28rem 0.74rem;
  }
  .af-meta-pill b { color: #FFFFFF; font-weight: 600; }
  .af-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.32rem;
    font-family: var(--font-mono);
    font-size: 0.71rem;
    font-weight: 600;
    border-radius: var(--radius-pill);
    padding: 0.25rem 0.7rem;
    border: 1px solid var(--border);
  }
  .af-badge-accent { color: var(--accent); background: var(--accent-soft); border-color: var(--accent-border); }
  .af-badge-high { color: #FCA5A5; background: var(--danger-soft); border-color: rgba(239, 68, 68, 0.32); }
  .af-badge-medium { color: var(--accent); background: var(--accent-soft); border-color: var(--accent-border); }
  .af-badge-low { color: #86EFAC; background: var(--success-soft); border-color: rgba(34, 197, 94, 0.32); }
  .af-badge-neutral { color: var(--text-secondary); background: var(--surface-alt); border-color: var(--border); }
  .af-meta-note { font-family: var(--font-mono); font-size: 0.74rem; color: var(--text-muted); margin-top: 0.75rem; }

  /* ---------- Subtask Checklist (Full-Card Clickable & Symmetrical Padding) ---------- */
  [data-testid="stVerticalBlock"][class*="st-key-subtask_card_"] {
    position: relative !important;
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-lg) !important;
    padding: 0.92rem 1.15rem !important;
    gap: 0 !important;
    cursor: pointer !important;
    transition: border-color 0.2s ease, background-color 0.2s ease, transform 0.16s var(--ease-out) !important;
  }
  [data-testid="stVerticalBlock"][class*="st-key-subtask_card_"]:hover {
    border-color: rgba(245, 166, 35, 0.48) !important;
    background: #141419 !important;
    transform: translateY(-1px);
  }
  [data-testid="stVerticalBlock"][class*="st-key-subtask_card_"]:has(input:checked) {
    background: #0D0D10 !important;
    border-color: #202026 !important;
  }
  [data-testid="stVerticalBlock"][class*="st-key-subtask_card_"]:has(input:checked):hover {
    border-color: #34343E !important;
    background: #111116 !important;
  }
  /* Hilangkan margin/padding bawah bawaan Streamlit di dalam card agar simetris */
  [class*="st-key-subtask_card_"] [data-testid="stHorizontalBlock"] {
    position: static !important;
    display: flex !important;
    flex-direction: row !important;
    flex-wrap: nowrap !important;
    align-items: flex-start !important;
    gap: 0.65rem !important;
    margin: 0 !important;
    padding: 0 !important;
  }
  [class*="st-key-subtask_card_"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child,
  [class*="st-key-subtask_card_"] [data-testid="stHorizontalBlock"] > [data-testid="column"]:first-child {
    position: static !important;
    flex: 0 0 22px !important;
    width: 22px !important;
    min-width: 22px !important;
    margin: 0 !important;
    padding: 0 !important;
  }
  [class*="st-key-subtask_card_"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:last-child,
  [class*="st-key-subtask_card_"] [data-testid="stHorizontalBlock"] > [data-testid="column"]:last-child {
    position: static !important;
    flex: 1 1 auto !important;
    width: auto !important;
    min-width: 0 !important;
    margin: 0 !important;
    padding: 0 !important;
  }
  [class*="st-key-subtask_card_"] [data-testid="stColumn"] [data-testid="stVerticalBlock"],
  [class*="st-key-subtask_card_"] [data-testid="column"] [data-testid="stVerticalBlock"],
  [class*="st-key-subtask_card_"] [data-testid="stColumn"] [data-testid="stLayoutWrapper"],
  [class*="st-key-subtask_card_"] [data-testid="stElementContainer"],
  [class*="st-key-subtask_card_"] [data-testid="stMarkdownContainer"],
  [class*="st-key-subtask_card_"] .stMarkdown {
    position: static !important;
    margin: 0 !important;
    padding: 0 !important;
    gap: 0 !important;
    min-height: 0 !important;
  }
  [class*="st-key-subtask_card_"] [data-testid="stCheckbox"] {
    position: static !important;
    margin: 0 !important;
    padding: 0.14rem 0 0 0 !important;
    min-height: 0 !important;
  }
  [class*="st-key-subtask_card_"] [data-testid="stCheckbox"] label {
    position: static !important;
    margin: 0 !important;
    padding: 0 !important;
    min-height: 20px !important;
    cursor: pointer !important;
  }
  /* Perluas hit area label checkbox ke seluruh permukaan card */
  [class*="st-key-subtask_card_"] [data-testid="stCheckbox"] label::after {
    content: "";
    position: absolute;
    inset: 0;
    z-index: 5;
    cursor: pointer;
    border-radius: var(--radius-lg);
  }
  .af-subtask-row {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 0.85rem;
    padding: 0;
    margin: 0;
  }
  .af-subtask-main { flex: 1 1 auto; min-width: 0; }
  .af-subtask-head {
    display: flex;
    align-items: baseline;
    gap: 0.55rem;
  }
  .af-subtask-num {
    font-family: var(--font-mono);
    font-size: 0.74rem;
    font-weight: 600;
    color: var(--accent);
    flex: 0 0 auto;
    line-height: 1.45;
  }
  .af-subtask-num.done { color: var(--text-muted); }
  .af-subtask-title {
    font-size: 0.94rem;
    font-weight: 500;
    line-height: 1.45;
    color: var(--text);
    transition: color 0.18s ease;
  }
  .af-subtask-title.done {
    color: var(--text-muted);
    text-decoration: line-through;
    font-weight: 400;
  }
  .af-subtask-desc {
    font-size: 0.82rem;
    line-height: 1.48;
    color: var(--text-secondary);
    margin: 0.28rem 0 0 0;
    padding-left: 1.55rem;
  }
  .af-subtask-desc.done { color: #52525B; }
  .af-subtask-duration {
    flex: 0 0 auto;
    font-family: var(--font-mono);
    font-size: 0.72rem;
    font-weight: 500;
    color: var(--silver);
    background: var(--surface-alt);
    border: 1px solid var(--border);
    border-radius: var(--radius-pill);
    padding: 0.2rem 0.65rem;
    white-space: nowrap;
  }
  .af-subtask-duration.done { color: var(--text-muted); border-color: #202020; background: #101010; }
  [data-testid="stCheckbox"] label { min-height: 22px; cursor: pointer; }
  [data-testid="stCheckbox"] [data-baseweb="checkbox"] > div:first-child {
    border-color: #3F3F46;
    border-radius: 5px;
    transition: background-color 0.16s ease, border-color 0.16s ease;
  }

  /* ---------- Kinetic Progress Bar ---------- */
  .af-progress-wrap {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    padding: 1.05rem 1.3rem;
    margin: 1rem 0;
    animation: afFadeSlideUp 0.35s var(--ease-out) both;
  }
  .af-progress-top {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 0.5rem;
    margin-bottom: 0.7rem;
  }
  .af-progress-label {
    font-family: var(--font-mono);
    font-size: 0.74rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--silver);
  }
  .af-progress-counts { font-family: var(--font-mono); font-size: 0.78rem; color: var(--text-secondary); }
  .af-progress-pct {
    font-family: var(--font-display);
    font-size: 1.15rem;
    font-weight: 700;
    color: var(--accent);
    margin-left: 0.6rem;
  }
  .af-progress-pct.done { color: var(--success); }
  .af-progress-track {
    width: 100%;
    height: 6px;
    background: var(--surface-alt);
    border-radius: 999px;
    overflow: hidden;
  }
  .af-progress-fill {
    height: 100%;
    background: linear-gradient(90deg, var(--accent), #FBBF24, var(--accent));
    background-size: 200% 100%;
    border-radius: 999px;
    transition: width 0.34s var(--ease-out), background-color 0.28s ease;
    animation: afShimmerBar 4s linear infinite;
  }
  .af-progress-fill.done {
    background: var(--success);
    animation: none;
  }

  /* ---------- AI Recommendation ---------- */
  .af-rec {
    background: var(--surface);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent);
    border-radius: var(--radius-md);
    padding: 1rem 1.25rem;
    margin-top: 1rem;
    animation: afFadeSlideUp 0.35s var(--ease-out) both;
  }
  .af-rec-label {
    font-family: var(--font-mono);
    font-size: 0.68rem;
    font-weight: 600;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: var(--accent);
    margin-bottom: 0.35rem;
  }
  .af-rec-text { font-size: 0.92rem; line-height: 1.55; color: var(--text); }

  /* ---------- Task List Cards (My Tasks & History) ---------- */
  .af-list-title {
    font-family: var(--font-display);
    font-size: 1.06rem;
    font-weight: 700;
    color: #FFFFFF;
    line-height: 1.3;
    margin: 0;
  }
  .af-list-meta {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 0.45rem 0.7rem;
    font-family: var(--font-mono);
    font-size: 0.74rem;
    color: var(--text-secondary);
    margin-top: 0.5rem;
  }
  .af-mini-track {
    width: 100%;
    height: 3px;
    background: var(--surface-alt);
    border-radius: 999px;
    overflow: hidden;
    margin-top: 0.72rem;
  }
  .af-mini-fill {
    height: 100%;
    background: var(--accent);
    border-radius: 999px;
    transition: width 0.25s ease;
  }
  .af-mini-fill.done { background: var(--success); }

  /* ---------- Empty State ---------- */
  .af-empty {
    background: var(--surface);
    border: 1px dashed var(--border);
    border-radius: var(--radius-lg);
    padding: 2.8rem 1.6rem;
    text-align: center;
    margin-top: 1.2rem;
    animation: afFadeSlideUp 0.35s var(--ease-out) both;
  }
  .af-empty-title { font-family: var(--font-display); font-size: 1.12rem; font-weight: 700; color: #FFFFFF; margin-bottom: 0.4rem; }
  .af-empty-text { font-size: 0.88rem; color: var(--text-secondary); max-width: 440px; margin: 0 auto; line-height: 1.55; }

  /* ---------- Radio Filter, Expander, Alerts, Divider ---------- */
  div[data-testid="stRadio"] > div { gap: 0.5rem; }
  div[data-testid="stRadio"] label { color: var(--text-secondary) !important; font-size: 0.84rem !important; }
  [data-testid="stExpander"] {
    background: #0D0D10 !important;
    border: 1px solid #26262C !important;
    border-radius: var(--radius-md) !important;
  }
  [data-testid="stExpander"] summary { font-size: 0.81rem !important; font-weight: 500 !important; color: var(--text-secondary) !important; }
  [data-testid="stExpander"] summary:hover { color: var(--text) !important; }
  [data-testid="stAlert"] { border-radius: var(--radius-md) !important; border: 1px solid var(--border) !important; background: var(--surface) !important; }
  [data-testid="stStatusWidget"], [data-testid="stStatus"] {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-md) !important;
  }
  hr { border-color: #1A1A1A !important; margin: 1.5rem 0 !important; }

  @media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
      animation-duration: 0.01ms !important;
      animation-iteration-count: 1 !important;
      transition-duration: 0.01ms !important;
    }
  }

  /* ---------- Responsive ---------- */
  @media (max-width: 1024px) {
    .main .block-container { padding: 0.75rem 1.4rem 3.5rem 1.4rem !important; }
    .af-orbit-outer { width: 320px; height: 320px; }
    .af-orbit-inner { width: 256px; height: 256px; }
    .af-brain-img { max-width: 340px; }
  }

  @media (max-width: 768px) {
    .st-key-top_nav_bar {
      border-radius: var(--radius-lg);
      padding: 0.55rem 0.7rem !important;
    }
    .st-key-top_nav_bar [data-testid="stHorizontalBlock"] {
      flex-wrap: wrap !important;
      justify-content: center !important;
      gap: 0.35rem !important;
    }
    .st-key-top_nav_bar [data-testid="stHorizontalBlock"] > [data-testid="column"]:nth-child(2),
    .st-key-top_nav_bar [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(2),
    .st-key-top_nav_bar [data-testid="stHorizontalBlock"] > [data-testid="column"]:nth-child(6),
    .st-key-top_nav_bar [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(6) {
      margin-left: 0 !important;
    }
    .af-status-popover { right: 0; width: 248px; }
    .af-how-grid { grid-template-columns: 1fr; }
    .af-hero-watermark { font-size: 4.5rem; }
    .st-key-hero_section { padding: 1.3rem 0 1.8rem 0; }
    .af-hero-visual { min-height: 240px; margin-top: 1.2rem; }
    .af-orbit-outer { width: 250px; height: 250px; }
    .af-orbit-inner { width: 198px; height: 198px; }
    .af-brain-img { max-width: 260px; }
  }

  @media (max-width: 640px) {
    .main .block-container { padding: 0.55rem 0.9rem 2.75rem 0.9rem !important; }
    .st-key-top_nav_bar { border-radius: var(--radius-lg); padding: 0.55rem 0.65rem; margin-bottom: 1rem; }
    .af-status-wrap { justify-content: flex-start; }
    .af-hero-title { font-size: 2.45rem; }
    .af-hero-sub { font-size: 0.92rem; }
    .st-key-hero_cta_primary button, .af-cta-secondary { width: 100%; }
    .af-subtask-row { flex-direction: column; gap: 0.4rem; }
    .af-subtask-desc { padding-left: 0; }
    .af-progress-top { flex-direction: column; align-items: flex-start; gap: 0.2rem; }
    .af-progress-pct { margin-left: 0; }
    .stButton > button, .stDownloadButton > button { min-height: 44px; }
    [data-testid="stCheckbox"] label { min-height: 36px; display: flex; align-items: center; }
  }
</style>
"""


def inject_theme() -> None:
    """Apply the dark editorial maximalism CSS design system."""
    import streamlit as st

    st.markdown(THEME_CSS, unsafe_allow_html=True)
