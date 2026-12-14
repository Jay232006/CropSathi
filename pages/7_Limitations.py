"""Known limitations. These are part of the system, not fine print."""

import streamlit as st

from utils.ui import (
    card_grid,
    configure_page,
    page_banner,
    render_footer,
    render_header,
    t,
)

configure_page("nav.limitations")
render_header("limitations")

page_banner(t("limits.title"), t("limits.intro"))

card_grid(
    [(t(f"limits.i{index}t"), t(f"limits.i{index}d")) for index in range(1, 9)],
    columns=2,
)

st.markdown(f'<div class="cs-note"><p>{t("detect.disclaimer")}</p></div>', unsafe_allow_html=True)
render_footer()
