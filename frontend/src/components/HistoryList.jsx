import { describeSummary, formatDate } from "../utils";

// The list of past scans kept in this browser. Opening one hands the saved
// entry back to App.jsx, which shows it in the same report screen.
export default function HistoryList({ history, onOpen, onDelete, onClear }) {
  function handleClear() {
    if (window.confirm("Delete all saved scans from this browser?")) {
      onClear();
    }
  }

  return (
    <section>
      <h1 className="font-display text-5xl uppercase leading-none text-gold sm:text-7xl">
        History
      </h1>
      <p className="mt-4 max-w-2xl text-muted">
        Scans are saved in this browser only, and only the reports are kept. The
        pasted code itself is not saved.
      </p>

      {history.length === 0 ? (
        <p className="mt-8">
          You have not run any scans yet. Your finished scans will appear here.
        </p>
      ) : (
        <>
          <ul className="mt-8 divide-y divide-purple border-y border-purple">
            {history.map((entry) => (
              <li
                key={entry.id}
                className="flex flex-col gap-3 py-4 sm:flex-row sm:items-center sm:justify-between"
              >
                <div className="min-w-0">
                  <p className="break-all font-semibold">{entry.source}</p>
                  <p className="text-muted">{formatDate(entry.createdAt)}</p>
                  <p className="text-muted">{describeSummary(entry.report.summary)}</p>
                </div>
                <div className="flex shrink-0 gap-2">
                  <button
                    type="button"
                    onClick={() => onOpen(entry)}
                    className="min-h-11 bg-gold px-5 font-semibold text-charcoal"
                  >
                    Open report
                  </button>
                  <button
                    type="button"
                    onClick={() => onDelete(entry.id)}
                    className="min-h-11 border border-purple px-5 font-semibold hover:bg-purple"
                  >
                    Delete
                  </button>
                </div>
              </li>
            ))}
          </ul>
          <button
            type="button"
            onClick={handleClear}
            className="mt-6 min-h-11 border border-purple px-5 font-semibold hover:bg-purple"
          >
            Delete all scans
          </button>
        </>
      )}
    </section>
  );
}
