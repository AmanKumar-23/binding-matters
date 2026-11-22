# AI-BEGIN A-022
"""analysis/e2.py on hand-made rows, so the expected numbers are known."""
from analysis.e2 import key_accounting, recovery_times


def row(t_end, mode="qkd", ok=True, qkd_bytes=32):
    return {"t_end_ns": str(t_end), "mode": mode, "ok": str(ok), "qkd_bytes": str(qkd_bytes)}


def test_recovery_time_is_measured_to_the_next_qkd_mode_success():
    rows = [row(100), row(250, mode="pq", qkd_bytes=0), row(400, ok=False), row(900), row(1500)]
    events = [{"t_ready_ns": "300"}, {"t_ready_ns": "1000"}, {"t_ready_ns": ""}, {"t_ready_ns": "2000"}]
    # 300 -> 900 (the PQ-mode row and the failed row do not count); 1000 -> 1500;
    # no t_ready (refill 0) is skipped; 2000 has no later success, so no value
    assert recovery_times(rows, events) == [600, 500]


def test_key_accounting_counts_each_bit_once():
    rows = [row(1), row(2, ok=False), row(3, mode="pq", qkd_bytes=0), row(4, ok=False)]
    acc = key_accounting(rows, bits_delivered=3 * 256, pending_bits_end=256)
    assert acc == {"used": 256, "wasted": 512, "pending": 256, "unaccounted": 0}
    assert key_accounting(rows, bits_delivered=4 * 256)["unaccounted"] == 256
# AI-END A-022
