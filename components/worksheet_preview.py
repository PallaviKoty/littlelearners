"""On-screen preview of the worksheet (identical to the printable PDF) and the action buttons."""

import base64

import streamlit as st

from core.pdf_generator import page_counts, worksheet_pdf, worksheet_svgs
from core.worksheet_generator import generate_worksheet
from components.navigation import go
from components.paywall import is_unlocked, render_unlock_panel


@st.cache_data(show_spinner=False, max_entries=20)
def _render(settings_key, seed):
    from core.models import Settings
    ws = generate_worksheet(Settings(**dict(settings_key)), seed)
    return ws.title, worksheet_pdf(ws), worksheet_svgs(ws), page_counts(ws)


def _show_pages(svgs, start_number):
    for i, svg in enumerate(svgs):
        data = base64.b64encode(svg.encode("utf-8")).decode("ascii")
        st.markdown(f'<div class="page-label">Page {start_number + i}</div>'
                    f'<div class="sheet"><img alt="Worksheet page {start_number + i}" '
                    f'src="data:image/svg+xml;base64,{data}"></div>', unsafe_allow_html=True)


def _file_name(title):
    safe = "".join(c if c.isalnum() else "_" for c in title).strip("_")
    return f"{safe or 'worksheet'}.pdf"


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

    st.markdown(f"## {title}")
    st.caption(f"{work_pages} page{'s' if work_pages != 1 else ''}"
               + (f" + {key_pages} answer-key page{'s' if key_pages != 1 else ''}" if key_pages else "")
               + "  ·  This preview matches the printed worksheet.")
    unlocked = is_unlocked()
    a, b, c, d = st.columns(4)
    if unlocked:
        a.download_button("⬇ Download PDF", pdf, file_name=_file_name(title), mime="application/pdf",
                          type="primary", width="stretch", key="dl_top")
    else:
        a.button("🔒 Download PDF", disabled=True, width="stretch", key="dl_locked")
    b.button("🔄 Generate another", on_click=_another, width="stretch", key="again_top")
    c.button("⚙ Change settings", on_click=go, args=("create",), width="stretch", key="chg_top")
    d.button("✨ New worksheet", on_click=_new, width="stretch", key="new_top")
    if not unlocked:
        render_unlock_panel()
    st.write("")
    _show_pages(svgs[:work_pages], 1)
    if key_pages:
        with st.expander("Answer key (for grown-ups)"):
            _show_pages(svgs[work_pages:], work_pages + 1)
    if unlocked:
        st.download_button("⬇ Download PDF", pdf, file_name=_file_name(title), mime="application/pdf",
                           type="primary", width="stretch", key="dl_bottom")