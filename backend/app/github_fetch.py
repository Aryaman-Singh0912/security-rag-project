from urllib.parse import urlparse

import httpx

from app.config import (
    ALLOWED_EXTENSIONS,
    ALLOWED_GITHUB_HOSTS,
    FETCH_TIMEOUT_SECONDS,
    MAX_CODE_CHARS,
)
from app.errors import ReviewError


# Turns a link the user pasted into a safe raw-file address. This is where
# most of the SSRF defence lives. SSRF means tricking OUR server into
# requesting an address the attacker chose (for example an internal one).
#
# The defences:
#   - https only.
#   - The hostname must be exactly one on the allowlist.
#   - We do NOT reuse the user's URL. We read the owner, repo, branch and
#     path out of it and BUILD a new URL on raw.githubusercontent.com. Ports,
#     usernames, query strings and fragments in the original are thrown away.
#
# Accepted links look like:
#   https://github.com/owner/repo/blob/main/app.py
#   https://raw.githubusercontent.com/owner/repo/main/app.py
# Limitation: branch names that contain a slash are not supported.
def to_raw_url(url):
    parsed = urlparse(url.strip())

    if parsed.scheme != "https":
        raise ReviewError("Only https links are allowed.", 400)

    host = (parsed.hostname or "").lower()
    if host not in ALLOWED_GITHUB_HOSTS:
        raise ReviewError("Only github.com links are allowed.", 400)

    parts = [piece for piece in parsed.path.split("/") if piece]

    if host == "github.com":
        if len(parts) < 5 or parts[2] != "blob":
            raise ReviewError(
                "Paste a link to ONE file, like "
                "https://github.com/owner/repo/blob/main/app.py",
                400,
            )
        owner, repo, _, branch = parts[:4]
        file_path = "/".join(parts[4:])
    else:
        if len(parts) < 4:
            raise ReviewError("That link does not point to a file.", 400)
        owner, repo, branch = parts[:3]
        file_path = "/".join(parts[3:])

    if not file_path.lower().endswith(ALLOWED_EXTENSIONS):
        raise ReviewError(
            "Only Python and JavaScript files can be scanned "
            "(.py, .js, .jsx, .mjs, .cjs).",
            400,
        )

    return f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/{file_path}"


# Downloads the file text, with three more safety limits:
#   - a timeout, so a slow server can't tie us up forever;
#   - no redirects, so GitHub can't bounce us to some other address;
#   - a size cap while streaming, so a huge file is cut off early instead
#     of being fully loaded into memory.
#
# The byte cap is MAX_CODE_CHARS * 4 because one character can take up to
# 4 bytes. The exact character limit is checked later in service.py.
def fetch_github_file(url):
    raw_url = to_raw_url(url)
    byte_limit = MAX_CODE_CHARS * 4
    data = bytearray()

    try:
        with httpx.Client(
            timeout=FETCH_TIMEOUT_SECONDS, follow_redirects=False
        ) as client:
            with client.stream("GET", raw_url) as response:
                if response.status_code == 404:
                    raise ReviewError(
                        "File not found. Private repositories are not supported.",
                        404,
                    )
                if response.status_code != 200:
                    raise ReviewError(
                        f"GitHub answered with status {response.status_code}.", 502
                    )
                for piece in response.iter_bytes():
                    data.extend(piece)
                    if len(data) > byte_limit:
                        raise ReviewError("That file is too large to scan.", 413)
    except httpx.HTTPError:
        raise ReviewError(
            "Could not reach GitHub. Please try again in a moment.", 502
        )

    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        raise ReviewError("That file is not valid UTF-8 text.", 400)