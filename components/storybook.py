"""Reusable illustrations and cards for the on-screen storybook style."""

import base64
from functools import lru_cache
from html import escape
from pathlib import Path

import streamlit as st

ART = Path(__file__).resolve().parents[1] / "assets" / "images"
PASTELS = ("butter", "sky", "mint", "peach", "lilac", "rose")


@lru_cache(maxsize=4)
def art_url(filename: str) -> str:
    mime = "image/svg+xml" if filename.endswith(".svg") else "image/webp"
    encoded = base64.b64encode((ART / filename).read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def category_card(title: str, description: str, icon: str, index: int, selected: bool = False) -> str:
    tone = PASTELS[index % len(PASTELS)]
    state = " is-selected" if selected else ""
    return (f'<article class="card cat {tone}{state}"><span class="sticker" aria-hidden="true">{escape(icon)}</span>'
            f'<div><h3>{escape(title)}</h3><p>{escape(description)}</p></div></article>')


def heading(label: str, title: str, description: str) -> None:
    st.html(f'<header class="page-heading"><span class="eyebrow">{escape(label)}</span>'
            f'<h1>{escape(title)}</h1><p>{escape(description)}</p></header>')
