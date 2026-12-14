"""Shared CropSathi page chrome."""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from utils.config import ROOT, crop_classes
from utils.translations import translate

PAGES = [
    ("home", "app.py", "nav.home"),
    ("detect", "pages/1_Disease_Detection.py", "nav.detect"),
    ("how", "pages/2_How_It_Works.py", "nav.how"),
    ("dataset", "pages/3_Dataset.py", "nav.dataset"),
    ("architecture", "pages/4_Model_Architecture.py", "nav.architecture"),
    ("performance", "pages/5_Performance.py", "nav.performance"),
    ("about", "pages/6_About.py", "nav.about"),
    ("limitations", "pages/7_Limitations.py", "nav.limitations"),
]

PAGE_PATHS = {page_id: path for page_id, path, _ in PAGES}
PAGE_LABELS = {page_id: label_key for page_id, _, label_key in PAGES}

HOME_PAGE = "app.py"
# "Detect Disease" lives on the Home flow, so Home stays highlighted there too.
HOME_IDS = ("home", "detect")

# Top-level navbar entries beyond Home: (group id, label key, sub-page ids).
NAV_GROUPS = (
    ("model", "nav.model", ("performance", "dataset")),
    ("about", "nav.about", ("how", "architecture", "limitations")),
)

LOGO = """
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="CropSathi">
  <defs>
    <linearGradient id="cs-bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#256F49"/>
      <stop offset="1" stop-color="#0D3320"/>
    </linearGradient>
    <linearGradient id="cs-blade" x1="0.1" y1="0" x2="0.9" y2="1">
      <stop offset="0" stop-color="#B7E36B"/>
      <stop offset="0.45" stop-color="#77C24E"/>
      <stop offset="1" stop-color="#2E7A3D"/>
    </linearGradient>
    <linearGradient id="cs-check" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#F4FAEA"/>
      <stop offset="1" stop-color="#CFE7B0"/>
    </linearGradient>
  </defs>
  <rect width="64" height="64" rx="16" fill="url(#cs-bg)"/>
  <circle cx="30" cy="30" r="26" fill="#8ED05E" opacity="0.10"/>
  <path d="M50 9C34 12 19 23 16 39c-2 9 1 15 6 19 1-19 13-36 28-49z" fill="url(#cs-blade)"/>
  <path d="M50 9C42 22 31 36 19 46" fill="none" stroke="#EAF7D8" stroke-width="2.3"
        stroke-linecap="round" opacity="0.85"/>
  <g fill="none" stroke="#EAF7D8" stroke-width="1.25" stroke-linecap="round" opacity="0.6">
    <path d="M45 14c-2 4-5 7-9 9"/>
    <path d="M41 20c-2 4-5 7-9 9"/>
    <path d="M37 26c-2 4-5 7-9 9"/>
    <path d="M33 32c-2 4-5 7-9 9"/>
    <path d="M40 24c4-1 8-4 11-8"/>
    <path d="M35 30c4-1 8-4 11-8"/>
    <path d="M30 36c4-1 8-4 11-8"/>
  </g>
  <circle cx="47" cy="47" r="10.5" fill="url(#cs-check)" stroke="#0D3320" stroke-width="1.6"/>
  <path d="M41.8 47.2l3.6 3.7 6.9-7.5" fill="none" stroke="#1E6440" stroke-width="2.6"
        stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""


def t(key: str, **kwargs) -> str:
    return translate(key, st.session_state.get("lang", "en"), **kwargs)


def configure_page(title_key: str) -> None:
    if "lang" not in st.session_state:
        st.session_state["lang"] = "en"
    st.set_page_config(
        page_title=f"CropSathi — {translate(title_key, st.session_state['lang'])}",
        page_icon=":material/eco:",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    css_path = Path(ROOT / "assets" / "styles.css")
    css = css_path.read_text(encoding="utf-8")
    st.markdown(
        "<style>@import url('https://fonts.googleapis.com/css2?"
        "family=DM+Serif+Display&"
        "family=Inter:wght@400;500;600;700&"
        "family=Noto+Sans+Devanagari:wght@400;500;600&"
        "family=Noto+Serif+Devanagari:wght@400;600&display=swap');\n"
        f"{css}</style>",
        unsafe_allow_html=True,
    )


def render_header(active: str) -> None:
    with st.container(key="csheader"):
        brand_col, tools_col = st.columns([3, 5])
        with brand_col:
            st.markdown(
                f'<a class="cs-navbrand" href="/" target="_self" title="CropSathi home">'
                f"{LOGO}<span>CropSathi</span></a>",
                unsafe_allow_html=True,
            )
        with tools_col:
            with st.container(key="cslang"):
                choices = st.columns(3)
                languages = (("en", "English"), ("hi", "हिंदी"), ("mr", "मराठी"))
                for column, (code, label) in zip(choices, languages):
                    with column:
                        kind = "primary" if st.session_state["lang"] == code else "secondary"
                        if st.button(label, key=f"{active}_lang_{code}", type=kind):
                            st.session_state["lang"] = code
                            st.rerun()

        with st.container(key="csnav"):
            home_col, model_col, about_col = st.columns(3)
            with home_col:
                kind = "primary" if active in HOME_IDS else "secondary"
                if st.button(t("nav.home"), key=f"{active}_nav_home", type=kind):
                    st.switch_page(HOME_PAGE)
            with model_col:
                _nav_group(active, "model", "nav.model", ("performance", "dataset"))
            with about_col:
                _nav_group(active, "about", "nav.about", ("how", "architecture", "limitations"))


def _nav_group(active: str, group_id: str, label_key: str, page_ids) -> None:
    """Top-level nav entry that opens a popover with underlined sub-options."""
    suffix = "_active" if active in page_ids else ""
    with st.container(key=f"csnav_{group_id}{suffix}"):
        with st.popover(t(label_key)):
            for page_id in page_ids:
                if st.button(t(PAGE_LABELS[page_id]), key=f"{active}_nav_{page_id}"):
                    st.switch_page(PAGE_PATHS[page_id])


def render_footer() -> None:
    with st.container(key="csfooter"):
        brand_col, explore_col, crops_col = st.columns([2, 1, 1])
        with brand_col:
            st.markdown(
                f'<div class="cs-fbrand">{LOGO}<div><strong>CropSathi</strong>'
                f"<p>{t('home.footer')}</p></div></div>",
                unsafe_allow_html=True,
            )
        with explore_col:
            st.markdown(f'<p class="cs-fhead">{t("home.explore")}</p>', unsafe_allow_html=True)
            for page_id, path, label_key in PAGES:
                if st.button(t(label_key), key=f"foot_{page_id}"):
                    st.switch_page(path)
        with crops_col:
            names = " · ".join(
                translate(f"crop.{crop}", st.session_state["lang"]) for crop in crop_classes()
            )
            st.markdown(
                f'<p class="cs-fhead">{t("home.crops_title")}</p>'
                f'<div class="cs-flist"><span>{names}</span></div>'
                f'<p class="cs-fhead">{t("home.stat_langs")}</p>'
                f'<div class="cs-flist"><span>English</span><span>हिंदी</span><span>मराठी</span></div>',
                unsafe_allow_html=True,
            )
        st.markdown(f'<div class="cs-flegal"><p>{t("home.copyright")}</p></div>', unsafe_allow_html=True)


def page_banner(title: str, lead: str = "") -> None:
    lead_html = f"<p>{lead}</p>" if lead else ""
    st.markdown(
        f'<section class="cs-banner"><h2>{title}</h2>{lead_html}</section>',
        unsafe_allow_html=True,
    )


def card_grid(items, columns: int = 3) -> None:
    """Render (title, body) rows as cards laid out in a grid."""
    for start in range(0, len(items), columns):
        row = st.columns(columns)
        for column, item in zip(row, items[start : start + columns]):
            title, body = (list(item) + ["", ""])[:2]
            with column:
                st.markdown(
                    f'<div class="cs-card"><strong>{title}</strong><p>{body}</p></div>',
                    unsafe_allow_html=True,
                )
        st.write("")


def section_title(title: str) -> None:
    st.markdown(f'<h3 class="cs-section-title">{title}</h3>', unsafe_allow_html=True)


def count_up_cards(stats, size: str = "lg") -> None:
    """Stat cards whose numbers count rapidly from 0 up to the real value.

    Each item is (label key, value, decimal places, suffix).
    """
    cards = "".join(
        f'<div class="cs-count-card {size}">'
        f'<span class="cs-count-value" data-target="{value}" data-decimals="{decimals}"'
        f' data-suffix="{suffix}">{value:.{decimals}f}{suffix}</span>'
        f'<span class="cs-count-label">{t(key)}</span>'
        "</div>"
        for key, value, decimals, suffix in stats
    )
    st.iframe(
        f"""
        <style>
          @import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Inter:wght@400;500;600&family=Noto+Sans+Devanagari:wght@400;500&family=Noto+Serif+Devanagari:wght@400&display=swap');
          * {{ box-sizing: border-box; }}
          html, body {{ margin: 0; background: transparent; }}
          body {{ font-family: Inter, 'Noto Sans Devanagari', system-ui, sans-serif; color: #252B26; }}
          .cs-count-grid {{ display: grid; gap: 0.9rem;
                            grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); }}
          .cs-count-card {{ background: #FFFFFF; border: 1px solid #DFE7DD;
                            border-radius: 12px; padding: 1rem 1.15rem 0.95rem; }}
          .cs-count-value {{ display: block; font-family: 'DM Serif Display', 'Noto Serif Devanagari', Georgia, serif;
                             color: #174D32; line-height: 1.1; font-variant-numeric: tabular-nums; }}
          .cs-count-card.lg .cs-count-value {{ font-size: 2.55rem; }}
          .cs-count-card.sm .cs-count-value {{ font-size: 1.6rem; }}
          .cs-count-label {{ display: block; margin-top: 0.35rem; color: #68736B;
                             font-size: 0.85rem; line-height: 1.4; }}
        </style>
        <div class="cs-count-grid">{cards}</div>
        <script>
          var ease = function (p) {{ return 1 - Math.pow(1 - p, 3); }};
          document.querySelectorAll('.cs-count-value').forEach(function (el) {{
            var target = parseFloat(el.dataset.target);
            var decimals = parseInt(el.dataset.decimals, 10);
            var suffix = el.dataset.suffix || '';
            var start = null;
            function step(now) {{
              if (start === null) {{ start = now; }}
              var p = Math.min((now - start) / 1200, 1);
              el.textContent = (target * ease(p)).toFixed(decimals) + suffix;
              if (p < 1) {{ requestAnimationFrame(step); }}
            }}
            requestAnimationFrame(step);
          }});
        </script>
        """,
        height="content",
    )


def percent(value: float) -> str:
    return f"{value * 100:.2f}%"
