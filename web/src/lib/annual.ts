/**
 * A run's calendar years, from the daily equity curve a report already
 * carries (Fund.equity) -- derived here rather than sent, as the contract
 * does for anything the client can compute exactly.
 *
 * THE SAME ARITHMETIC AS THE ENGINE'S. research/analysis/performance_analyzer.py
 * `annual_returns` takes each year's last equity over the previous year's
 * last, and measures the first year from the curve's own first point. This
 * does exactly that, so the best and worst rows here are the metrics'
 * best_year_pct / worst_year_pct (up to the curve's daily resampling and
 * its rounding to cents).
 *
 * BUY AND HOLD beside it comes from Fund.hold: the fund's close at its
 * first bar and at each year's last (tools/export_ui_data.py
 * year_end_closes), split into years on the same index as the equity. Its
 * balance is the strategy's starting balance grown by the price alone.
 */

/** Fund.hold: the first bar's close, then each calendar year's last. */
export interface HoldCloses {
  dates: string[];
  close: number[];
}

export interface YearRow {
  year: number;
  /** The balance the year is measured from: the previous year's close, or
   * the curve's first point for the first year. */
  startBalance: number;
  endBalance: number;
  change: number;
  returnPct: number;
  /** Deepest fall from a peak within the year, as a positive percent. The
   * peak starts at startBalance, so a fall on the year's first day counts. */
  maxDrawdownPct: number;
  /** First and last dates the curve has in this year (YYYY-MM-DD). */
  firstDate: string;
  lastDate: string;
  /** The window starts after the year's first week or ends before its last. */
  partial: boolean;
  /** Buying the fund at the first bar and never selling; absent on a report
   * archived before Fund.hold was sent. */
  holdReturnPct?: number;
  holdBalance?: number;
}

export function annualRows(dates: string[], equity: number[], hold?: HoldCloses): YearRow[] {
  const rows: YearRow[] = [];
  const n = Math.min(dates.length, equity.length);
  let previousClose: number | null = null;
  let current: YearRow | null = null;
  let peak = 0;

  for (let i = 0; i < n; i++) {
    const date = dates[i] as string;
    const value = equity[i] as number;
    const year = Number(date.slice(0, 4));
    if (!current || current.year !== year) {
      if (current) {
        rows.push(current);
        previousClose = current.endBalance;
      }
      const startBalance: number = previousClose ?? value;
      current = {
        year,
        startBalance,
        endBalance: value,
        change: 0,
        returnPct: 0,
        maxDrawdownPct: 0,
        firstDate: date,
        lastDate: date,
        partial: false,
      };
      peak = startBalance;
    }
    current.endBalance = value;
    current.lastDate = date;
    peak = Math.max(peak, value);
    if (peak > 0) current.maxDrawdownPct = Math.max(current.maxDrawdownPct, (1 - value / peak) * 100);
  }
  if (current) rows.push(current);

  for (const row of rows) {
    row.change = row.endBalance - row.startBalance;
    row.returnPct = row.startBalance > 0 ? (row.endBalance / row.startBalance - 1) * 100 : 0;
  }
  // Only the window's ends can be part years; a gap mid-run is still a year.
  const first = rows[0];
  const last = rows[rows.length - 1];
  if (first && first.firstDate.slice(5) > "01-07") first.partial = true;
  if (last && last.lastDate.slice(5) < "12-24") last.partial = true;
  if (first && hold) addHold(rows, first.startBalance, hold);
  return rows;
}

function addHold(rows: YearRow[], startBalance: number, hold: HoldCloses): void {
  const base = hold.close[0];
  if (base === undefined || !(base > 0)) return;
  const byYear = new Map<number, { close: number; previous: number }>();
  for (let k = 1; k < Math.min(hold.dates.length, hold.close.length); k++) {
    const close = hold.close[k] as number;
    const previous = hold.close[k - 1] as number;
    byYear.set(Number((hold.dates[k] as string).slice(0, 4)), { close, previous });
  }
  for (const row of rows) {
    const point = byYear.get(row.year);
    if (!point || !(point.previous > 0)) continue;
    row.holdReturnPct = (point.close / point.previous - 1) * 100;
    row.holdBalance = startBalance * (point.close / base);
  }
}
