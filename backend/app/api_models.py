from typing import Any

from pydantic import BaseModel, model_validator


# The shape of the JSON that the frontend sends to /api/review.
# FastAPI uses this class to check the incoming data automatically. If the
# check fails, the visitor gets a 422 error before any of our code runs.
class ReviewRequest(BaseModel):
    code: str | None = None
    github_url: str | None = None

    # Exactly one of the two fields must be filled in.
    @model_validator(mode="after")
    def exactly_one_source(self):
        if bool(self.code) == bool(self.github_url):
            raise ValueError("Send either 'code' or 'github_url', but not both and not neither.")
        return self


# The shape of the report the frontend sends back to us for Markdown export.
# The finding fields are kept loose (any value) on purpose, so this class
# never rejects a report because of a small type difference such as a CWE
# stored as a number versus text.
class ExportRequest(BaseModel):
    findings: list[dict[str, Any]]
    summary: dict[str, int]
    skipped: list[dict[str, int]] = []