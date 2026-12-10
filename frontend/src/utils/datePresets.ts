export type DateRange = { fromDate?: string; toDate?: string };

export const DATE_PRESETS = [
  "Oggi",
  "7 giorni",
  "Mese corrente",
  "Mese scorso",
  "3 mesi",
  "Anno corrente",
  "Tutto",
] as const;

export type DatePreset = (typeof DATE_PRESETS)[number];

// Data locale in formato YYYY-MM-DD (toISOString userebbe UTC e sbaglierebbe giorno vicino a mezzanotte).
function iso(d: Date): string {
  const m = String(d.getMonth() + 1).padStart(2, "0");
  const day = String(d.getDate()).padStart(2, "0");
  return `${d.getFullYear()}-${m}-${day}`;
}

export function presetRange(preset: DatePreset, now: Date = new Date()): DateRange {
  const y = now.getFullYear();
  const m = now.getMonth();
  const d = now.getDate();
  switch (preset) {
    case "Oggi":
      return { fromDate: iso(now), toDate: iso(now) };
    case "7 giorni":
      return { fromDate: iso(new Date(y, m, d - 6)), toDate: iso(now) };
    case "Mese corrente":
      return { fromDate: iso(new Date(y, m, 1)), toDate: iso(now) };
    case "Mese scorso":
      return { fromDate: iso(new Date(y, m - 1, 1)), toDate: iso(new Date(y, m, 0)) };
    case "3 mesi":
      return { fromDate: iso(new Date(y, m, d - 90)), toDate: iso(now) };
    case "Anno corrente":
      return { fromDate: iso(new Date(y, 0, 1)), toDate: iso(now) };
    case "Tutto":
      return {};
  }
}

// Preset attivo = quello il cui intervallo coincide con le date correnti (null se impostate a mano).
export function activePreset(range: DateRange, now: Date = new Date()): DatePreset | null {
  return (
    DATE_PRESETS.find((p) => {
      const r = presetRange(p, now);
      return r.fromDate === range.fromDate && r.toDate === range.toDate;
    }) ?? null
  );
}
