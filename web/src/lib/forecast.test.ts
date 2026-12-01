import { describe, expect, it } from "vitest";

import {
  POLL_IDLE_MS,
  POLL_RUNNING_MS,
  catalystKind,
  catalystRows,
  eventFactorText,
  eventSummary,
  handOffReport,
  horizonRows,
  inputDigest,
  inputRows,
  measuredText,
  observedText,
  pct,
  pollEvery,
  reportEvents,
  reportFileName,
  scheduledRows,
  shownRun,
  takeHandedOffReport,
  unknownText,
} from "@/lib/forecast";
import type {
  EventFactor,
  ForecastRun,
  ForecastSnapshot,
  GeneratedReport,
  ReportHorizon,
  ScheduledEvent,
} from "@/types/forecast";

function horizon(label: string, days: number, median: number): ReportHorizon {
  return {
    label,
    trading_days: days,
    bin_width_pct: 1.5,
    underflow_prob: 0.05,
    overflow_prob: 0.07,
    bins: [],
    summary: {
      mean_pct: median,
      median_pct: median,
      std_pct: 3,
      prob_positive: 0.52,
      expected_shortfall_5pct: -8.4,
      quantiles_pct: { p01: -9, p05: -6.6, p25: -2, p75: 2, p95: 6.4, p99: 8.5 },
    },
  };
}

const report = {
  symbol: "TQQQ",
  target_session: "2026-11-25",
  horizons: {
    tomorrow: horizon("Tomorrow (1D)", 1, 0.17),
    next_week: horizon("Next Week (5D)", 5, 0.5),
    next_month: horizon("Next Month (21D)", 21, 1),
    next_quarter: horizon("Next Quarter (63D)", 63, 2),
    next_year: horizon("Next Year (252D)", 252, 5),
  },
} as unknown as GeneratedReport;

function run(state: ForecastRun["state"], id: string): ForecastRun {
  return {
    id,
    symbol: "TQQQ",
    engine: "bootstrap",
    state,
    started_at: "2026-11-25T09:20:00+00:00",
    finished_at: null,
    progress: [],
    error: null,
    result: null,
  };
}

const snapshot = {
  overnight_futures_symbol: "NQ=F",
  overnight_futures_change_pct: -3.09,
  pre_market_change_pct: null,
  vix_level: 26.36,
  rvx_level: null,
  prev_close: 46.19,
  missing_inputs: ["pre_market_change_pct"],
  input_observations: [
    {
      field: "overnight_futures_change_pct",
      source: "yahoo_chart_1m",
      ticker: "NQ=F",
      kind: "intraday_bar",
      observed_at: "2026-11-25T09:19:00Z",
      session_date: "2026-11-25",
      reference_observed_at: "2026-11-24T20:59:00Z",
    },
    {
      field: "vix_level",
      source: "yahoo_chart_1d",
      ticker: "^VIX",
      kind: "daily_close",
      observed_at: null,
      session_date: "2026-11-24",
      reference_observed_at: null,
    },
  ],
} as unknown as ForecastSnapshot;

describe("which run the Forecast tab shows, and how often it asks", () => {
  it("shows the run going, else the newest", () => {
    expect(shownRun([run("done", "b"), run("running", "a")])?.id).toBe("a");
    expect(shownRun([run("refused", "b"), run("done", "a")])?.id).toBe("b");
    expect(shownRun([])).toBeNull();
  });

  it("asks quickly only while a run is going", () => {
    expect(pollEvery([run("queued", "a")])).toBe(POLL_RUNNING_MS);
    expect(pollEvery([run("done", "a")])).toBe(POLL_IDLE_MS);
    expect(pollEvery(undefined)).toBe(POLL_IDLE_MS);
  });
});

describe("the report's rows", () => {
  it("lists the horizons in order, with what the bins hold", () => {
    const rows = horizonRows(report);
    expect(rows.map((r) => r.days)).toEqual([1, 5, 21, 63, 252]);
    expect(rows[0]).toMatchObject({ median: 0.17, p05: -6.6, p95: 6.4, es5: -8.4 });
    expect(rows[0]?.binCoverage).toBeCloseTo(0.88);
  });

  it("formats a signed percentage, and nothing as a dash", () => {
    expect(pct(1.234)).toBe("+1.23%");
    expect(pct(-3.09)).toBe("-3.09%");
    expect(pct(null)).toBe("—");
  });
});

describe("the snapshot's inputs", () => {
  it("lead with the overnight move, named for its future, with where it was read", () => {
    const rows = inputRows(snapshot);
    expect(rows[0]).toMatchObject({
      field: "overnight_futures_change_pct",
      label: "NQ=F since the close",
      value: "-3.09%",
      missing: false,
    });
    expect(rows[0]?.observed).toMatch(/^Yahoo 1-min bar NQ=F at 04:19 ET$/);
  });

  it("marks an input asked for and not read, and hides one nobody asked for", () => {
    const rows = inputRows(snapshot);
    expect(rows.find((r) => r.field === "pre_market_change_pct")).toMatchObject({ missing: true, value: "—" });
    expect(rows.find((r) => r.field === "rvx_level")).toBeUndefined();
  });

  it("names a daily close by its session", () => {
    expect(observedText(snapshot.input_observations[1])).toBe("Yahoo daily close ^VIX, 2026-11-24");
    expect(observedText(undefined)).toBe("");
  });
});

describe("handing the report to the Live page", () => {
  function memory(): Storage {
    const items = new Map<string, string>();
    return {
      get length() {
        return items.size;
      },
      clear: () => items.clear(),
      getItem: (key) => items.get(key) ?? null,
      key: (index) => [...items.keys()][index] ?? null,
      removeItem: (key) => void items.delete(key),
      setItem: (key, value) => void items.set(key, value),
    };
  }

  it("is taken once", () => {
    const storage = memory();
    expect(handOffReport(report, storage)).toBe(true);
    expect(JSON.parse(takeHandedOffReport(storage) ?? "{}").symbol).toBe("TQQQ");
    expect(takeHandedOffReport(storage)).toBeNull();
  });

  it("fails quietly where storage refuses", () => {
    const refusing = {
      ...memory(),
      setItem: () => {
        throw new Error("denied");
      },
      getItem: () => {
        throw new Error("denied");
      },
    } as Storage;
    expect(handOffReport(report, refusing)).toBe(false);
    expect(takeHandedOffReport(refusing)).toBeNull();
  });

  it("names the download by fund and session", () => {
    expect(reportFileName(report)).toBe("tqqq_2026-11-25_forecast.json");
  });
});

const cpi: ScheduledEvent = {
  kind: "cpi",
  event: "CPI inflation report (November 2026)",
  impact: "high",
  session: "2026-12-10",
  time_utc: "2026-12-10T13:30:00Z",
  time_et: "08:30",
  source: "BLS release schedule (engine/data/macro_calendar.py)",
  detail: "before the open: the move lands in the opening print",
};

const reaction: ScheduledEvent = {
  kind: "earnings",
  event: "Megacap earnings reaction: NVDA",
  impact: "high",
  session: "2026-12-10",
  time_utc: null,
  time_et: null,
  source: "SEC EDGAR 8-K filings",
  detail: "NVDA reported after the previous close; the move lands at the open",
};

const factor: EventFactor = {
  window_sessions: 1260,
  classes: {
    fomc: { sessions: 40, raw_ratio: 1.21, ratio: 1.12 },
    earnings: { sessions: 130, raw_ratio: 1.18, ratio: 1.14 },
    none: { sessions: 1090, raw_ratio: 0.97, ratio: 0.97 },
    not_fomc: { sessions: 1220, raw_ratio: 0.99, ratio: 0.99 },
  },
  target_label: "earnings",
  target_multiplier: 1.14,
  fomc_sessions_ahead: [],
  unknown_from: null,
};

describe("the day's inputs", () => {
  it("lists the calendar's events with their Eastern time, an earnings move at the open", () => {
    const rows = scheduledRows([cpi, reaction]);
    expect(rows.map((r) => r.when)).toEqual(["08:30 ET", "at the open"]);
    expect(rows[1]).toMatchObject({ kind: "earnings", impact: "high", detail: reaction.detail });
  });

  it("prefers the generator's calendar, even an empty one, to the report's catalysts", () => {
    const withCatalyst = {
      ...report,
      execution_signals: {
        next_day_catalysts: [{ event: "FOMC rate decision", impact: "high", time_utc: "19:00" }],
      },
    } as unknown as GeneratedReport;
    expect(reportEvents(withCatalyst, { scheduled_events: [cpi] })).toMatchObject({
      from: "calendar",
      rows: [{ event: cpi.event }],
    });
    expect(reportEvents(withCatalyst, { scheduled_events: [] }).rows).toEqual([]);
    expect(reportEvents(withCatalyst, null)).toMatchObject({
      from: "report",
      rows: [{ kind: "fomc", when: "19:00 UTC" }],
    });
  });

  it("shows a pasted report's ISO catalyst time in Eastern", () => {
    const [row] = catalystRows([
      { event: "CPI release", impact: "high", time_utc: "2026-12-10T13:30:00Z" },
    ]);
    expect(row).toMatchObject({ kind: "cpi", when: "08:30 ET" });
    expect(catalystRows([{ event: "Something", impact: "low" }])[0]?.when).toBe("");
  });

  it("guesses a worded catalyst's kind", () => {
    expect(catalystKind("FOMC statement")).toBe("fomc");
    expect(catalystKind("NVDA earnings")).toBe("earnings");
    expect(catalystKind("Nonfarm payrolls")).toBe("jobs");
    expect(catalystKind("PPI release")).toBe("cpi");
    expect(catalystKind("Treasury auction")).toBe("other");
  });

  it("never calls a day quiet when its earnings are not known yet", () => {
    expect(eventSummary([], ["earnings"])).toBe(
      "no FOMC decision or CPI, jobs, PPI or PCE release; megacap earnings not known yet",
    );
    expect(eventSummary([cpi], ["earnings"])).toBe(
      "CPI inflation report (November 2026) 08:30 ET · megacap earnings not known yet",
    );
    expect(eventSummary([], ["earnings", "fomc", "macro"])).toBe(
      "megacap earnings, FOMC, CPI, jobs, PPI and PCE not known yet",
    );
    expect(unknownText([])).toBe("");
  });

  it("summarises a coming session in one line", () => {
    expect(eventSummary([])).toBe("nothing scheduled");
    expect(eventSummary([cpi, reaction])).toBe(
      "CPI inflation report (November 2026) 08:30 ET · Megacap earnings reaction: NVDA at the open",
    );
  });

  it("says what the FOMC / earnings factor made of the session", () => {
    expect(eventFactorText(factor)).toBe(
      "A megacap earnings reaction session: the session's range is ×1.14 the usual; from 130 such sessions in the last 1,260.",
    );
    expect(
      eventFactorText({ ...factor, target_label: "not_fomc", target_multiplier: 0.99 }),
    ).toMatch(/not known yet: the session's range is ×0.99 the usual; it keeps the usual mix/);
    expect(eventFactorText({ ...factor, target_label: null })).toMatch(/not scaled/);
    expect(eventFactorText(null)).toMatch(/left the FOMC \/ earnings factor out/);
    expect(eventFactorText(undefined)).toBeNull();
  });

  it("shows the measured effect before shrinking", () => {
    expect(measuredText(factor)).toBe(
      "Measured on this fund's last 1,260 sessions, each day's move against the usual: earnings reaction sessions ×1.18 (130), FOMC days ×1.21 (40), quiet days ×0.97 (1,090).",
    );
    expect(measuredText(null)).toBeNull();
  });

  it("leads the market readings with the overnight move, and skips what was not read", () => {
    const digest = inputDigest(snapshot);
    expect(digest.map((r) => r.field)).toEqual(["overnight_futures_change_pct", "vix_level"]);
    expect(inputDigest(null)).toEqual([]);
  });
});
