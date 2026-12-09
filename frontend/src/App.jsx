import { useEffect, useState } from "react";
import Header from "./components/Header";
import ScanForm from "./components/ScanForm";
import ReportView from "./components/ReportView";
import HistoryList from "./components/HistoryList";
import { reviewCode } from "./api";
import { addScan, clearHistory, loadHistory, removeScan } from "./history";
import { SAMPLE_SOURCE, sampleReport } from "./sampleReport";

// App owns everything that more than one screen needs: which screen is
// showing, the report being viewed, the saved history, and whether a scan is
// running. The screens themselves only display data and report clicks back
// through props.
//
// There is no router library. With three screens, a single "view" value is
// enough. The limit is that the browser Back button leaves the site instead
// of returning to the previous screen. If that becomes annoying, react-router
// is the usual next step.
export default function App() {
  const [view, setView] = useState("scan");
  const [current, setCurrent] = useState(null);
  const [history, setHistory] = useState(loadHistory);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Start every screen at the top. Without this, opening a report from the
  // bottom of a long page would leave you scrolled down.
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [view]);

  async function handleSubmit(payload, source) {
    setLoading(true);
    setError("");
    try {
      const report = await reviewCode(payload);
      const entry = { id: String(Date.now()), source, createdAt: Date.now(), report };
      setHistory(addScan(history, entry));
      setCurrent(entry);
      setView("report");
    } catch (caught) {
      setError(caught.message);
    } finally {
      setLoading(false);
    }
  }

  // The sample is shown but not saved to the history.
  function showSample() {
    setCurrent({
      id: "sample",
      source: SAMPLE_SOURCE,
      createdAt: Date.now(),
      report: sampleReport,
    });
    setView("report");
  }

  function openFromHistory(entry) {
    setCurrent(entry);
    setView("report");
  }

  function navigate(name) {
    setView(name);
  }

  return (
    <>
      <a
        href="#main"
        className="no-print sr-only focus:not-sr-only focus:absolute focus:left-2 focus:top-2 focus:bg-gold focus:px-4 focus:py-2 focus:text-charcoal"
      >
        Skip to content
      </a>
      <Header view={view} historyCount={history.length} onNavigate={navigate} />
      <main id="main" className="mx-auto max-w-5xl px-4 py-10 sm:px-6 sm:py-16">
        {view === "scan" && (
          <ScanForm
            loading={loading}
            error={error}
            onSubmit={handleSubmit}
            onShowSample={showSample}
          />
        )}
        {view === "report" && current && (
          <ReportView entry={current} onNewScan={() => navigate("scan")} />
        )}
        {view === "history" && (
          <HistoryList
            history={history}
            onOpen={openFromHistory}
            onDelete={(id) => setHistory(removeScan(history, id))}
            onClear={() => setHistory(clearHistory())}
          />
        )}
      </main>
    </>
  );
}
