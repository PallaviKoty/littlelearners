"""Paid downloads using Payhip license keys.

How it works: you sell a Payhip digital product with "Generate unique license keys for each sale" ticked.
The buyer receives a key by email, types it into the app, and the app asks Payhip whether the key is valid.

Settings (never put these in the code). Use environment variables or .streamlit/secrets.toml:
    PAYHIP_PRODUCT_SECRET   the product secret key shown on the product's edit page in Payhip
    PAYHIP_BUY_URL          the product's public Payhip link (where the "Buy" button goes)
    PAYHIP_MAX_USES         optional; unlock sessions allowed per key (0 or empty = unlimited)
    LITTLELEARNERS_DEV_UNLOCK=1   local testing only: skips payment so you can try the app
"""

import json
import os
import urllib.error
import urllib.parse
import urllib.request

VERIFY_URL = "https://payhip.com/api/v2/license/verify"
USAGE_URL = "https://payhip.com/api/v2/license/usage"
TIMEOUT = 10


def _setting(name, default=""):
    value = os.environ.get(name)
    if value:
        return value
    try:
        import streamlit as st
        return str(st.secrets.get(name, default))
    except Exception:
        return default


def dev_unlock():
    return _setting("LITTLELEARNERS_DEV_UNLOCK") == "1"


def buy_url():
    return _setting("PAYHIP_BUY_URL")


def max_uses():
    try:
        return int(_setting("PAYHIP_MAX_USES", "0") or 0)
    except ValueError:
        return 0


def _call(url, key, method="GET"):
    secret = _setting("PAYHIP_PRODUCT_SECRET")
    if not secret:
        raise RuntimeError("Payments are not set up yet.")
    if method == "GET":
        req = urllib.request.Request(f"{url}?{urllib.parse.urlencode({'license_key': key})}", method="GET")
    else:
        body = urllib.parse.urlencode({"license_key": key}).encode()
        req = urllib.request.Request(url, data=body, method=method)
    req.add_header("product-secret-key", secret)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            text = resp.read().decode("utf-8").strip()
    except urllib.error.HTTPError as err:
        if err.code in (400, 404):
            return None
        raise
    return json.loads(text).get("data") if text else None


def check_key(key):
    """Return (ok, message). ok is True only for a real, enabled Payhip key that still has uses left."""
    key = (key or "").strip()
    if not key or len(key) > 100:
        return False, "Please type the license key from your Payhip email."
    try:
        data = _call(VERIFY_URL, key)
    except RuntimeError as err:
        return False, str(err)
    except Exception:
        return False, "We couldn't reach the payment service. Please try again in a moment."
    if not data or not data.get("enabled"):
        return False, "That key wasn't recognised. Please check it and try again."
    limit = max_uses()
    if limit and int(data.get("uses", 0)) >= limit:
        return False, "That key has reached its limit of uses."
    return True, "Unlocked. Thank you!"


def record_use(key):
    """Count one use on the key (only needed when PAYHIP_MAX_USES is set)."""
    if max_uses():
        try:
            _call(USAGE_URL, key.strip(), "PUT")
        except Exception:
            pass
