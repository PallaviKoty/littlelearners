"""Little Steps Studio - Personalised Preschool Worksheet Generator."""

import base64
from pathlib import Path

import streamlit as st

from components.navigation import go, render_footer, render_nav
from components.shop import render_shop
from components.worksheet_form import render_form
from components.worksheet_preview import render_preview
from core.models import Settings
from core.pdf_generator import worksheet_svgs
from core.worksheet_generator import generate_worksheet
from data.activity_library import CATEGORIES

st.set_page_config(page_title="Little Steps Studio - Worksheet Generator", page_icon="🧩", layout="centered")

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
    st.markdown("""
<div class="hero">
  <span class="tag">Little learners. Big discoveries.</span>
  <h1>Create a worksheet made just for your little learner!</h1>
  <p>Choose an age, learning topic and activity. Generate fun, personalised worksheets ready to print and play.</p>
</div>""", unsafe_allow_html=True)
    st.button("Create My Worksheet", type="primary", on_click=go, args=("create",), key="cta", width="stretch")

    st.markdown("### How it works")
    steps = [("Choose", "Pick your child's age and what you'd like to practise."),
             ("Personalise", "Add a name, choose a theme and how many activities."),
             ("Print and play", "Preview it, then get printable packs to print at home.")]
    for col, (i, (head, text)) in zip(st.columns(3), enumerate(steps, 1)):
        col.markdown(f'<div class="card"><span class="step-num">{i}</span><h4>{head}</h4><p>{text}</p></div>',
                     unsafe_allow_html=True)

    st.markdown("### Something for every little learner")
    cols = st.columns(3)
    for i, (cat, info) in enumerate(CATEGORIES.items()):
        cols[i % 3].markdown(f'<div class="card cat"><div class="big">{info["emoji"]}</div><h4>{cat}</h4>'
                             f'<p>{info["blurb"]}</p></div>', unsafe_allow_html=True)

    st.markdown("### A peek at a worksheet")
    st.markdown(f'<div class="sheet" style="max-width:520px"><img alt="Sample worksheet" '
                f'src="data:image/svg+xml;base64,{sample_page()}"></div>', unsafe_allow_html=True)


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
