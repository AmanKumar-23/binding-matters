# AI-BEGIN A-022
"""One system-wide clock for the harness and the key server, which run as separate processes.

macOS: CLOCK_UPTIME_RAW, as planned in Step 11. Elsewhere: CLOCK_MONOTONIC.
"""
import time

_CLOCK = getattr(time, "CLOCK_UPTIME_RAW", time.CLOCK_MONOTONIC)


def clock_ns() -> int:
    return time.clock_gettime_ns(_CLOCK)
# AI-END A-022
