"""Disease detection page. Runs the real pipeline and keeps the last result when the language changes."""

import hashlib

import streamlit as st

from utils.config import disease_summary
from utils.pipeline import run_pipeline
from utils.translations import crop_name
from utils.ui import (
    configure_page,
    page_banner,
    percent,
    render_footer,
    render_header,
    section_title,
    t,
)

LEAF_MODEL = "cropsathi_leaf_model.pth"
CROP_MODEL = "crop_classifier.pth"
DISEASE_MODEL = "cropsathi_final_selected_model.pth"

_STAGES = (
    ("quality", "detect.stage_quality"),
    ("leaf", "detect.stage_leaf"),
    ("crop", "detect.stage_crop"),
    ("disease", "detect.stage_disease"),
)

_BADGE = {
    "pass": "detect.s_pass",
    "stop": "detect.s_stop",
    "missing": "detect.s_missing",
    "derived": "detect.s_derived",
    "skip": "detect.s_skip",
}

_RESULT_STATES = {"disease_detected", "healthy", "not_sure", "mismatch"}


def _error_stage(result: dict) -> str:
    """Which stage was running when a model error was raised."""
    if result.get("leaf") is None:
        return "leaf"
    if result.get("crop") is None and result.get("crop_source") != "derived":
        return "crop"
    return "disease"


def _stage_states(result: dict) -> dict:
    """State and plain-language detail for every pipeline stage."""
    status = result["status"]
    quality = result.get("quality") or {}
    leaf = result.get("leaf")
    crop = result.get("crop")
    disease = result.get("disease")
    missing = set(result.get("missing_files") or [])
    lang = st.session_state["lang"]
    states: dict[str, tuple[str, str]] = {}

    if status == "invalid_format":
        states["quality"] = ("stop", t("msg.invalid_format"))
    elif quality.get("blur_score") is None:
        states["quality"] = ("stop", t("msg.invalid"))
    elif not quality.get("allow_prediction"):
        states["quality"] = ("stop", t(f"msg.{quality['primary_issue']}"))
    else:
        states["quality"] = (
            "pass",
            f"{t('detect.blur')}: {quality['blur_score']} \u00b7 "
            f"{t('detect.brightness')}: {quality['brightness']} \u00b7 "
            f"{t('detect.resolution')}: {quality['width']} × {quality['height']}",
        )

    if leaf is not None:
        detail = f"{t('detect.leaf_conf')}: {percent(leaf['confidence'])} ({leaf['label']})"
        if leaf["is_leaf"]:
            states["leaf"] = ("pass", detail)
        else:
            states["leaf"] = ("stop", f"{detail} — {t('msg.non_leaf')}")
    elif LEAF_MODEL in missing:
        states["leaf"] = ("missing", LEAF_MODEL)
    elif status == "model_error" and _error_stage(result) == "leaf":
        states["leaf"] = ("stop", t("msg.model_error"))
    else:
        states["leaf"] = ("skip", "")

    if crop is not None and crop.get("derived"):
        states["crop"] = (
            "derived",
            f"{crop_name(crop['label'], lang)} — {t('detect.crop_derived')}",
        )
    elif crop is not None:
        detail = f"{crop_name(crop['label'], lang)} ({percent(crop['confidence'])})"
        if crop["is_confident"]:
            states["crop"] = ("pass", detail)
        else:
            states["crop"] = ("stop", f"{detail} — {t('detect.leading')}")
    elif CROP_MODEL in missing:
        states["crop"] = ("missing", CROP_MODEL)
    elif disease is not None:
        states["crop"] = ("skip", t("detect.crop_unknown"))
    elif status == "model_error" and _error_stage(result) == "crop":
        states["crop"] = ("stop", t("msg.model_error"))
    else:
        states["crop"] = ("skip", "")

    if disease is not None:
        states["disease"] = (
            "pass",
            f"{disease['label']} \u00b7 {t('detect.confidence_label')}: "
            f"{percent(disease['confidence'])}",
        )
    elif DISEASE_MODEL in missing:
        states["disease"] = ("missing", DISEASE_MODEL)
    elif status == "model_error" and _error_stage(result) == "disease":
        states["disease"] = ("stop", t("msg.model_error"))
    else:
        states["disease"] = ("skip", "")

    return states


def _render_stages(result: dict) -> None:
    states = _stage_states(result)
    rows = []
    for index, (key, label_key) in enumerate(_STAGES, start=1):
        state, detail = states[key]
        detail_html = f'<p class="cs-stage-detail">{detail}</p>' if detail else ""
        rows.append(
            f'<div class="cs-stage cs-s-{state}"><div class="cs-stage-top">'
            f'<span class="cs-stage-name"><span class="cs-stage-num">{index}</span>'
            f'{t(label_key)}</span>'
            f'<span class="cs-badge">{t(_BADGE[state])}</span></div>{detail_html}</div>'
        )
    section_title(t("detect.stages_title"))
    st.markdown(f'<div class="cs-stages">{"".join(rows)}</div>', unsafe_allow_html=True)


def _render_result(result: dict | None) -> None:
    if not result:
        return
    status = result["status"]
    tone = {
        "disease_detected": "warn",
        "healthy": "good",
        "not_sure": "warn",
        "mismatch": "mismatch",
    }.get(status, "stop")
    issue = (result.get("quality") or {}).get("primary_issue")
    if status == "unsuitable_image" and issue:
        message = t(f"msg.{issue}")
    else:
        message = t(f"msg.{status}")

    st.markdown(
        f'<div class="cs-result {tone}"><h3>{t(f"status.{status}")}</h3><p>{message}</p></div>',
        unsafe_allow_html=True,
    )

    _render_stages(result)

    quality = result.get("quality") or {}
    disease = result.get("disease")
    lang = st.session_state["lang"]

    if disease is not None and status in _RESULT_STATES:
        summary = disease_summary(disease["label"], lang)
        if summary and status != "mismatch":
            st.write(f"**{t('detect.explanation')}:** {summary}")
        if disease.get("top3"):
            st.write(f"**{t('detect.top3')}**")
            for item in disease["top3"]:
                st.write(f"- {item['label']}: {percent(item['confidence'])}")

    if quality.get("blur_score") is not None or result.get("missing_files") or result.get("error"):
        with st.expander(t("detect.details")):
            if quality.get("blur_score") is not None:
                st.write(f"{t('detect.blur')}: {quality['blur_score']}")
                st.write(f"{t('detect.brightness')}: {quality['brightness']}")
                st.write(f"{t('detect.resolution')}: {quality['width']} × {quality['height']}")
            if result.get("missing_files"):
                st.write(t("detect.s_missing") + ": " + ", ".join(result["missing_files"]))
            if result.get("error"):
                st.caption(result["error"])

    st.write(f"**{t('detect.next')}:** {t(f'next.{status}')}")
    st.info(t("detect.disclaimer"))


configure_page("nav.detect")
render_header("detect")

page_banner(t("detect.title"), t("detect.intro"))

if "uploader_key" not in st.session_state:
    st.session_state["uploader_key"] = 0

uploaded = st.file_uploader(
    t("detect.upload"),
    type=["jpg", "jpeg", "png"],
    key=f"uploader_{st.session_state['uploader_key']}",
)
st.caption(f"{t('detect.formats')}  \u2022  {t('detect.maxsize')}")

if uploaded is not None:
    data = uploaded.getvalue()
    digest = hashlib.sha256(data).hexdigest()
    if st.session_state.get("image_digest") != digest:
        st.session_state["image_digest"] = digest
        st.session_state["image_bytes"] = data
        st.session_state["image_name"] = uploaded.name
        st.session_state.pop("result", None)

if st.session_state.get("image_bytes"):
    preview, details = st.columns([1, 1.15])
    with preview:
        st.markdown(f"**{t('detect.preview')}**")
        st.image(st.session_state["image_bytes"], width="stretch")
        st.caption(st.session_state.get("image_name", ""))
        analyze_col, clear_col = st.columns(2)
        with analyze_col:
            analyze = st.button(t("detect.analyze"), type="primary", key="analyze_image")
        with clear_col:
            if st.button(t("detect.clear")):
                for key in ("image_bytes", "image_digest", "image_name", "result"):
                    st.session_state.pop(key, None)
                st.session_state["uploader_key"] += 1
                st.rerun()
        if analyze:
            with st.spinner(t("detect.processing")):
                st.session_state["result"] = run_pipeline(
                    st.session_state["image_bytes"],
                    st.session_state.get("image_name", "upload.jpg"),
                )
    with details:
        _render_result(st.session_state.get("result"))

render_footer()
