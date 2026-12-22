"""Locks the PDF download until the visitor has a valid Payhip license key."""

import streamlit as st

from core import payments

MAX_ATTEMPTS = 5


def is_unlocked():
    return payments.dev_unlock() or st.session_state.get("unlocked", False)


def _try_unlock():
    key = st.session_state.get("license_input", "")
    st.session_state.attempts = st.session_state.get("attempts", 0) + 1
    if st.session_state.attempts > MAX_ATTEMPTS:
        st.session_state.unlock_msg = (False, "Too many tries. Please refresh the page and try again.")
        return
    ok, msg = payments.check_key(key)
    if ok:
        payments.record_use(key)
        st.session_state.unlocked = True
        st.session_state.attempts = 0
    st.session_state.unlock_msg = (ok, msg)


def render_unlock_panel():
    """Shown instead of the download button until the visitor has paid."""
    with st.container(border=True):
        st.markdown("**🔒 PDF download is a paid feature**")
        st.caption("Buy once on Payhip, then paste the license key from your email below.")
        url = payments.buy_url()
        if url:
            st.link_button("Buy on Payhip", url, type="primary", width="stretch")
        else:
            st.info("The shop link isn't set up yet (owner: set PAYHIP_BUY_URL).")
        st.text_input("License key", key="license_input", placeholder="Paste your license key",
                      max_chars=100, label_visibility="collapsed")
        st.button("Unlock download", on_click=_try_unlock, width="stretch", key="unlock_btn")
        msg = st.session_state.get("unlock_msg")
        if msg and not msg[0]:
            st.error(msg[1])
