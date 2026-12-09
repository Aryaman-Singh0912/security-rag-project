// A severity is always shown as a written word, and the style only adds to
// it. That way the meaning never depends on colour alone, which matters for
// colour-blind readers and for black-and-white printing. Critical is the
// only solid gold tag, High is outlined gold, Medium is outlined purple and
// Low is outlined grey-purple.
const STYLES = {
  Critical: "border-gold bg-gold text-charcoal",
  High: "border-gold text-gold",
  Medium: "border-purple-bright text-ink",
  Low: "border-muted text-muted",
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
