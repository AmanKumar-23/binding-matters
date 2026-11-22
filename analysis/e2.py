# AI-BEGIN A-022
"""E2 helpers: recovery time and key accounting from the files the harness writes with --e2.

Definitions (design/05-hypotheses.ai-draft.md):
- Recovery time: from the moment the pool again holds enough key for one session (the key
  server's t_ready_ns for a run of refused requests) to the end of the next successful
  QKD-mode handshake. Both timestamps come from bench.clock.clock_ns().
- Wasted key: key bits removed from the pool by handshakes that do not complete.
"""
from __future__ import annotations

import bisect


def _ok(r: dict) -> bool:
    return str(r["ok"]) == "True"          # CSV rows hold "True"/"False"


def recovery_times(rows: list[dict], events: list[dict]) -> list[int]:
    """Recovery times in ns for one replicate (rows and events of that replicate only)."""
    done = sorted(int(r["t_end_ns"]) for r in rows if r["mode"] == "qkd" and _ok(r))
    out = []
    for e in events:
        if e.get("t_ready_ns") in (None, ""):
            continue                               # refill rate 0: the pool never recovers
        t_ready = int(e["t_ready_ns"])
        i = bisect.bisect_left(done, t_ready)
        if i < len(done):
            out.append(done[i] - t_ready)
    return out


def key_accounting(rows: list[dict], bits_delivered: int, pending_bits_end: int = 0) -> dict:
    """Where the key taken from the pool went, in bits, for one replicate.

    used:        keys of sessions that completed
    wasted:      keys taken by handshakes that did not complete (the H5 metric)
    pending:     the part of wasted that the slave never fetched (from the key server)
    unaccounted: taken from the pool (key server's count) but in no row; must be 0. A design
                 that takes more key than it reports in qkd_bytes shows up here.
    """
    used = sum(8 * int(r["qkd_bytes"]) for r in rows if _ok(r))
    wasted = sum(8 * int(r["qkd_bytes"]) for r in rows if not _ok(r))
    return {"used": used, "wasted": wasted, "pending": int(pending_bits_end),
            "unaccounted": int(bits_delivered) - used - wasted}
# AI-END A-022
