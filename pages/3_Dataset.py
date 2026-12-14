"""Dataset explanation using the recorded collection sizes."""

import pandas as pd
import streamlit as st

from utils.ui import (
    card_grid,
    configure_page,
    page_banner,
    render_footer,
    render_header,
    t,
)

configure_page("nav.dataset")
render_header("dataset")

page_banner(t("dataset.title"), t("dataset.intro"))

card_grid(
    [
        (t("dataset.pv_t"), t("dataset.pv_d")),
        (t("dataset.pd_t"), t("dataset.pd_d")),
        (t("dataset.pw_t"), t("dataset.pw_d")),
        (t("dataset.combined_t"), t("dataset.combined_d")),
    ],
    columns=2,
)

plantdoc = pd.DataFrame(
    [
        {"Split": "Training", "Images": 1115},
        {"Split": "Validation", "Images": 279},
        {"Split": "Test", "Images": 131},
        {"Split": "Total", "Images": 1525},
    ]
)
combined = pd.DataFrame(
    [
        {"Source": "PlantDoc training", "Images": 1115},
        {"Source": "Cleaned PlantWild", "Images": 3259},
        {"Source": "Total", "Images": 4374},
    ]
)
left, right = st.columns(2)
with left:
    st.caption(t("dataset.pd_t"))
    st.dataframe(plantdoc, hide_index=True, width="stretch")
with right:
    st.caption(t("dataset.combined_t"))
    st.dataframe(combined, hide_index=True, width="stretch")

st.markdown(
    f'<div class="cs-note"><strong>CC BY-NC-ND 4.0</strong><p>{t("dataset.license")}</p></div>',
    unsafe_allow_html=True,
)
render_footer()
