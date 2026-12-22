from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")


def run_app():
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    return at


def test_home_page_has_headline_and_call_to_action():
    at = run_app()
    assert not at.exception
    html = " ".join(m.value for m in at.markdown)
    assert "Create a worksheet made just for your little learner!" in html
    assert any(b.label == "Create My Worksheet" for b in at.button)


def test_user_can_create_a_worksheet():
    at = run_app()
    next(b for b in at.button if b.key == "cta").click().run()
    assert not at.exception
    next(b for b in at.button if b.key == "make").click().run()
    assert not at.exception
    assert at.session_state.page == "preview"
    html = " ".join(m.value for m in at.markdown)
    assert "data:image/svg+xml" in html


def test_generate_another_changes_the_seed():
    at = run_app()
    next(b for b in at.button if b.key == "cta").click().run()
    next(b for b in at.button if b.key == "make").click().run()
    before = at.session_state.seed
    next(b for b in at.button if b.key == "again_top").click().run()
    assert at.session_state.seed == before + 1
    assert not at.exception


def test_preview_links_to_shop_and_has_no_free_download():
    at = run_app()
    next(b for b in at.button if b.key == "cta").click().run()
    next(b for b in at.button if b.key == "make").click().run()
    assert not at.get("download_button")
    next(b for b in at.button if b.key == "shop_top").click().run()
    assert not at.exception
    assert at.session_state.page == "shop"