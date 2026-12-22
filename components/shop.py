"""The Shop page: printable packs sold through Payhip links."""

import html

import streamlit as st

from components.storybook import art_url, heading
from data.shop import PACKS

PACK_ART = {
    "Numeracy Starter Pack": ("numeracy.webp", "butter"),
    "Letters & Early Literacy Pack": ("literacy.webp", "sky"),
    "Complete Worksheet Bundle": ("bundle.webp", "mint"),
}


def render_shop():
    heading("Print & play", "Printable Packs",
            "Ready-made worksheet packs to download, print and play at home.")
    cols = st.columns(len(PACKS))
    for col, pack in zip(cols, PACKS):
        with col:
            image, tone = PACK_ART.get(pack["title"], ("storybook.svg", "lilac"))
            price = f'<span class="pack-price">{html.escape(pack["price"])}</span>' if pack["price"] else ""
            st.html(f'<article class="card pack {tone}"><img class="pack-art" src="{art_url(image)}" alt="">'
                    f'<div class="pack-copy"><h2>{html.escape(pack["title"])}</h2>'
                    f'<p>{html.escape(pack["description"])}</p>{price}</div></article>')
            if pack["url"]:
                st.link_button("Get this pack", pack["url"], type="primary", width="stretch")
            else:
                st.button("Coming soon", disabled=True, width="stretch", key=f"soon_{pack['title']}")
    st.markdown('<div class="fineprint">✅ Instant digital PDF download &nbsp;•&nbsp; 🖨️ Print at home on A4 or '
                "US Letter</div>", unsafe_allow_html=True)
