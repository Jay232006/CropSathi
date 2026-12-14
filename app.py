"""CropSathi landing page — Modern Classic Agricultural Technology."""

from urllib.parse import quote

import streamlit as st

from utils.config import crop_classes, disease_classes
from utils.translations import translate
from utils.ui import configure_page, render_footer, render_header, t

configure_page("nav.home")
render_header("home")

DETECT_PAGE = "pages/1_Disease_Detection.py"


def img(prompt: str, size: str = "landscape_4_3") -> str:
    return (
        "https://coresg-normal.trae.ai/api/ide/v1/text_to_image"
        f"?prompt={quote(prompt)}&image_size={size}"
    )


FIELD_IMAGE = img(
    "photograph of a lush green agricultural field with neat rows of healthy leafy crops, "
    "warm morning light, wide angle, professional nature photography, sharp detail",
    "landscape_4_3",
)
LEAF_IMAGE = img(
    "macro close-up photograph of a single healthy green crop leaf with visible veins and "
    "fresh texture, soft natural light, shallow depth of field",
    "square",
)

CROP_IMAGES = {
    "Tomato": img("ripe red tomatoes growing on a vine inside a greenhouse, natural daylight"),
    "Potato": img("healthy potato plants with green foliage growing in a farm field, natural daylight"),
    "Corn": img("maize corn field with tall green plants and cobs under a clear sunny sky"),
    "Apple": img("ripe red apples hanging on a branch of an apple tree in an orchard, natural light"),
    "Grape": img("green grape clusters growing on a vine in a vineyard, warm sunlight"),
}

# ----- Component A: Hero -----
hero_left, hero_right = st.columns([1.05, 1], gap="large")
with hero_left:
    st.markdown(
        f"""
        <section class="cs-hero">
          <span class="cs-eyebrow">{t("home.eyebrow")}</span>
          <h1>{t("home.hero_title")}</h1>
          <p>{t("home.text")}</p>
        </section>
        """,
        unsafe_allow_html=True,
    )
    cta_primary, cta_secondary = st.columns([1, 1])
    with cta_primary:
        if st.button(t("home.cta_detect"), type="primary", key="hero_detect"):
            st.switch_page(DETECT_PAGE)
    with cta_secondary:
        if st.button(t("home.cta_how"), key="hero_how"):
            st.switch_page("pages/2_How_It_Works.py")
with hero_right:
    st.markdown(
        f"""
        <div class="cs-hero-media">
          <img class="cs-hero-field" src="{FIELD_IMAGE}" alt="Healthy agricultural field">
          <img class="cs-hero-leaf" src="{LEAF_IMAGE}" alt="Close-up of a healthy crop leaf">
          <div class="cs-hero-badge">AI-assisted crop analysis</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ----- Stat band -----
st.markdown(
    f"""
    <div class="cs-statband">
      <div class="cs-stat"><b>{len(crop_classes())}</b><span>{t("home.stat_crops")}</span></div>
      <div class="cs-stat"><b>{len(disease_classes())}</b><span>{t("home.stat_classes")}</span></div>
      <div class="cs-stat"><b>3</b><span>{t("home.stat_langs")}</span></div>
      <div class="cs-stat"><b>9</b><span>{t("home.stat_model")}</span></div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ----- Component B: Supported crops -----
st.markdown(f'<h3 class="cs-section-title">{t("home.crops_title")}</h3>', unsafe_allow_html=True)
st.markdown(f'<p class="cs-lead">{t("home.crops_text")}</p>', unsafe_allow_html=True)
crop_cards = "".join(
    f'<div class="cs-cropcard"><img src="{CROP_IMAGES.get(crop, "")}" '
    f'alt="{translate(f"crop.{crop}", st.session_state["lang"])}">'
    f'<div class="cs-cropname">{translate(f"crop.{crop}", st.session_state["lang"])}</div></div>'
    for crop in crop_classes()
)
st.markdown(f'<div class="cs-cropgrid">{crop_cards}</div>', unsafe_allow_html=True)

# ----- Component C: How it works -----
st.markdown(f'<h3 class="cs-section-title">{t("home.steps_title")}</h3>', unsafe_allow_html=True)
flow_steps = "".join(
    f'<div class="cs-flowstep"><div class="cs-flownum">{index}</div>'
    f'<h4>{t(f"home.s{index}t")}</h4><p>{t(f"home.s{index}d")}</p></div>'
    for index in range(1, 6)
)
st.markdown(f'<div class="cs-flow">{flow_steps}</div>', unsafe_allow_html=True)

# ----- Component D: Key features -----
st.markdown(f'<h3 class="cs-section-title">{t("home.features_title")}</h3>', unsafe_allow_html=True)
feature_cards = "".join(
    f'<div class="cs-feature"><strong>{t(f"home.f{index}t")}</strong>'
    f'<span>{t(f"home.f{index}d")}</span></div>'
    for index in range(1, 7)
)
st.markdown(f'<div class="cs-grid3">{feature_cards}</div>', unsafe_allow_html=True)

st.markdown(
    f'<div class="cs-note"><strong>{t("home.limit_title")}</strong>'
    f'<p>{t("home.limit_text")}</p></div>',
    unsafe_allow_html=True,
)

# ----- Component E: Call to action -----
with st.container(key="cscta"):
    st.markdown(
        f'<h3>{t("home.cta_title")}</h3><p>{t("home.cta_text")}</p>',
        unsafe_allow_html=True,
    )
    if st.button(t("home.cta_detect"), type="primary", key="cta_start"):
        st.switch_page(DETECT_PAGE)

# ----- Component F: Footer -----
render_footer()
