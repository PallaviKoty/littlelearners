"""Top bar and footer shared by every page."""

import streamlit as st

from core.pdf_generator import DISCLAIMER


def go(page):
    st.session_state.page = page


def render_nav():
    left, right = st.columns([2, 3], vertical_alignment="center")
    with left:
        st.markdown('<div class="brand"><span class="dot"></span>Little Steps Studio</div>', unsafe_allow_html=True)
    with right:
        a, b, c = st.columns(3)
        a.button("Home", key="nav_home", on_click=go, args=("home",), width="stretch")
        b.button("Create", key="nav_create", on_click=go, args=("create",), width="stretch")
        c.button("Shop", key="nav_shop", on_click=go, args=("shop",), width="stretch")


def render_footer():
    st.markdown(f'<div class="fineprint"><b>Play, learn and grow together.</b><br>{DISCLAIMER}<br>'
                "No sign-up needed. Your child's name stays on your device and is only printed on the worksheet."
                "</div>", unsafe_allow_html=True)
