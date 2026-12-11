import { useEffect, useState } from "react";
import { MAX_CODE_CHARS } from "../config";

// The home screen. It has two modes, pasted code or a GitHub link. This
// component only collects the input. The request itself is made by App.jsx,
// which receives the input through the onSubmit prop, so changing how
// requests work never means editing the form.
export default function ScanForm({ loading, error, onSubmit, onShowSample }) {
  const [mode, setMode] = useState("code");
  const [code, setCode] = useState("");
  const [url, setUrl] = useState("");
  const [seconds, setSeconds] = useState(0);

  // A big file is reviewed piece by piece, so a scan can take a minute or
  // more. Counting the seconds shows the person that the page has not frozen.
  useEffect(() => {
    if (!loading) {
      setSeconds(0);
      return undefined;
    }
    const timer = setInterval(() => setSeconds((value) => value + 1), 1000);
    return () => clearInterval(timer);
  }, [loading]);

  const tooLong = code.length > MAX_CODE_CHARS;
  const hasInput =
    mode === "code" ? code.trim() !== "" && !tooLong : url.trim() !== "";
  const canSubmit = hasInput && !loading;

  function handleSubmit(event) {
    event.preventDefault();
    if (!canSubmit) return;

    if (mode === "code") {
      const lineCount = code.split("\n").length;
      onSubmit({ code }, `Pasted code, ${lineCount} lines`);
    } else {
      onSubmit({ github_url: url.trim() }, url.trim());
    }
  }

  const tabClass = (name) =>
    `min-h-11 border-b-2 px-4 font-semibold ${
      mode === name
        ? "border-gold text-gold"
        : "border-transparent text-muted hover:text-ink"
    }`;

  return (
    <section>
      <h1 className="font-display text-5xl uppercase leading-none sm:text-7xl md:text-8xl">
        <span className="block text-gold">Check your code</span>
        <span className="block text-purple-bright">for security bugs</span>
      </h1>
      <p className="mt-6 max-w-2xl text-pretty text-lg text-muted">
        Paste a Python or JavaScript file, or link to one on GitHub. You get a
        list of security problems, each with the exact line, an explanation in
        plain words and a suggested fix.
      </p>

      <form
        onSubmit={handleSubmit}
        className="mt-10 border border-purple bg-surface p-4 sm:p-6"
      >
        <div className="flex gap-2 border-b border-purple">
          <button
            type="button"
            aria-pressed={mode === "code"}
            onClick={() => setMode("code")}
            className={tabClass("code")}
          >
            Paste code
          </button>
          <button
            type="button"
            aria-pressed={mode === "url"}
            onClick={() => setMode("url")}
            className={tabClass("url")}
          >
            GitHub link
          </button>
        </div>

        {mode === "code" ? (
          <div className="mt-5">
            <label htmlFor="code" className="block font-semibold">
              Code to review
            </label>
            <textarea
              id="code"
              value={code}
              onChange={(event) => setCode(event.target.value)}
              rows={14}
              spellCheck={false}
              placeholder="Paste your code here"
              className="mt-2 w-full resize-y border border-purple bg-charcoal p-3 font-mono text-xl text-ink placeholder:text-muted code-scroll"
            />
            <p className={`mt-2 text-sm ${tooLong ? "font-semibold text-gold" : "text-muted"}`}>
              {code.length.toLocaleString()} of {MAX_CODE_CHARS.toLocaleString()} characters
            </p>
            {tooLong && (
              <p className="mt-1 text-gold">
                This is over the limit, so the Review code button is turned off.
                Shorten the code or scan it in parts.
              </p>
            )}
          </div>
        ) : (
          <div className="mt-5">
            <label htmlFor="url" className="block font-semibold">
              Link to one file on GitHub
            </label>
            <input
              id="url"
              type="url"
              value={url}
              onChange={(event) => setUrl(event.target.value)}
              placeholder="https://github.com/owner/repo/blob/main/app.py"
              className="mt-2 w-full border border-purple bg-charcoal p-3 font-mono text-sm text-ink placeholder:text-muted"
            />
            <p className="mt-2 text-sm text-muted">
              The file must be a .py, .js, .jsx, .mjs or .cjs file in a public repository.
            </p>
          </div>
        )}

        {error && (
          <p role="alert" className="mt-5 border border-gold p-3 text-gold">
            {error}
          </p>
        )}

        <div className="mt-5 flex flex-wrap gap-3">
          <button
            type="submit"
            disabled={!canSubmit}
            className="min-h-12 bg-gold px-6 font-semibold text-charcoal disabled:opacity-40"
          >
            {loading ? "Reviewing" : "Review code"}
          </button>
          <button
            type="button"
            onClick={onShowSample}
            disabled={loading}
            className="min-h-12 border border-purple px-6 font-semibold text-ink hover:bg-purple disabled:opacity-40"
          >
            View a sample report
          </button>
        </div>

        {loading && (
          <div className="mt-4">
            <p role="status" className="text-ink">
              Reviewing your code. A large file can take a minute or more.
            </p>
            <p aria-hidden="true" className="text-sm text-muted">
              {seconds} seconds so far
            </p>
          </div>
        )}

        <p className="mt-6 max-w-3xl text-sm text-muted">
          An AI model writes the review, so confirm each finding yourself
          before you act on it. Your code is sent to Google's Gemini API. On
          the free tier Google may use submitted data to improve its products,
          so do not paste code that contains live passwords or keys.
        </p>
      </form>
    </section>
  );
}
