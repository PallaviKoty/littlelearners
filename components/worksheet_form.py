"""The guided 'create a worksheet' form."""

import random

import streamlit as st

from core.config import FREE_ACTIVITY_COUNTS
from core.models import Settings
from core.worksheet_generator import clean_name
from core.worksheet_validator import validate_settings
from data.activity_library import (AGE_GROUPS, CATEGORIES, DIFFICULTIES, MIXED_TOPIC, MIXED_TYPE, PAPER_SIZES,
                                   THEMES, available_topics, available_types)

DIFFICULTY_HELP = {0: "Gentle start, smaller numbers", 1: "Just right for most children", 2: "A little stretch"}


def _pick(label, options, current, key, **kwargs):
    index = options.index(current) if current in options else 0
    return st.radio(label, options, index=index, key=key, horizontal=True, **kwargs)


def render_form():
    s: Settings = st.session_state.settings

    st.markdown("## Create your worksheet")
    st.caption("Four quick steps. You can change anything before you print.")

    st.markdown("### 1. Who is it for?")
    c1, c2 = st.columns(2)
    with c1:
        name = st.text_input("Child's first name (optional)", value=s.name, max_chars=20,
                             help="Only printed on the worksheet. It is never saved or sent anywhere.")
        s.name = clean_name(name)
    with c2:
        s.age = st.radio("Age group", range(len(AGE_GROUPS)), index=s.age, horizontal=True,
                         format_func=lambda i: AGE_GROUPS[i], key="f_age")

    st.markdown("### 2. What would you like to practise?")
    cols = st.columns(3)
    for i, (cat, info) in enumerate(CATEGORIES.items()):
        with cols[i % 3]:
            chosen = s.category == cat
            st.markdown(f'<div class="card cat"><div class="big">{info["emoji"]}</div><h4>{cat}</h4>'
                        f'<p>{info["blurb"]}</p></div>', unsafe_allow_html=True)
            if st.button("Selected ✓" if chosen else "Choose", key=f"cat_{i}", type="primary" if chosen else "secondary",
                         width="stretch"):
                s.category, s.topic, s.wtype = cat, MIXED_TOPIC, MIXED_TYPE
                st.rerun()
    topics = [MIXED_TOPIC] + available_topics(s.category, s.age)
    if s.topic not in topics:
        s.topic = MIXED_TOPIC
    t1, t2 = st.columns(2)
    with t1:
        s.topic = st.selectbox("Topic", topics, index=topics.index(s.topic), key=f"f_topic_{s.category}")
    types = available_types(s.category, s.topic, s.age)
    if s.wtype not in types:
        s.wtype = MIXED_TYPE
    with t2:
        s.wtype = st.selectbox("Worksheet type", types, index=types.index(s.wtype),
                               key=f"f_type_{s.category}_{s.topic}")

    st.markdown("### 3. Make it personal")
    d1, d2, d3 = st.columns(3)
    with d1:
        s.difficulty = st.radio("Difficulty", range(3), index=s.difficulty, format_func=lambda i: DIFFICULTIES[i],
                                key="f_diff", help=" · ".join(f"{DIFFICULTIES[i]}: {DIFFICULTY_HELP[i]}"
                                                              for i in range(3)))
    with d2:
        s.count = st.radio("Number of activities", FREE_ACTIVITY_COUNTS,
                           index=FREE_ACTIVITY_COUNTS.index(s.count) if s.count in FREE_ACTIVITY_COUNTS else 1,
                           horizontal=True, key="f_count")
    with d3:
        themes = list(THEMES)
        s.theme = st.selectbox("Theme", themes, index=themes.index(s.theme),
                               format_func=lambda t: f"{THEMES[t]['emoji']} {t}", key="f_theme")

    st.markdown("### 4. Print options")
    p1, p2, p3 = st.columns(3)
    with p1:
        s.paper = _pick("Paper size", PAPER_SIZES, s.paper, "f_paper")
    with p2:
        s.colour = st.radio("Print style", [True, False], index=0 if s.colour else 1, horizontal=True,
                            format_func=lambda v: "Colourful" if v else "Black & white", key="f_colour")
    with p3:
        s.answer_key = st.checkbox("Include answer key (separate pages)", value=s.answer_key, key="f_key")

    problems = validate_settings(s)
    for p in problems:
        st.warning(p)
    if st.button("Create My Worksheet", type="primary", disabled=bool(problems), width="stretch", key="make"):
        st.session_state.seed = random.randint(1, 10_000_000)
        st.session_state.page = "preview"
        st.rerun()
