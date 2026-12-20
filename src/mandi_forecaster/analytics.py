"""Anonymous usage events for the beta (Phase 8), sent to Mixpanel's free plan.

Does nothing unless MIXPANEL_TOKEN is set (in .env locally, or in Streamlit Cloud secrets).
Never sends names, phone numbers or emails: only an anonymous session id and the event.
"""

from __future__ import annotations

import base64
import json
import os
import time
import urllib.request


def track(event: str, distinct_id: str, properties: dict | None = None) -> bool:
    token = os.environ.get("MIXPANEL_TOKEN", "")
    if not token:
        return False
    host = os.environ.get("MIXPANEL_API_HOST", "api.mixpanel.com")
    payload = {
        "event": event,
        "properties": {"token": token, "distinct_id": distinct_id, "time": int(time.time()), **(properties or {})},
    }
    data = base64.b64encode(json.dumps([payload]).encode("utf-8")).decode("ascii")
    req = urllib.request.Request(
        f"https://{host}/track",
        data=f"data={data}".encode("ascii"),
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    try:
        with urllib.request.urlopen(req, timeout=2):  # noqa: S310 (fixed https host)
            return True
    except Exception:  # analytics must never break the app
        return False
