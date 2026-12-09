import { MAX_HISTORY } from "./config";

const STORAGE_KEY = "securityReviewHistory";

// Scan history lives in the browser's localStorage, so there is no account
// and no database. Only the finished report is saved. The pasted code itself
// is not saved, because code can contain secrets.
//
// Every function here returns the new list, so App.jsx can put it straight
// into its state. Storage can be full or blocked (for example in a private
// window), so each write is wrapped: history is a convenience, and a failed
// save must never break a scan.
export function loadHistory() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    const list = raw ? JSON.parse(raw) : [];
    return Array.isArray(list) ? list : [];
  } catch {
    return [];
  }
}

function store(list) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(list));
  } catch {
    // Not saved. The list in memory is still correct for this visit.
  }
  return list;
}

export function addScan(history, entry) {
  return store([entry, ...history].slice(0, MAX_HISTORY));
}

export function removeScan(history, id) {
  return store(history.filter((entry) => entry.id !== id));
}

export function clearHistory() {
  return store([]);
}
