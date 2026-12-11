import ipaddress
import math
import threading
import time
from collections import defaultdict, deque

from fastapi import Request

from app.config import (
    GLOBAL_SCANS_PER_DAY,
    RATE_LIMIT_REQUESTS,
    RATE_LIMIT_WINDOW_SECONDS,
    SCAN_SLOT_TIMEOUT_SECONDS,
    TRUSTED_PROXY_HOPS,
)
from app.errors import ReviewError

DAY_SECONDS = 24 * 60 * 60

recent_requests = defaultdict(deque)  # visitor address -> times of their recent scans
daily_scans = deque()                 # times of every scan the server accepted today
lock = threading.Lock()               # one thread at a time touches the data above

# The "one scan at a time" slot. The token changes with every scan, so an old
# scan finishing late can never free the slot of a newer scan.
slot_token = 0
slot_busy = False
slot_started_at = 0.0


def describe_wait(seconds):
    # Turns 3400 into "57 minutes" so the message is easy to read.
    if seconds < 90:
        return f"{int(seconds) + 1} seconds"
    return f"{math.ceil(seconds / 60)} minutes"


def get_client_ip(request: Request) -> str:
    direct = request.client.host if request.client else "unknown"  # who connected to us
    if TRUSTED_PROXY_HOPS < 1:
        return direct  # header ignored: everyone behind the proxy counts as one visitor

    # Several header lines are joined, then split into the chain of addresses.
    header = ",".join(request.headers.getlist("x-forwarded-for"))
    parts = [part.strip() for part in header.split(",") if part.strip()]
    if len(parts) < TRUSTED_PROXY_HOPS:
        return direct  # chain shorter than expected: do not guess

    candidate = parts[-TRUSTED_PROXY_HOPS]  # count from the RIGHT, where our proxies stamp
    try:
        address = ipaddress.ip_address(candidate)  # must really look like an address
    except ValueError:
        return direct

    if address.version == 6:
        # One person usually controls a whole /64 block of IPv6 addresses,
        # so the first 64 bits identify them better than the full address.
        return str(ipaddress.ip_network(f"{address}/64", strict=False).network_address)
    return str(address)


def forget_idle_visitors(now):
    # Called with the lock held. Stops the dictionary from growing forever.
    if len(recent_requests) < 1000:
        return
    for key in list(recent_requests):
        queue = recent_requests[key]
        if not queue or now - queue[-1] > RATE_LIMIT_WINDOW_SECONDS:
            del recent_requests[key]


# A FastAPI dependency WITH "yield": the code before yield runs before the
# endpoint, the code after it runs when the endpoint is finished. That is how
# the scan slot is held for the whole scan and then given back, even on errors.
def check_rate_limit(request: Request):
    global slot_token, slot_busy, slot_started_at  # we assign to these below

    ip = get_client_ip(request)
    now = time.time()

    with lock:
        forget_idle_visitors(now)
        history = recent_requests[ip]

        while history and now - history[0] > RATE_LIMIT_WINDOW_SECONDS:
            history.popleft()  # forget this visitor's old scans
        while daily_scans and now - daily_scans[0] > DAY_SECONDS:
            daily_scans.popleft()  # forget the server's scans older than a day

        if len(history) >= RATE_LIMIT_REQUESTS:
            wait = RATE_LIMIT_WINDOW_SECONDS - (now - history[0])
            raise ReviewError(
                f"You have used your {RATE_LIMIT_REQUESTS} scans for now. "
                f"Please try again in about {describe_wait(wait)}.",
                429,
            )

        if len(daily_scans) >= GLOBAL_SCANS_PER_DAY:
            wait = DAY_SECONDS - (now - daily_scans[0])
            raise ReviewError(
                "This demo has reached its daily limit of "
                f"{GLOBAL_SCANS_PER_DAY} scans, to stay inside the free AI quota. "
                f"Please try again in about {describe_wait(wait)}.",
                429,
            )

        if slot_busy and now - slot_started_at < SCAN_SLOT_TIMEOUT_SECONDS:
            raise ReviewError(
                "Another scan is running right now, and the free AI quota only "
                "allows one at a time. Please try again in a minute.",
                503,
            )

        # Everything is fine: count this scan and take the slot.
        history.append(now)
        daily_scans.append(now)
        slot_token += 1
        my_token = slot_token
        slot_busy = True
        slot_started_at = now

    try:
        yield  # the endpoint runs here
    finally:
        with lock:
            if slot_token == my_token:  # only free the slot if it is still ours
                slot_busy = False