import app.service as service
from app.errors import ReviewError
from app.splitter import split_code


def check(label, condition):
    print("PASS" if condition else "FAIL", label)


# Test data builders. The Python function is 15 lines (decorator, def,
# 12 body lines, return). The JavaScript handler is 18 lines and has blank
# lines INSIDE it, to prove we don't cut through the middle of it.
def make_python_function(name):
    body = "\n".join(f"    value_{i} = {i}" for i in range(12))
    return f"@app.route('/{name}')\ndef {name}():\n{body}\n    return value_0\n"


def make_js_handler(name):
    body = "\n\n".join(f"  const part{i} = req.query.p{i};" for i in range(8))
    return f"app.get('/{name}', (req, res) => {{\n{body}\n  res.send(part0);\n}});\n"


# True if the chunks touch end to end with no gap and no overlap.
def covers_whole_file(chunks, total_lines):
    expected_start = 1
    for chunk in chunks:
        if chunk["start_line"] != expected_start:
            return False
        expected_start = chunk["end_line"] + 1
    return expected_start == total_lines + 1


python_code = "\n\n".join(make_python_function(f"function_{i}") for i in range(6))
js_code = "\n".join(make_js_handler(f"handler_{i}") for i in range(3))

print("--- splitter ---")

short = "x = 1\ny = 2\n"
parts = split_code(short)
check("short code stays as one untouched chunk", len(parts) == 1 and parts[0]["text"] == short)

for label, code in (("python", python_code), ("javascript", js_code)):
    lines = code.splitlines()
    chunks = split_code(code)
    check(f"{label}: split into several chunks", len(chunks) > 1)
    check(f"{label}: chunks cover the file with no gaps", covers_whole_file(chunks, len(lines)))
    check(
        f"{label}: chunks glued together equal the original",
        "\n".join(c["text"] for c in chunks) == "\n".join(lines),
    )
    check(
        f"{label}: each chunk's first line matches the original line",
        all(lines[c["start_line"] - 1] == c["text"].splitlines()[0] for c in chunks),
    )

py_chunks = split_code(python_code)
check(
    "python: no function is cut in half",
    all(
        c["text"].count("def ") == c["text"].count("return value_0")
        and c["text"].count("@app.route") == c["text"].count("def ")
        for c in py_chunks
    ),
)

js_chunks = split_code(js_code)
check(
    "javascript: braces are balanced in every chunk",
    all(c["text"].count("{") == c["text"].count("}") for c in js_chunks),
)

print("--- service (fake Gemini, no quota used) ---")

# Skip the real waiting so the test runs instantly.
service.PAUSE_BETWEEN_CHUNKS = 0
service.FIRST_WAIT_SECONDS = 0


def fake_ok(code):
    return {
        "findings": [
            {"card_id": "eval-injection", "severity": "High", "line_number": 2, "line_text": "x"}
        ],
        "summary": {},
    }


# Every chunk reports "line 2 of this chunk". After the service converts the
# numbers, they should be start_line + 1 of each chunk in the whole file.
service.build_report = fake_ok
report = service.review_code(python_code)
expected = sorted(c["start_line"] + 1 for c in split_code(python_code))
actual = sorted(f["line_number"] for f in report["findings"])
check("line numbers are converted to whole-file numbers", actual == expected)

# Fails twice with a 503, then works: retry should hide the problem.
calls = {"count": 0}


def flaky(code):
    calls["count"] += 1
    if calls["count"] <= 2:
        raise Exception("503 UNAVAILABLE. This model is currently experiencing high demand.")
    return fake_ok(code)


service.build_report = flaky
report = service.review_code("x = 1\n")
check("a temporary 503 is retried and then succeeds", calls["count"] == 3 and len(report["findings"]) == 1)


# One chunk always fails: the others should still come back, and the failed
# range must be listed under "skipped".
def one_chunk_fails(code):
    if "def function_2" in code:
        raise Exception("503 UNAVAILABLE")
    return fake_ok(code)


service.build_report = one_chunk_fails
report = service.review_code(python_code)
check(
    "a failed chunk is listed as skipped, the rest are kept",
    len(report["skipped"]) == 1 and len(report["findings"]) == 5,
)


def always_fails(code):
    raise Exception("503 UNAVAILABLE")


service.build_report = always_fails
try:
    service.review_code("x = 1\n")
    check("every chunk failing raises a friendly error", False)
except ReviewError as error:
    check("every chunk failing raises a friendly error", error.status_code == 503)

try:
    service.review_code("a" * (service.MAX_CODE_CHARS + 1))
    check("oversized input is rejected", False)
except ReviewError as error:
    check("oversized input is rejected", error.status_code == 413)