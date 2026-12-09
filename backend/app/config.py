import os

from dotenv import load_dotenv

load_dotenv()

# Every number you might want to tune lives in this one file, so you never
# have to hunt through the code to change a limit.

# ---- Input limits --------------------------------------------------------
# The most code (in characters) we accept in one request. This protects your
# Gemini quota and your server from someone pasting an enormous file.
MAX_CODE_CHARS = 30_000

# Files longer than this many lines are split into pieces, and small pieces
# are packed together until they reach about this size. Smaller pieces give
# a sharper card search per piece but cost more Gemini calls. Tune it by
# testing, not by guessing.
MAX_CHUNK_LINES = 30

# The most pieces one request may be split into. Each piece costs one
# embedding call and one Gemini call.
MAX_CHUNKS = 12

# ---- Retry behaviour for temporary Gemini errors -------------------------
# We try each piece up to MAX_ATTEMPTS times. The wait starts at
# FIRST_WAIT_SECONDS and doubles after every failure (2s, 4s, 8s).
MAX_ATTEMPTS = 4
FIRST_WAIT_SECONDS = 2

# A short pause between pieces so one big scan doesn't burst through the
# free-tier requests-per-minute limit.
PAUSE_BETWEEN_CHUNKS = 2

# ---- Rate limiting (per visitor IP address) ------------------------------
# These are placeholders. Check your real free-tier limits in Google AI
# Studio, then set these so that a few full-size scans can't exhaust them.
RATE_LIMIT_REQUESTS = 5
RATE_LIMIT_WINDOW_SECONDS = 60

# ---- GitHub fetching ------------------------------------------------------
# Only these exact hostnames may ever be contacted. This list is the main
# defence against SSRF (tricking our server into calling internal addresses).
ALLOWED_GITHUB_HOSTS = {"github.com", "raw.githubusercontent.com"}
ALLOWED_EXTENSIONS = (".py", ".js", ".jsx", ".mjs", ".cjs")
FETCH_TIMEOUT_SECONDS = 10

# ---- CORS -----------------------------------------------------------------
# Browsers block a web page from calling an API on a different address
# unless the API says that page is allowed. Vite's dev server runs on
# port 5173. When you deploy, set ALLOWED_ORIGINS in .env to your real
# frontend address (several addresses can be separated by commas).
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")
]