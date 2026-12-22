"""On-screen preview of the worksheet (identical to the printable PDF) and the action buttons."""

import base64
from dataclasses import replace

import streamlit as st

from core.pdf_generator import page_counts, worksheet_pdf, worksheet_svgs
from core.worksheet_generator import generate_worksheet
from core.config import FREE_DOWNLOAD_COUNT
from components.navigation import go
from components.storybook import heading


PREVIEW_ACTIVITIES = 5


@st.cache_data(show_spinner=False, max_entries=20)
def _render(settings_key, seed):
    from core.models import Settings
    ws = generate_worksheet(Settings(**dict(settings_key)), seed)
    sample = replace(ws, activities=ws.activities[:PREVIEW_ACTIVITIES], settings=replace(ws.settings, answer_key=False))
    return ws.title, worksheet_pdf(ws), worksheet_svgs(sample), page_counts(ws)


def _show_pages(svgs, start_number):
    for i, svg in enumerate(svgs):
        data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
        st.html(f'<figure class="preview-page"><figcaption class="page-label">Page {start_number + i}</figcaption>'
                f'<div class="sheet"><img alt="Worksheet page {start_number + i}" '
                f'src="data:image/svg+xml;base64,{data}"></div></figure>')


def _file_name(title):
    safe = "".join(c if c.isalnum() else "_" for c in title).strip("_")
    return f"{safe or 'worksheet'}.pdf"


def _download_box(s, pdf, title):
    from core.licensing import lookup_secret, verify_license
    from data.shop import CUSTOM_DOWNLOADS

    tier = CUSTOM_DOWNLOADS.get(s.count, {})
    unlocked = st.session_state.setdefault("unlocked", {})
    token = (s.count, title)
    with st.container(key="download_box", border=True):
        if s.count <= FREE_DOWNLOAD_COUNT:
            st.download_button(f"Download PDF ({s.count} activities) · Free", pdf, file_name=_file_name(title),
                               mime="application/pdf", type="primary", icon=":material/download:", key="dl_pdf")
            st.caption("Want more activities? Choose 20, 30 or 50 activities for a bigger worksheet.")
            return
        if unlocked.get(token):
            st.success("Payment confirmed. Your worksheet is ready.")
            st.download_button("Download PDF", pdf, file_name=_file_name(title), mime="application/pdf",
                               type="primary", icon=":material/download:", key="dl_pdf")
            return
        label = f"Download full worksheet ({s.count} activities) · {tier.get('price', '')}"
        if tier.get("url"):
            st.link_button(label, tier["url"], type="primary", icon=":material/download:", key="buy_link")
        else:
            st.button(label + " (coming soon)", disabled=True, key="buy_soon")
        st.caption("You'll pay securely on Payhip. After paying, paste the licence key from your email below.")
        key = st.text_input("Already paid? Licence key", key="license_input", placeholder="XXXXX-XXXXX-XXXXX-XXXXX")
        if st.button("Unlock download", key="unlock"):
            secret = lookup_secret(s.count, st.secrets) if _has_secrets() else ""
            if verify_license(key, secret):
                unlocked[token] = True
                st.rerun()
            else:
                st.error("We couldn't verify that key. Please check it and try again.")


def _has_secrets():
    try:
        return "payhip_secrets" in st.secrets
    except Exception:
        return False


def _another():
    st.session_state.seed += 1


def _new():
    from core.models import Settings
    st.session_state.settings = Settings()
    st.session_state.page = "create"


def render_preview():
    s = st.session_state.settings
    seed = st.session_state.seed
    try:
        title, pdf, svgs, (work_pages, key_pages) = _render(tuple(sorted(vars(s).items())), seed)
    except Exception:
        st.error("Sorry, we couldn't build that worksheet. Please change your settings and try again.")
        st.button("Change settings", on_click=go, args=("create",), type="primary")
        return

    shown = min(PREVIEW_ACTIVITIES, s.count)
    summary = (f"Download the full {work_pages}-page worksheet"
               + (f" with {key_pages} answer-key page{'s' if key_pages != 1 else ''}" if key_pages else "") + ".")
    heading("Worksheet preview", title, summary)
    with st.container(key="preview_actions", horizontal=True, gap="small"):
        st.button("Get printable packs", on_click=go, args=("shop",), key="shop_top")
        st.button("Generate another", on_click=_another, key="again_top")
        st.button("Change settings", on_click=go, args=("create",), key="chg_top")
        st.button("New worksheet", on_click=_new, key="new_top")
    _download_box(s, pdf, title)
    st.html(f'<div class="preview-banner">Free worksheet preview ({shown} of {s.count} activities)</div>')
    _show_pages(svgs, 1)
