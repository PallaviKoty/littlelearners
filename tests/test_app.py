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
    html = " ".join(m.value for m in at.html)
    assert "Create a worksheet made just for your little learner!" in html
    cta = at.container(key="home_hero").button(key="cta")
    assert cta.label == "Create My Worksheet"
    assert cta.proto.type == "primary"


def test_user_can_create_a_worksheet():
    at = run_app()
    next(b for b in at.button if b.key == "cta").click().run()
    assert not at.exception
    next(b for b in at.button if b.key == "make").click().run()
    assert not at.exception
    assert at.session_state.page == "preview"
    html = " ".join(m.value for m in at.html)
    assert "data:image/svg+xml" in html


def test_generate_another_changes_the_seed():
    at = run_app()
    next(b for b in at.button if b.key == "cta").click().run()
    next(b for b in at.button if b.key == "make").click().run()
    before = at.session_state.seed
    next(b for b in at.button if b.key == "again_top").click().run()
    assert at.session_state.seed == before + 1
    assert not at.exception


def test_preview_download_locked_until_licence_verified(monkeypatch):
    import core.licensing as lic
    monkeypatch.setattr(lic, "verify_license", lambda key, secret: key == "GOOD")
    monkeypatch.setattr(lic, "lookup_secret", lambda count, secrets: "s")
    monkeypatch.setattr("components.worksheet_preview._has_secrets", lambda: True)
    at = run_app()
    next(b for b in at.button if b.key == "cta").click().run()
    next(b for b in at.button if b.key == "make").click().run()
    assert not at.get("download_button")
    at.text_input(key="license_input").input("BAD")
    at.button(key="unlock").click().run()
    assert at.error and not at.get("download_button")
    at.text_input(key="license_input").input("GOOD")
    at.button(key="unlock").click().run()
    assert at.get("download_button")


def test_five_activity_worksheet_downloads_free():
    at = run_app()
    next(b for b in at.button if b.key == "cta").click().run()
    at.radio(key="f_count").set_value(5).run()
    next(b for b in at.button if b.key == "make").click().run()
    assert at.get("download_button")


def test_preview_links_to_shop_and_has_no_free_download():
    at = run_app()
    next(b for b in at.button if b.key == "cta").click().run()
    next(b for b in at.button if b.key == "make").click().run()
    assert not at.get("download_button")
    next(b for b in at.button if b.key == "shop_top").click().run()
    assert not at.exception
    assert at.session_state.page == "shop"


def test_shop_keeps_prices_and_payhip_links():
    at = run_app()
    at.button(key="nav_shop").click().run()
    assert not at.exception
    cards = [m.value for m in at.html if 'class="card pack ' in m.value]
    assert len(cards) == 3
    for card, title, price in zip(cards, ("Numeracy Starter Pack", "Letters &amp; Early Literacy Pack",
                                          "Complete Worksheet Bundle"), ("S$5", "S$5", "S$9")):
        assert title in card
        assert f'class="pack-price">{price}<' in card
        assert 'src="data:image/webp;base64,' in card
    assert [link.url for link in at.get("link_button")] == [
        "https://payhip.com/b/9zawI", "https://payhip.com/b/o8YS7", "https://payhip.com/b/1YmLP"
    ]