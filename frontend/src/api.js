import { API_URL, REQUEST_TIMEOUT_MS } from "./config";

// Turns an error response into one plain sentence for the person.
// Our own backend errors look like {"detail": "a plain sentence"}. FastAPI's
// automatic input check (status 422) sends "detail" as a list instead, which
// is not written for people, so that case gets a general message.
async function readError(response) {
  try {
    const body = await response.json();
    if (typeof body.detail === "string") return body.detail;
    if (Array.isArray(body.detail)) {
      return "The request was not accepted. Check that the code or link is filled in correctly.";
    }
  } catch {
    // The body was not JSON, so fall through to the general message.
  }
  return `The server answered with an error (status ${response.status}).`;
}

// Sends one JSON request and returns the response. Every failure leaves this
// function as an Error whose message is already safe to show on screen:
//   - a request that takes too long is cancelled with an AbortController;
//   - fetch() throws a TypeError when the server cannot be reached at all.
//     A browser also reports a CORS block this way, which is why the message
//     mentions the address.
async function postJson(path, payload) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

  try {
    const response = await fetch(`${API_URL}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
      signal: controller.signal,
    });
    if (!response.ok) {
      throw new Error(await readError(response));
    }
    return response;
  } catch (error) {
    if (error.name === "AbortError") {
      throw new Error("The scan took too long and was stopped. Try a smaller file.");
    }
    if (error instanceof TypeError) {
      throw new Error(
        "Could not reach the server. Check that the backend is running and that the page is opened at http://localhost:5173."
      );
    }
    throw error;
  } finally {
    clearTimeout(timer);
  }
}

// payload is either { code: "..." } or { github_url: "..." }.
export async function reviewCode(payload) {
  const response = await postJson("/api/review", payload);
  return response.json();
}

// The backend builds the Markdown text, so the file layout is defined in
// one place (backend/app/exporter.py) and not copied into the frontend.
export async function exportMarkdown(report) {
  const response = await postJson("/api/export/markdown", {
    findings: report.findings,
    summary: report.summary,
    skipped: report.skipped || [],
  });
  return response.text();
}
