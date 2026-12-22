"""The Shop page: printable packs sold through Payhip links."""

import html

import streamlit as st

from data.shop import PACKS


def render_shop():
    st.markdown("## Printable Packs")
    st.caption("Ready-made worksheet packs to download, print and play at home.")
    cols = st.columns(len(PACKS))
    for col, pack in zip(cols, PACKS):
        with col:
            price = f'<div style="font-weight:800;color:#D9480F;font-size:1.3rem">{html.escape(pack["price"])}</div>' \
                if pack["price"] else ""
            st.markdown(f'<div class="card cat"><h4>{html.escape(pack["title"])}</h4>'
                        f'<p>{html.escape(pack["description"])}</p>{price}</div>', unsafe_allow_html=True)
            if pack["url"]:
                st.link_button("Get this pack", pack["url"], type="primary", width="stretch")
            else:
                st.button("Coming soon", disabled=True, width="stretch", key=f"soon_{pack['title']}")
    st.markdown('<div class="fineprint">✅ Instant digital PDF download &nbsp;•&nbsp; 🖨️ Print at home on A4 or '
                "US Letter</div>", unsafe_allow_html=True)
