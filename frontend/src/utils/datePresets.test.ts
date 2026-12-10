import { describe, expect, it } from "vitest";
import { activePreset, presetRange } from "./datePresets";

const now = new Date(2026, 11, 10); // 10/12/2026

describe("datePresets", () => {
  it("calcola gli intervalli", () => {
    expect(presetRange("Oggi", now)).toEqual({ fromDate: "2026-12-10", toDate: "2026-12-10" });
    expect(presetRange("7 giorni", now).fromDate).toBe("2026-12-04");
    expect(presetRange("Mese corrente", now).fromDate).toBe("2026-12-01");
    expect(presetRange("Mese scorso", now)).toEqual({ fromDate: "2026-11-01", toDate: "2026-11-30" });
    expect(presetRange("3 mesi", now).fromDate).toBe("2026-09-11");
    expect(presetRange("Anno corrente", now).fromDate).toBe("2026-01-01");
    expect(presetRange("Tutto", now)).toEqual({});
  });

  it("gestisce il cambio anno per Mese scorso", () => {
    expect(presetRange("Mese scorso", new Date(2027, 0, 15))).toEqual({
      fromDate: "2026-12-01",
      toDate: "2026-12-31",
    });
  });

  it("riconosce il preset attivo", () => {
    expect(activePreset(presetRange("3 mesi", now), now)).toBe("3 mesi");
    expect(activePreset({ fromDate: "2026-01-05" }, now)).toBeNull();
    expect(activePreset({}, now)).toBe("Tutto");
  });
});
