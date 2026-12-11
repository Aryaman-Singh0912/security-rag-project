import { useState } from "react";
import FindingItem from "./FindingItem";
import { exportMarkdown } from "../api";
import { SEVERITIES, downloadTextFile, formatDate } from "../utils";

// The colour of each count number. Each class is written out in full because
// Tailwind only creates classes it can find as complete words in the files.
const COUNT_COLORS = {
  Critical: "text-severity-critical",
  High: "text-severity-high",
  Medium: "text-severity-medium",
  Low: "text-severity-low",
};

// Shows one finished scan. "entry" is { id, source, createdAt, report }, the
// same object that is stored in the history, so a report opened from the
// history looks exactly like a fresh one.
export default function ReportView({ entry, onNewScan }) {
  const { report } = entry;
  const findings = report.findings || [];
  const skipped = report.skipped || [];

  const [exporting, setExporting] = useState(false);
  const [exportError, setExportError] = useState("");

  async function handleDownload() {
    setExporting(true);
    setExportError("");
    try {
      const text = await exportMarkdown(report);
      downloadTextFile("security-report.md", text);
    } catch (error) {
      setExportError(error.message);
    } finally {
      setExporting(false);
    }
  }

  return (
    <section>
      <h1 className="font-display text-5xl uppercase leading-none text-gold sm:text-7xl">
        Report
      </h1>
      <p className="mt-4 break-all text-muted">{entry.source}</p>
      <p className="text-muted">{formatDate(entry.createdAt)}</p>

      {/* The Save as PDF button opens the browser's print dialog. In that
          dialog choose "Save as PDF" as the printer. The print styles in
          index.css make the page readable on white paper. */}
      <div className="no-print mt-6 flex flex-wrap gap-3">
        <button
          type="button"
          onClick={onNewScan}
          className="min-h-12 bg-gold px-6 font-semibold text-charcoal"
        >
          New scan
        </button>
        <button
          type="button"
          onClick={handleDownload}
          disabled={exporting}
          className="min-h-12 border border-purple px-6 font-semibold hover:bg-purple disabled:opacity-40"
        >
          {exporting ? "Preparing file" : "Download Markdown"}
        </button>
        <button
          type="button"
          onClick={() => window.print()}
          className="min-h-12 border border-purple px-6 font-semibold hover:bg-purple"
        >
          Save as PDF
        </button>
      </div>
      {exportError && (
        <p
          role="alert"
          className="no-print mt-4 border border-gold p-3 text-gold"
        >
          {exportError}
        </p>
      )}

      {/* Counts per severity as one ruled strip. The outer top and left
          borders belong to the grid and the right and bottom borders belong
          to each cell, which draws every line exactly once. A count above
          zero takes its severity colour, a zero is dimmed. */}
      <dl className="mt-8 grid grid-cols-2 border-l border-t border-purple sm:grid-cols-4">
        {SEVERITIES.map((name) => (
          <div key={name} className="border-b border-r border-purple p-4">
            <dt className="text-muted">{name}</dt>
            <dd
              className={`font-display text-5xl ${
                (report.summary?.[name] ?? 0) > 0
                  ? COUNT_COLORS[name]
                  : "text-muted"
              }`}
            >
              {report.summary?.[name] ?? 0}
            </dd>
          </div>
        ))}
      </dl>

      {/* A failed piece must never look like a clean piece, so the report
          says plainly which line ranges were not checked. */}
      {skipped.length > 0 && (
        <section className="mt-8 border border-gold p-4">
          <h2 className="font-semibold text-gold">
            Some parts of the file were not reviewed
          </h2>
          <p className="mt-1 max-w-3xl text-muted">
            The AI service failed on these line ranges, so nothing was checked
            there. Scan the file again to cover them.
          </p>
          <ul className="mt-2 list-disc pl-5">
            {skipped.map((part) => (
              <li key={part.start_line}>
                Lines {part.start_line} to {part.end_line}
              </li>
            ))}
          </ul>
        </section>
      )}

      <h2 className="mt-12 font-display text-4xl uppercase">Findings</h2>
      {findings.length === 0 ? (
        <p className="mt-4 max-w-3xl">
          No problems were found in the parts that were checked. That does not
          prove the code is safe, because the tool only looks for the types of
          weakness it has reference cards for.
        </p>
      ) : (
        <ul className="mt-4 divide-y divide-purple border-y border-purple">
          {findings.map((finding, index) => (
            <FindingItem
              key={`${finding.card_id}-${finding.line_number}-${index}`}
              finding={finding}
            />
          ))}
        </ul>
      )}

      <p className="mt-8 max-w-3xl text-sm text-muted">
        This report was written by an AI model and can be wrong or incomplete.
        Verify each finding before you act on it.
      </p>
    </section>
  );
}
