import threading
import time
from collections import defaultdict, deque

from fastapi import Request

from app.config import RATE_LIMIT_REQUESTS, RATE_LIMIT_WINDOW_SECONDS
from app.errors import ReviewError

# For each visitor IP address we keep the timestamps of their recent requests.
# This is called a "sliding window": on every request we forget timestamps
# older than the window, then count what is left.
recent_requests = defaultdict(deque)

# FastAPI runs normal (non-async) endpoints in several threads at once. The
# lock makes sure two threads don't edit the same IP's history at the same
# moment.
lock = threading.Lock()


# Used as a FastAPI "dependency": FastAPI runs it BEFORE the endpoint, and if
# it raises an error the endpoint never runs. That keeps Gemini calls from
# being spent on visitors who are over their limit.
#
# Limits of this simple version:
#   - It lives in memory, so it resets whenever the server restarts and it
#     only works with a single server process.
#   - After deployment, request.client.host may be your host's proxy instead
#     of the real visitor, which would put everyone in one bucket. We will
#     handle that when we deploy. Don't just trust the X-Forwarded-For
#     header, because visitors can fake it.
def check_rate_limit(request: Request):
    ip = request.client.host if request.client else "unknown"
    now = time.time()

    with lock:
        history = recent_requests[ip]

        while history and now - history[0] > RATE_LIMIT_WINDOW_SECONDS:
            history.popleft()

        if len(history) >= RATE_LIMIT_REQUESTS:
            wait = int(RATE_LIMIT_WINDOW_SECONDS - (now - history[0])) + 1
            raise ReviewError(
                f"Too many scans in a short time. Please try again in {wait} seconds.",
                429,
            )

        history.append(now)