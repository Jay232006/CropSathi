"""Pipeline explanation."""

import streamlit as st

from utils.ui import configure_page, page_banner, render_footer, render_header, t

configure_page("nav.how")
render_header("how")

page_banner(t("how.title"), t("how.intro"))
st.markdown(
    f'<div class="cs-note"><strong>{t("how.principle")}</strong></div>',
    unsafe_allow_html=True,
)

rows = [st.columns(4), st.columns(4)]
for index in range(1, 9):
    column = rows[(index - 1) // 4][(index - 1) % 4]
    with column:
        st.markdown(
            f'<div class="cs-step"><em>{index}</em><strong>{t(f"how.s{index}t")}</strong>'
            f'<span>{t(f"how.s{index}d")}</span></div>',
            unsafe_allow_html=True,
        )

render_footer()
