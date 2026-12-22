"""Little Steps Studio - Personalised Preschool Worksheet Generator."""

import base64
from pathlib import Path

import streamlit as st

from components.navigation import go, render_footer, render_nav
from components.shop import render_shop
from components.storybook import art_url, category_card, heading
from components.worksheet_form import render_form
from components.worksheet_preview import render_preview
from core.models import Settings
from core.pdf_generator import worksheet_svgs
from core.worksheet_generator import generate_worksheet
from data.activity_library import CATEGORIES

st.set_page_config(page_title="Little Steps Studio - Worksheet Generator", page_icon="🌈", layout="centered")

CSS = Path(__file__).parent / "assets" / "css" / "style.css"
st.markdown(f"<style>{CSS.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

st.session_state.setdefault("page", "home")
st.session_state.setdefault("settings", Settings())
st.session_state.setdefault("seed", 1)


@st.cache_data(show_spinner=False)
def sample_page():
    ws = generate_worksheet(Settings(age=1, category="Numeracy", name="Mia", count=5, theme="Animals",
                                     answer_key=False), seed=11)
    return base64.b64encode(worksheet_svgs(ws)[0].encode("utf-8")).decode("ascii")


def render_home():
    with st.container(key="home_hero"):
        copy, art = st.columns([3, 2], vertical_alignment="center")
        with copy:
            heading("Little learners. Big discoveries.", "Create a worksheet made just for your little learner!",
                    "Choose an age, learning topic and activity. Then preview a personalised worksheet.")
            st.button("Create My Worksheet", type="primary", on_click=go, args=("create",), key="cta",
                      icon=":material/arrow_forward:")
        art.html(f'<img class="hero-art" src="{art_url("storybook.svg")}" alt="" width="520" height="360">')

    steps = [("Choose", "Pick your child's age and what you'd like to practise."),
             ("Personalise", "Add a name, choose a theme and how many activities."),
             ("Print and play", "Preview it, then get printable packs to print at home.")]
    cards = "".join(f'<li class="card {tone}"><span class="step-num" aria-hidden="true">{i}</span>'
                    f'<div><h3>{head}</h3><p>{text}</p></div></li>'
                    for i, ((head, text), tone) in enumerate(zip(steps, ("butter", "peach", "mint")), 1))
    st.html(f'<section class="home-section"><h2>How it works</h2>'
            f'<ol class="storybook-grid story-steps" role="list">{cards}</ol></section>')

    cards = "".join(category_card(cat, info["blurb"], info["emoji"], i)
                    for i, (cat, info) in enumerate(CATEGORIES.items()))
    st.html(f'<section class="home-section"><h2>Something for every little learner</h2>'
            f'<div class="storybook-grid">{cards}</div></section>')

    st.html(f'<section class="home-section"><h2>A peek at a worksheet</h2><div class="sheet sample-sheet">'
            f'<img alt="Sample numeracy worksheet with animal-themed activities" '
            f'src="data:image/svg+xml;base64,{sample_page()}"></div></section>')


render_nav()
page = st.session_state.page
if page == "create":
    render_form()
elif page == "shop":
    render_shop()
elif page == "preview":
    render_preview()
else:
    render_home()
render_footer()
