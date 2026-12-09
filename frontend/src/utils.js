export const SEVERITIES = ["Critical", "High", "Medium", "Low"];

// Saves text as a file in the person's Downloads folder. Browsers have no
// "save this text" command, so we wrap the text in a Blob (an in-memory
// file), give it a temporary address, and click an invisible link to that
// address. The address is released afterwards so the memory is freed.
export function downloadTextFile(filename, text) {
  const blob = new Blob([text], { type: "text/markdown;charset=utf-8" });
  const address = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = address;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(address);
}

// The backend stores the CWE as text. This makes sure it always reads
// "CWE-89" whether the stored value is "CWE-89" or just "89".
export function formatCwe(value) {
  const text = String(value ?? "").trim();
  if (text === "") return "";
  return /^cwe/i.test(text) ? text : `CWE-${text}`;
}

export function formatDate(timestamp) {
  return new Date(timestamp).toLocaleString(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

// Turns {"Critical": 1, "High": 2, ...} into "1 Critical, 2 High".
// Severities with a count of zero are left out.
export function describeSummary(summary) {
  const parts = SEVERITIES.filter((name) => summary?.[name] > 0).map(
    (name) => `${summary[name]} ${name}`
  );
  return parts.length > 0 ? parts.join(", ") : "No findings";
}
