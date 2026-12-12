/**
 * Calendar years from the daily equity curve. The first case is the
 * engine's own definition (performance_analyzer.annual_returns): each year
 * against the previous year's close, the first against the curve's start.
 */
import { describe, expect, it } from "vitest";

import { annualRows } from "./annual";

describe("annualRows", () => {
  it("measures each year from the previous year's close, the first from the start", () => {
    const rows = annualRows(
      ["2020-03-02", "2020-12-31", "2021-01-04", "2021-12-31", "2022-01-03", "2022-06-30"],
      [100, 150, 140, 180, 170, 90],
    );
    expect(rows.map((r) => r.year)).toEqual([2020, 2021, 2022]);
    expect(rows.map((r) => r.startBalance)).toEqual([100, 150, 180]);
    expect(rows.map((r) => r.endBalance)).toEqual([150, 180, 90]);
    expect(rows[0]?.returnPct).toBeCloseTo(50);
    expect(rows[1]?.returnPct).toBeCloseTo(20);
    expect(rows[2]?.returnPct).toBeCloseTo(-50);
    expect(rows[2]?.change).toBe(-90);
    // Both ends are part years; the full middle one is not.
    expect(rows.map((r) => r.partial)).toEqual([true, false, true]);
  });

  it("counts a fall from the previous close on the year's first day as drawdown", () => {
    const rows = annualRows(
      ["2020-01-02", "2020-12-31", "2021-01-04", "2021-03-01", "2021-12-31"],
      [100, 200, 150, 220, 110],
    );
    expect(rows[0]?.maxDrawdownPct).toBe(0);
    expect(rows[1]?.maxDrawdownPct).toBeCloseTo(50); // 220 -> 110
    expect(annualRows(["2020-01-02", "2021-01-04"], [200, 150])[1]?.maxDrawdownPct).toBeCloseTo(25);
  });

  it("puts buy and hold beside each year, grown from the same start", () => {
    const rows = annualRows(
      ["2020-03-02", "2020-12-31", "2021-01-04", "2021-12-31"],
      [100, 150, 140, 180],
      { dates: ["2020-03-02", "2020-12-31", "2021-12-31"], close: [10, 30, 15] },
    );
    expect(rows[0]?.holdReturnPct).toBeCloseTo(200);
    expect(rows[1]?.holdReturnPct).toBeCloseTo(-50);
    expect(rows.map((r) => r.holdBalance)).toEqual([300, 150]);
  });

  it("leaves buy and hold out when the report has none", () => {
    const rows = annualRows(["2020-01-02", "2020-12-31"], [100, 110]);
    expect(rows[0]?.holdReturnPct).toBeUndefined();
    expect(annualRows(["2020-01-02"], [100], { dates: [], close: [] })[0]?.holdBalance).toBeUndefined();
  });

  it("is empty for an empty curve", () => {
    expect(annualRows([], [])).toEqual([]);
  });
});
