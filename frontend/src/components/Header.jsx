export default function Header({ view, historyCount, onNavigate }) {
  // The page you are on gets a gold underline and gold text.
  const linkClass = (name) =>
    `min-h-11 border-b-2 px-3 font-semibold ${
      view === name
        ? "border-gold text-gold"
        : "border-transparent text-muted hover:text-ink"
    }`;

  return (
    <header className="no-print border-b border-purple">
      <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-2 px-4 py-3 sm:px-6">
        <button
          type="button"
          onClick={() => onNavigate("scan")}
          className="font-display text-2xl uppercase tracking-wide text-gold"
        >
          Code Security Review
        </button>
        <nav aria-label="Main" className="flex gap-2">
          <button
            type="button"
            onClick={() => onNavigate("scan")}
            aria-current={view === "scan" ? "page" : undefined}
            className={linkClass("scan")}
          >
            New scan
          </button>
          <button
            type="button"
            onClick={() => onNavigate("history")}
            aria-current={view === "history" ? "page" : undefined}
            className={linkClass("history")}
          >
            History ({historyCount})
          </button>
        </nav>
      </div>
    </header>
  );
}
