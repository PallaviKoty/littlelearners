"""Paid download of a custom worksheet: Payhip sells one product per activity count and emails a licence key.

The app checks the key with Payhip. Product secret keys live in `.streamlit/secrets.toml` (never in git):

    [payhip_secrets]
    5 = "..."
    10 = "..."
"""

import json
import urllib.parse
import urllib.request

VERIFY_URL = "https://payhip.com/api/v2/license/verify"


def lookup_secret(count, secrets):
    try:
        return str(secrets["payhip_secrets"][str(count)]).strip()
    except Exception:
        return ""


def verify_license(license_key, secret, opener=urllib.request.urlopen):
    """Return True only if Payhip says this key exists and is enabled for the product with `secret`."""
    license_key = (license_key or "").strip()
    if not license_key or not secret:
        return False
    url = VERIFY_URL + "?" + urllib.parse.urlencode({"license_key": license_key})
    request = urllib.request.Request(url, headers={"product-secret-key": secret, "User-Agent": "littlelearners"})
    try:
        with opener(request, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8")).get("data") or {}
    except Exception:
        return False
    return bool(data.get("enabled"))
