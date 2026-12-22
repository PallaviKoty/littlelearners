import io
import json
import urllib.error

import pytest

from core import payments


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


@pytest.fixture(autouse=True)
def secret(monkeypatch):
    monkeypatch.setenv("PAYHIP_PRODUCT_SECRET", "test-secret")
    monkeypatch.delenv("PAYHIP_MAX_USES", raising=False)


def reply(monkeypatch, data=None, code=None):
    seen = {}

    def fake_open(req, timeout=0):
        seen["url"], seen["secret"] = req.full_url, req.get_header("Product-secret-key")
        if code:
            raise urllib.error.HTTPError(req.full_url, code, "x", {}, None)
        return FakeResponse(json.dumps({"data": data}).encode() if data else b"")

    monkeypatch.setattr(payments.urllib.request, "urlopen", fake_open)
    return seen


def test_valid_key_unlocks(monkeypatch):
    seen = reply(monkeypatch, {"enabled": True, "uses": 0})
    assert payments.check_key("ABC-123")[0] is True
    assert seen["secret"] == "test-secret" and "license_key=ABC-123" in seen["url"]


@pytest.mark.parametrize("data,code", [(None, None), ({"enabled": False, "uses": 0}, None), (None, 404)])
def test_bad_keys_are_rejected(monkeypatch, data, code):
    reply(monkeypatch, data, code)
    assert payments.check_key("ABC-123")[0] is False


def test_empty_key_never_calls_payhip(monkeypatch):
    seen = reply(monkeypatch, {"enabled": True})
    assert payments.check_key("   ")[0] is False
    assert seen == {}


def test_max_uses_is_enforced(monkeypatch):
    monkeypatch.setenv("PAYHIP_MAX_USES", "3")
    reply(monkeypatch, {"enabled": True, "uses": 3})
    assert payments.check_key("ABC")[0] is False


def test_missing_secret_fails_safely(monkeypatch):
    monkeypatch.delenv("PAYHIP_PRODUCT_SECRET")
    ok, msg = payments.check_key("ABC")
    assert not ok and "not set up" in msg


def test_network_problem_fails_safely(monkeypatch):
    def boom(*a, **k):
        raise OSError("offline")
    monkeypatch.setattr(payments.urllib.request, "urlopen", boom)
    assert payments.check_key("ABC")[0] is False
