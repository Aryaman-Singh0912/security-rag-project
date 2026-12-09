import SeverityTag from "./SeverityTag";
import { formatCwe } from "../utils";

// One problem in the report. Every value shown here came from the AI model
// or from the scanned code, so it is rendered as plain text and never as
// HTML. React escapes text automatically. Do not replace these with
// dangerouslySetInnerHTML, because a pasted file could contain markup meant
// to run in the page (an XSS attack, one of the problems this tool looks for).
export default function FindingItem({ finding }) {
  const cwe = formatCwe(finding.cwe_id);

  return (
    <li className="py-6">
      <div className="flex flex-wrap items-center gap-3">
        <SeverityTag severity={finding.severity} />
        <h3 className="text-xl font-semibold">{finding.name}</h3>
      </div>
      <p className="mt-2 text-muted">
        Line {finding.line_number}
        {cwe && `, ${cwe}`}
        {finding.owasp && `, OWASP ${finding.owasp}`}
      </p>

      {/* The flagged line with its line number in a gutter, like an editor.
          The gutter is hidden from screen readers because the line number
          is already written in the text above. */}
      <div className="mt-4 flex overflow-x-auto bg-surface py-3 font-mono text-sm">
        <span
          aria-hidden="true"
          className="w-12 shrink-0 select-none pr-3 text-right text-purple-bright"
        >
          {finding.line_number}
        </span>
        <pre className="m-0">
          <code>{finding.line_text}</code>
        </pre>
      </div>

      <h4 className="mt-5 font-semibold text-gold">What is wrong</h4>
      <p className="mt-1 max-w-3xl">{finding.explanation}</p>

      <h4 className="mt-4 font-semibold text-gold">How to fix it</h4>
      <p className="mt-1 max-w-3xl">{finding.fix}</p>
    </li>
  );
}
