"""Small envelope-first client for the two calls used by the drill."""

from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.error
import urllib.request
from typing import Any


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int) -> None:
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail
        self.status = status


class InfraiClient:
    def __init__(self, key: str | None = None, base_url: str = "https://api.infrai.cc/v1") -> None:
        self.key = key or os.environ["INFRAI_API_KEY"]
        self.base_url = base_url.rstrip("/")

    def request(self, method: str, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        payload = None if body is None else json.dumps(body).encode("utf-8")
        request = urllib.request.Request(
            self.base_url + path,
            data=payload,
            method=method,
            headers={"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"},
        )
        for attempt in range(4):
            try:
                with urllib.request.urlopen(request, timeout=20) as response:
                    status = response.status
                    raw = response.read()
                    retry_after = None
            except urllib.error.HTTPError as error:
                status = error.code
                raw = error.read()
                retry_after = error.headers.get("Retry-After")
            except urllib.error.URLError:
                if attempt == 3:
                    raise
                time.sleep(2**attempt)
                continue
            envelope = json.loads(raw.decode("utf-8"))
            if status == 429 and attempt < 3:
                time.sleep(float(retry_after) if retry_after else 2**attempt)
                continue
            if not envelope.get("ok"):
                error = envelope.get("error", {})
                raise InfraiError(str(error.get("code", "REQUEST_REJECTED")), error, status)
            return envelope
        raise RuntimeError("request retry limit reached")

    def report_compromise(self, key_id: str) -> dict[str, Any]:
        return self.request("POST", f"/account/keys/suspected_compromise/{key_id}", {"confirmed_leak": True, "auto_rotate": True})

    def create_key(self, name: str) -> dict[str, Any]:
        return self.request("POST", "/account/keys/create", {"name": name, "idempotency_key": name})

    def rotate_key(self, key_id: str) -> dict[str, Any]:
        return self.request("POST", f"/account/keys/rotate/{key_id}", {"grace_hours": 0, "idempotency_key": f"rotate-{key_id}"})

    def revoke_key(self, key_id: str) -> dict[str, Any]:
        return self.request("DELETE", f"/account/keys/revoke/{key_id}")

    def search_logs(self, query: str) -> dict[str, Any]:
        encoded = urllib.parse.urlencode({"q": query})
        return self.request("GET", f"/logs/search?{encoded}")
