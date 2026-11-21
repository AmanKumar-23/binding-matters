# AI-BEGIN A-013
"""Client for the ETSI GS QKD 014 key-delivery API, used by the SAEs."""
from __future__ import annotations

import base64
import time

import httpx

API = "/api/v1/keys"


class KMEError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(f"KME returned {status}: {message}")
        self.status = status


class KMEClient:
    """One SAE's connection to its KME. Counts calls, bytes and time spent."""

    def __init__(self, sae_id: str, base_url: str = "http://127.0.0.1:8014",
                 http: httpx.Client | None = None, timeout: float = 10.0):
        self.sae_id = sae_id
        self.http = http or httpx.Client(base_url=base_url, timeout=timeout)
        self.reset_counters()

    def reset_counters(self) -> None:
        self.calls = 0
        self.bytes_fetched = 0
        self.ns = 0

    def _call(self, method: str, path: str, **kw) -> dict:
        t0 = time.perf_counter_ns()
        r = self.http.request(method, path, headers={"X-SAE-ID": self.sae_id}, **kw)
        self.ns += time.perf_counter_ns() - t0
        self.calls += 1
        if r.status_code != 200:
            try:
                msg = r.json().get("message", r.text)
            except ValueError:
                msg = r.text
            raise KMEError(r.status_code, msg)
        return r.json()

    def _keys(self, data: dict) -> list[tuple[str, bytes]]:
        out = [(k["key_ID"], base64.b64decode(k["key"])) for k in data["keys"]]
        self.bytes_fetched += sum(len(v) for _, v in out)
        return out

    def status(self, slave_sae_id: str) -> dict:
        return self._call("GET", f"{API}/{slave_sae_id}/status")

    def get_key(self, slave_sae_id: str, number: int = 1, size: int | None = None,
                additional_slave_sae_ids: list[str] | None = None) -> list[tuple[str, bytes]]:
        """Get key (master SAE): returns [(key_ID, key)]."""
        body: dict = {"number": number}
        if size is not None:
            body["size"] = size
        if additional_slave_sae_ids:
            body["additional_slave_SAE_IDs"] = additional_slave_sae_ids
        return self._keys(self._call("POST", f"{API}/{slave_sae_id}/enc_keys", json=body))

    def get_key_with_ids(self, master_sae_id: str, key_ids: list[str]) -> list[tuple[str, bytes]]:
        """Get key with key IDs (slave SAE): returns [(key_ID, key)]."""
        body = {"key_IDs": [{"key_ID": k} for k in key_ids]}
        return self._keys(self._call("POST", f"{API}/{master_sae_id}/dec_keys", json=body))

    def close(self) -> None:
        self.http.close()
# AI-END A-013
