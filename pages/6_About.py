"""Project overview, objectives, technology stack, and future scope."""

import streamlit as st

from utils.ui import (
    card_grid,
    configure_page,
    page_banner,
    render_footer,
    render_header,
    section_title,
    t,
)

configure_page("nav.about")
render_header("about")

page_banner(t("about.title"))

card_grid(
    [
        (t("about.overview_t"), t("about.overview_d")),
        (t("about.problem_t"), t("about.problem_d")),
        (t("about.objectives_t"), t("about.objectives_d")),
    ],
    columns=3,
)

section_title(t("about.stack_t"))
stack = [
    ("about.row_frontend", "Streamlit"),
    ("about.row_backend", "Python"),
    ("about.row_dl", "PyTorch"),
    ("about.row_arch", "MobileNetV3 Small — timm mobilenetv3_small_100"),
    ("about.row_image", "OpenCV, Pillow, NumPy, Pandas"),
    ("about.row_deploy", "CPU-first inference; Streamlit-compatible hosting"),
]
rows = "".join(
    f"<tr><td>{t(label_key)}</td><td>{value}</td></tr>" for label_key, value in stack
)
st.markdown(f'<table class="cs-table">{rows}</table>', unsafe_allow_html=True)

section_title(t("arch.title"))
card_grid(
    [
        (t("arch.leaf_t"), t("arch.leaf_d")),
        (t("arch.crop_t"), t("arch.crop_d")),
        (t("arch.disease_t"), t("arch.disease_d")),
    ],
    columns=3,
)

card_grid(
    [
        (t("about.motivation_t"), t("about.motivation_d")),
        (t("about.future_t"), t("about.future_d")),
    ],
    columns=2,
)

render_footer()
