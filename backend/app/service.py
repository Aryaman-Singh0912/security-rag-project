import logging
import time

from app.config import (
    FIRST_WAIT_SECONDS,
    MAX_ATTEMPTS,
    MAX_CHUNKS,
    MAX_CODE_CHARS,
    PAUSE_BETWEEN_CHUNKS,
)
from app.errors import ReviewError
from app.pipeline import build_report, count_severities, sort_findings
from app.splitter import split_code

logger = logging.getLogger(__name__)

BUSY_MESSAGE = (
    "The AI service is busy right now. Please wait a minute and try again."
)


# Decides whether an error is the kind that goes away by itself (Gemini
# overloaded or rate limited), so waiting and retrying makes sense.
#
# We look at the error text instead of importing the library's exception
# classes, because those class names can change between library versions.
# A real bug (a typo, a bad schema) does not contain these words, so it is
# not retried and shows up in the log instead.
def is_temporary(error):
    text = str(error)
    markers = ("503", "429", "UNAVAILABLE", "RESOURCE_EXHAUSTED", "DEADLINE_EXCEEDED")
    return any(marker in text for marker in markers)


# Runs the whole pipeline on one chunk, retrying temporary failures.
#
# The wait doubles after each failure (2s, 4s, 8s). That is called
# "exponential backoff": it gives an overloaded server time to recover
# instead of hammering it with instant retries.
#
# Whatever happens, this function either returns a report or raises a
# ReviewError. Nothing else escapes.
def run_with_retry(chunk_text):
    wait = FIRST_WAIT_SECONDS

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            return build_report(chunk_text)
        except Exception as error:
            if not is_temporary(error):
                logger.exception("Unexpected error while reviewing a chunk")
                raise ReviewError(
                    "Something went wrong while reviewing the code. Please try again.",
                    500,
                )
            if attempt == MAX_ATTEMPTS:
                logger.warning("Giving up after %s attempts: %s", attempt, error)
                raise ReviewError(BUSY_MESSAGE, 503)

            logger.warning("Temporary error (attempt %s), waiting %ss", attempt, wait)
            time.sleep(wait)
            wait *= 2

    # The loop above always returns a report or raises an error, as long as
    # MAX_ATTEMPTS is at least 1. This line is only a safety net for the case
    # where someone sets MAX_ATTEMPTS to 0 in config.py. It also tells the
    # code checker that this function can never quietly return nothing.
    raise ReviewError(BUSY_MESSAGE, 503)


# The one function the API calls. Steps:
#   1. Reject empty or oversized input.
#   2. Split the code into chunks.
#   3. Review each chunk on its own with the existing pipeline.
#   4. Convert each finding's chunk-relative line number back to the line
#      number in the ORIGINAL file (add the chunk's start_line minus 1).
#   5. Re-sort everything and recount the severities for the whole file.
#
# If some chunks fail even after retries, the report still returns what it
# has and lists the failed line ranges under "skipped", so the user is never
# told "no problems" about code that was never checked. If EVERY chunk
# fails, we raise the last error instead.
def review_code(code):
    if not code or not code.strip():
        raise ReviewError("No code was provided.", 400)

    if len(code) > MAX_CODE_CHARS:
        raise ReviewError(
            f"That is too much code for one scan (limit: {MAX_CODE_CHARS:,} "
            "characters). Try a smaller file, or scan it in parts.",
            413,
        )

    chunks = split_code(code)
    if len(chunks) > MAX_CHUNKS:
        raise ReviewError(
            "That file would need too many pieces for one scan. "
            "Try a smaller file, or scan it in parts.",
            413,
        )

    all_findings = []
    skipped = []
    last_error = None

    for position, chunk in enumerate(chunks):
        if position > 0:
            time.sleep(PAUSE_BETWEEN_CHUNKS)

        try:
            report = run_with_retry(chunk["text"])
        except ReviewError as error:
            last_error = error
            skipped.append(
                {"start_line": chunk["start_line"], "end_line": chunk["end_line"]}
            )
            continue

        shift = chunk["start_line"] - 1
        for finding in report["findings"]:
            finding["line_number"] += shift
            all_findings.append(finding)

    if len(skipped) == len(chunks):
        raise last_error or ReviewError(BUSY_MESSAGE, 503)

    all_findings = sort_findings(all_findings)
    return {
        "findings": all_findings,
        "summary": count_severities(all_findings),
        "skipped": skipped,
    }