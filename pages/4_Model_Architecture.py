"""Architecture page. Every number here is read from the project configuration."""

import pandas as pd
import streamlit as st

from utils.config import (
    crop_disease_map,
    crop_model_path,
    disease_classes,
    disease_model_path,
    healthy_class,
    leaf_model_path,
    load_config,
    performance_report,
)
from utils.ui import (
    card_grid,
    configure_page,
    count_up_cards,
    page_banner,
    render_footer,
    render_header,
    section_title,
    t,
)

# Leaf detector, crop identifier and disease classifier: three separate checkpoints.
MODEL_COUNT = 3
# Both existing models preprocess at 224 by 224 pixels.
INPUT_SIZE = 224
# Operating point of the disease classifier and of the crop identifier.
DECISION_THRESHOLD = 0.80

# Node titles are the same stage names the detection page shows.
PIPELINE_NODES = (
    ("detect.stage_quality", "224 × 224", "arch.gate_quality"),
    ("detect.stage_leaf", "cropsathi_leaf_model.pth", "arch.gate_leaf"),
    ("detect.stage_crop", "crop_classifier.pth", "arch.gate_crop"),
    ("detect.stage_disease", "cropsathi_final_selected_model.pth", "arch.gate_disease"),
)

SUPPORT_ASSETS = ("arch.sup_models", "arch.sup_db", "arch.sup_lang")

# Role, checkpoint file, output count, decision rule, path on disk.
INVENTORY = (
    ("arch.leaf_t", "cropsathi_leaf_model.pth", 2, "argmax", leaf_model_path()),
    ("arch.crop_t", "crop_classifier.pth", 5, "0.80", crop_model_path()),
    ("arch.disease_t", "cropsathi_final_selected_model.pth", 16, "0.80", disease_model_path()),
)

# Stage, what is checked, and the status the user sees when the check fails.
GATES = (
    ("arch.g_file", "arch.chk_file", "status.invalid_format"),
    ("detect.stage_quality", "arch.chk_quality", "status.unsuitable_image"),
    ("detect.stage_leaf", "arch.chk_leaf", "status.non_leaf"),
    ("detect.stage_crop", "arch.chk_crop", "status.unidentified_crop"),
    ("arch.g_cross", "arch.chk_cross", "status.mismatch"),
    ("arch.g_conf", "arch.chk_conf", "status.not_sure"),
)


def _render_map() -> None:
    """Layered view of the pipeline: input, guarded backend stages, then the result."""
    nodes = "".join(
        f'<div class="cs-map-node" style="--d:{240 + index * 110}">'
        f'<span class="cs-map-num">{index + 1}</span>'
        f"<strong>{t(title_key)}</strong>"
        f'<span class="cs-map-meta">{meta}</span>'
        f'<span class="cs-map-gate"><b>{t("detect.s_stop")}</b>{t(gate_key)}</span>'
        "</div>"
        for index, (title_key, meta, gate_key) in enumerate(PIPELINE_NODES)
    )
    chips = "".join(
        f'<div class="cs-map-chip" style="--d:{760 + index * 90}">{t(key)}</div>'
        for index, key in enumerate(SUPPORT_ASSETS)
    )
    st.iframe(
        f"""
        <style>
          @import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Inter:wght@400;500;600&family=Noto+Sans+Devanagari:wght@400;500&display=swap');
          * {{ box-sizing: border-box; }}
          html, body {{ margin: 0; background: transparent; }}
          body {{ font-family: Inter, 'Noto Sans Devanagari', system-ui, sans-serif; color: #252B26; }}
          .cs-map {{ display: flex; flex-direction: column; align-items: center; gap: 0.55rem; }}
          .cs-map-input, .cs-map-result, .cs-map-node, .cs-map-chip {{
            background: #FFFFFF; border: 1px solid #DFE7DD; border-radius: 12px;
            opacity: 0; transform: translateY(10px);
            animation: csRise 0.55s ease forwards; animation-delay: calc(var(--d, 0) * 1ms); }}
          .cs-map-input, .cs-map-result {{ width: 100%; max-width: 420px; padding: 0.8rem 1rem; text-align: center; }}
          .cs-map-input strong, .cs-map-result strong {{ display: block; color: #174D32; font-size: 0.98rem; }}
          .cs-map-input span, .cs-map-result span {{ display: block; margin-top: 0.15rem;
            color: #68736B; font-size: 0.8rem; }}
          .cs-map-arrow {{ width: 2px; height: 22px;
            background: linear-gradient(#CFE0C6, #78A942); opacity: 0;
            animation: csRise 0.4s ease forwards; animation-delay: calc(var(--d, 0) * 1ms); }}
          .cs-map-band {{ position: relative; width: 100%; border: 1.5px dashed #A9C79A;
            border-radius: 16px; padding: 1.5rem 1rem 1.05rem; background: rgba(237, 243, 232, 0.45); }}
          .cs-map-band-tag {{ position: absolute; top: -0.72rem; left: 1.1rem; background: #174D32;
            color: #FFFFFF; font-size: 0.74rem; font-weight: 600; padding: 0.14rem 0.6rem; border-radius: 999px; }}
          .cs-map-row {{ display: grid; gap: 0.8rem;
            grid-template-columns: repeat(auto-fit, minmax(185px, 1fr)); }}
          .cs-map-node {{ position: relative; padding: 1rem 0.9rem 0.85rem; }}
          .cs-map-num {{ position: absolute; top: -0.62rem; left: 0.85rem; width: 1.32rem; height: 1.32rem;
            border-radius: 999px; background: #FFFFFF; border: 1.5px solid #78A942; color: #174D32;
            font-size: 0.72rem; font-weight: 700; display: flex; align-items: center; justify-content: center; }}
          .cs-map-node strong {{ display: block; color: #174D32; font-size: 0.92rem; }}
          .cs-map-meta {{ display: block; margin-top: 0.12rem; color: #68736B; font-size: 0.73rem;
            word-break: break-all; }}
          .cs-map-gate {{ display: block; margin-top: 0.5rem; padding-top: 0.5rem;
            border-top: 1px dashed #DFE7DD; color: #8A6520; font-size: 0.76rem; line-height: 1.35; }}
          .cs-map-gate b {{ display: block; color: #D69A35; font-size: 0.67rem;
            letter-spacing: 0.05em; text-transform: uppercase; }}
          .cs-map-support-title {{ align-self: flex-start; margin: 0.5rem 0 0; color: #68736B;
            font-size: 0.78rem; font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; }}
          .cs-map-support {{ display: grid; gap: 0.7rem; width: 100%;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); }}
          .cs-map-chip {{ border-style: dashed; border-color: #CFE0C6; padding: 0.6rem 0.8rem;
            color: #174D32; font-size: 0.82rem; text-align: center; }}
          @keyframes csRise {{ to {{ opacity: 1; transform: none; }} }}
          @media (prefers-reduced-motion: reduce) {{
            .cs-map-input, .cs-map-result, .cs-map-node, .cs-map-chip, .cs-map-arrow {{
              animation-duration: 0.01s; }} }}
        </style>
        <div class="cs-map">
          <div class="cs-map-input" style="--d:60">
            <strong>{t("arch.node_input")}</strong>
            <span>JPG · PNG &middot; English &middot; हिंदी &middot; मराठी</span>
          </div>
          <span class="cs-map-arrow" style="--d:200"></span>
          <div class="cs-map-band">
            <span class="cs-map-band-tag">{t("arch.backend")}</span>
            <div class="cs-map-row">{nodes}</div>
          </div>
          <span class="cs-map-arrow" style="--d:700"></span>
          <div class="cs-map-result" style="--d:720">
            <strong>{t("arch.node_result")}</strong>
            <span>{t("arch.result_d")}</span>
          </div>
          <p class="cs-map-support-title">{t("arch.sup_t")}</p>
          <div class="cs-map-support">{chips}</div>
        </div>
        """,
        height="content",
    )


def _inventory_table() -> None:
    """One row per checkpoint, with the rule that turns its scores into a decision."""
    rows = [
        {
            t("arch.col_role"): t(role_key),
            t("arch.col_file"): file_name,
            t("arch.col_outputs"): outputs,
            t("arch.col_threshold"): rule,
            t("arch.col_state"): t("arch.state_in" if path.is_file() else "arch.state_out"),
        }
        for role_key, file_name, outputs, rule, path in INVENTORY
    ]
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")


def _gate_table() -> None:
    """Every point where the pipeline is allowed to stop, and what the user sees."""
    rows = [
        {
            t("arch.col_stage"): t(stage_key),
            t("arch.col_check"): t(check_key),
            t("arch.col_fail"): t(status_key),
        }
        for stage_key, check_key, status_key in GATES
    ]
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")


configure_page("nav.architecture")
render_header("architecture")

page_banner(t("arch.title"), t("arch.intro"))

# The few numbers worth reading first, then the rest.
GLANCE = (
    ("arch.st_models", MODEL_COUNT, 0, ""),
    ("arch.st_classes", len(disease_classes()), 0, ""),
    ("arch.st_crops", len(crop_disease_map()), 0, ""),
)
NUMBERS = (
    ("arch.st_size", INPUT_SIZE, 0, " px"),
    ("arch.st_thresh", DECISION_THRESHOLD, 2, ""),
    ("arch.st_leaf_acc", round(performance_report()["leaf_model"]["validation_accuracy"] * 100, 2), 2, "%"),
)

section_title(t("arch.glance_t"))
count_up_cards(GLANCE)

section_title(t("arch.nums_t"))
count_up_cards(NUMBERS, size="sm")

section_title(t("arch.diagram_t"))
st.caption(t("arch.diagram_d"))
_render_map()

section_title(t("arch.inv_t"))
st.markdown(f'<p class="cs-lead">{t("arch.inv_d")}</p>', unsafe_allow_html=True)
_inventory_table()

section_title(t("arch.gates_t"))
st.markdown(f'<p class="cs-lead">{t("arch.gates_d")}</p>', unsafe_allow_html=True)
_gate_table()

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
        (t("arch.qual_t"), t("arch.qual_d")),
        (t("arch.cons_t"), t("arch.cons_d")),
    ],
    columns=2,
)
card_grid(
    [
        (t("arch.pre_t"), t("arch.pre_d")),
        (t("arch.conf_t"), t("arch.conf_d")),
    ],
    columns=2,
)

section_title(t("arch.runtime_t"))
bullets = "".join(f"<li>{t(f'arch.run{index}')}</li>" for index in range(1, 7))
st.markdown(
    '<div class="cs-note"><ul style="margin:0; padding-left:1.1rem; color:#6E5A2C;'
    f' font-size:0.9rem; line-height:1.65;">{bullets}</ul></div>',
    unsafe_allow_html=True,
)

with st.expander(t("arch.config_t")):
    st.json(load_config())

section_title(t("arch.order_t"))
rows = []
for index, name in enumerate(disease_classes()):
    crop = healthy_class() if name == healthy_class() else next(
        (crop_name for crop_name, diseases in crop_disease_map().items() if name in diseases),
        "",
    )
    rows.append({"Index": index, "Class": name, "Crop": crop})
st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")

st.markdown(
    f'<div class="cs-note"><strong>{t("how.principle")}</strong></div>',
    unsafe_allow_html=True,
)
render_footer()
