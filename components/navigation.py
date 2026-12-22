"""Top bar and footer shared by every page."""

import streamlit as st

from core.pdf_generator import DISCLAIMER


def go(page):
    st.session_state.page = page


def render_nav():
    with st.container(key="studio_nav", horizontal=True, vertical_alignment="center",
                      horizontal_alignment="distribute"):
        st.markdown('<div class="brand"><span aria-hidden="true">🌈</span>Little Steps Studio</div>',
                    unsafe_allow_html=True, width="content")
        with st.container(horizontal=True, gap="xsmall", width="content"):
            for label, page in (("Home", "home"), ("Create", "create"), ("Shop", "shop")):
                active = st.session_state.page == page or (page == "create" and st.session_state.page == "preview")
                st.button(label, key=f"nav_{page}", on_click=go, args=(page,),
                          type="secondary" if active else "tertiary")


def render_footer():
    st.markdown(f'<div class="fineprint"><b>Play, learn and grow together.</b><br>{DISCLAIMER}<br>'
                "No sign-up needed. Your child's name stays on your device and is only printed on the worksheet."
                "</div>", unsafe_allow_html=True)
