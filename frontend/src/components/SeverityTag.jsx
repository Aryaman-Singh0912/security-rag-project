// A severity is always shown as a written word, and the colour only adds to
// it. That way the meaning never depends on colour alone, which matters for
// colour-blind readers and for black-and-white printing.
const STYLES = {
  Critical:
    "border-severity-critical text-severity-critical bg-severity-critical/10",
  High: "border-severity-high text-severity-high bg-severity-high/10",
  Medium: "border-severity-medium text-severity-medium bg-severity-medium/10",
  Low: "border-severity-low text-severity-low bg-severity-low/10",
};

export default function SeverityTag({ severity }) {
  return (
    <span
      className={`inline-block rounded-sm border px-2 py-0.5 text-sm font-semibold ${
        STYLES[severity] || STYLES.Low
      }`}
    >
      {severity}
    </span>
  );
}
