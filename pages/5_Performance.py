"""Stage 9 metrics from the supplied evaluation. No invented scores."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from utils.config import performance_report
from utils.ui import (
    configure_page,
    count_up_cards,
    page_banner,
    render_footer,
    render_header,
    section_title,
    t,
)

configure_page("nav.performance")
render_header("performance")

report = performance_report()["disease_model"]

page_banner(t("perf.title"), t("perf.intro"))
st.caption(f"{report['selected_stage']} · {report['architecture']} · {report['checkpoint']}")

validation = report["validation"]
test = report["test"]

# The three figures worth reading first, then everything else.
HIGHLIGHTS = (
    ("perf.test_acc", test["accuracy"] * 100, 2, "%"),
    ("perf.macro_f", test["macro_f1"] * 100, 2, "%"),
    ("perf.val_acc", validation["accuracy"] * 100, 2, "%"),
)
OTHER_METRICS = (
    ("perf.macro_p", test["macro_precision"] * 100, 2, "%"),
    ("perf.macro_r", test["macro_recall"] * 100, 2, "%"),
    ("perf.weight_p", test["weighted_precision"] * 100, 2, "%"),
    ("perf.weight_r", test["weighted_recall"] * 100, 2, "%"),
    ("perf.weight_f", test["weighted_f1"] * 100, 2, "%"),
    ("perf.val_macro", validation["macro_f1"] * 100, 2, "%"),
    ("perf.val_weighted", validation["weighted_f1"] * 100, 2, "%"),
)


section_title(t("perf.head_t"))
count_up_cards(HIGHLIGHTS)

section_title(t("perf.more_t"))
count_up_cards(OTHER_METRICS, size="sm")

# ----- Per-disease detail: a ranked lollipop plot instead of a bar chart -----
section_title(t("perf.class_t"))
per_class = pd.DataFrame(report["per_class"]).sort_values("f1")

band_colours = [
    "#39864A" if value >= 0.70 else "#D69A35" if value >= 0.40 else "#C65348"
    for value in per_class["f1"]
]

figure = go.Figure()
for disease, f1 in zip(per_class["disease"], per_class["f1"]):
    figure.add_shape(
        type="line",
        x0=0,
        x1=f1,
        y0=disease,
        y1=disease,
        line=dict(color="#E4EDE2", width=2),
    )
figure.add_trace(
    go.Scatter(
        x=per_class["f1"],
        y=per_class["disease"],
        mode="markers",
        marker=dict(
            size=9 + per_class["support"],
            color=band_colours,
            line=dict(color="#FFFFFF", width=1.5),
        ),
        customdata=per_class[["support", "precision", "recall"]],
        hovertemplate=(
            "<b>%{y}</b><br>F1 %{x:.2f}<br>Precision %{customdata[1]:.2f}"
            "<br>Recall %{customdata[2]:.2f}<br>Images %{customdata[0]}<extra></extra>"
        ),
        showlegend=False,
    )
)
figure.add_vline(
    x=test["macro_f1"],
    line_dash="dot",
    line_color="#68736B",
    annotation_text=f"{t('perf.macro_f')} {test['macro_f1']:.2f}",
    annotation_position="top right",
    annotation_font=dict(size=11, color="#68736B"),
)
figure.update_layout(
    height=520,
    margin=dict(l=10, r=24, t=46, b=24),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, Noto Sans Devanagari, sans-serif", color="#252B26", size=12),
    xaxis=dict(range=[0, 1], title="F1", gridcolor="#EDF3E8", zeroline=False),
    yaxis=dict(title="", tickfont=dict(size=11)),
)
st.plotly_chart(figure, width="stretch")
st.caption(t("perf.bands"))

st.dataframe(
    per_class.sort_values("f1", ascending=False),
    hide_index=True,
    width="stretch",
)

section_title(t("perf.leaf_t"))
st.markdown(f'<p class="cs-lead">{t("perf.leaf_d")}</p>', unsafe_allow_html=True)

section_title(t("perf.notes_t"))
for note in report["notes"]:
    st.markdown(f'<div class="cs-card"><p>{note}</p></div>', unsafe_allow_html=True)
st.markdown(
    f'<div class="cs-note"><p>{t("perf.no_cm")}</p><p>{t("perf.field")}</p></div>',
    unsafe_allow_html=True,
)
render_footer()
