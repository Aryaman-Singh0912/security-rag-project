from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, PlainTextResponse
from fastapi import Request
from app.api_models import ExportRequest, ReviewRequest
from app.config import ALLOWED_ORIGINS
from app.errors import ReviewError
from app.exporter import report_to_markdown
from app.github_fetch import fetch_github_file
from app.rate_limit import check_rate_limit
from app.service import review_code

app = FastAPI(title="Security Code Review API")

# Lets the frontend (a different address while developing) call this API.
# We allow only the listed origins, and only the methods and headers we use.
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


# Turns any ReviewError raised anywhere in our code into a JSON answer like
# {"detail": "message"} with the right status code. The frontend can show
# "detail" directly to the user.
@app.exception_handler(ReviewError)
async def handle_review_error(request: Request, error: ReviewError):
    return JSONResponse(status_code=error.status_code, content={"detail": error.message})


# A tiny endpoint to check that the server is alive.
@app.get("/api/health")
def health():
    return {"status": "ok"}


# The main endpoint. The visitor sends either pasted code or a GitHub link.
#
# It is a normal "def", not "async def", on purpose. A review takes many
# seconds of waiting on network calls. FastAPI runs normal functions in a
# thread pool, so one slow scan doesn't freeze the server for everyone else.
# The rate limiter runs first through `dependencies`.
@app.post("/api/review", dependencies=[Depends(check_rate_limit)])
def review(body: ReviewRequest):
    if body.github_url:
        code = fetch_github_file(body.github_url)
    else:
        code = body.code
    return review_code(code)


# Turns a report the frontend already has into Markdown text for download.
# No Gemini call happens here, so it is not rate limited.
@app.post("/api/export/markdown", response_class=PlainTextResponse)
def export_markdown(report: ExportRequest):
    return report_to_markdown(report.model_dump())

@app.get("/api/debug-ip")  # TEMPORARY, to measure Render's proxy headers
def debug_ip(request: Request):
    headers = request.headers
    return {
        "client_host": request.client.host if request.client else None,
        "x_forwarded_for": ",".join(headers.getlist("x-forwarded-for")),
        "cf_connecting_ip": headers.get("cf-connecting-ip"),
    }