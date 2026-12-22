import io
import json

from core.licensing import lookup_secret, verify_license
from data.shop import CUSTOM_DOWNLOADS


def _opener(payload, seen=None):
    class Resp(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def opener(request, timeout=0):
        if seen is not None:
            seen.append(request)
        return Resp(json.dumps(payload).encode())
    return opener


def test_enabled_key_verifies_and_sends_secret():
    seen = []
    assert verify_license("ABC", "sec", _opener({"data": {"enabled": True}}, seen))
    assert seen[0].get_header("Product-secret-key") == "sec"
    assert "license_key=ABC" in seen[0].full_url


def test_disabled_unknown_or_empty_rejected():
    assert not verify_license("ABC", "sec", _opener({"data": {"enabled": False}}))
    assert not verify_license("ABC", "sec", _opener({}))
    assert not verify_license("", "sec", _opener({"data": {"enabled": True}}))
    assert not verify_license("ABC", "", _opener({"data": {"enabled": True}}))


def test_network_error_rejected():
    def boom(request, timeout=0):
        raise OSError("down")
    assert not verify_license("ABC", "sec", boom)


def test_lookup_secret_and_prices():
    assert lookup_secret(10, {"payhip_secrets": {"10": " x "}}) == "x"
    assert lookup_secret(5, {}) == ""
    assert {k: v["price"] for k, v in CUSTOM_DOWNLOADS.items()} == {5: "S$2", 10: "S$3.50", 15: "S$5", 20: "S$6"}
