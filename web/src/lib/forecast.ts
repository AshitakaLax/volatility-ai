/**
 * The Forecast tab's pure parts: which run to show, how often to ask, and
 * the rows the page renders from a generated report and its snapshot.
 *
 * Signs are not colours here: a negative forecast is not something wrong
 * (web/CLAUDE.md, "Red means something is wrong"); an audit error is.
 */
import type {
  EventClass,
  EventFactor,
  ForecastRun,
  ForecastSnapshot,
  GeneratedReport,
  HorizonKey,
  InputObservation,
  ScheduledEvent,
} from "@/types/forecast";
import { HORIZON_KEYS } from "@/types/forecast";

/** While a run is going, the page asks every 2 s; otherwise every 30 s. */
export const POLL_RUNNING_MS = 2_000;
export const POLL_IDLE_MS = 30_000;

export function activeRun(runs: readonly ForecastRun[]): ForecastRun | null {
  return runs.find((run) => run.state === "queued" || run.state === "running") ?? null;
}

export function pollEvery(runs: readonly ForecastRun[] | undefined): number {
  return runs && activeRun(runs) ? POLL_RUNNING_MS : POLL_IDLE_MS;
}

/** The run the page shows: the one going, else the newest. */
export function shownRun(runs: readonly ForecastRun[]): ForecastRun | null {
  return activeRun(runs) ?? runs[0] ?? null;
}

export function pct(value: number | null | undefined, digits = 2, signed = true): string {
  if (value === null || value === undefined || !Number.isFinite(value)) return "—";
  const text = value.toFixed(digits);
  return `${signed && value > 0 ? "+" : ""}${text}%`;
}

export function level(value: number | null | undefined, digits = 2): string {
  if (value === null || value === undefined || !Number.isFinite(value)) return "—";
  return value.toFixed(digits);
}

export interface HorizonRow {
  key: HorizonKey;
  label: string;
  days: number;
  median: number;
  p05: number;
  p95: number;
  probPositive: number;
  es5: number;
  /** Share of the probability inside the bins; below 0.9 the audit warns. */
  binCoverage: number;
}

export function horizonRows(report: GeneratedReport): HorizonRow[] {
  return HORIZON_KEYS.filter((key) => report.horizons[key]).map((key) => {
    const horizon = report.horizons[key];
    const summary = horizon.summary;
    return {
      key,
      label: horizon.label,
      days: horizon.trading_days,
      median: summary.median_pct,
      p05: summary.quantiles_pct.p05,
      p95: summary.quantiles_pct.p95,
      probPositive: summary.prob_positive,
      es5: summary.expected_shortfall_5pct,
      binCoverage: 1 - horizon.underflow_prob - horizon.overflow_prob,
    };
  });
}

const SOURCE_LABEL: Record<string, string> = {
  yahoo_chart_1d: "Yahoo daily close",
  yahoo_chart_1m: "Yahoo 1-min bar",
  cboe_daily_csv: "Cboe daily close",
};

/** "Yahoo 1-min bar NQ=F at 04:19 ET" or "Cboe daily close VIX9D, 2026-11-23". */
export function observedText(observation: InputObservation | undefined): string {
  if (!observation) return "";
  const source = SOURCE_LABEL[observation.source] ?? observation.source;
  if (observation.kind === "intraday_bar" && observation.observed_at) {
    const at = new Date(observation.observed_at).toLocaleTimeString("en-US", {
      timeZone: "America/New_York",
      hour: "2-digit",
      minute: "2-digit",
      hour12: false,
    });
    return `${source} ${observation.ticker} at ${at} ET`;
  }
  return `${source} ${observation.ticker}, ${observation.session_date}`;
}

export interface InputRow {
  field: keyof ForecastSnapshot;
  label: string;
  value: string;
  observed: string;
  /** Asked for, and not read. */
  missing: boolean;
}

type Format = "pct" | "level";

const formatted = (value: number | null, format: Format) =>
  format === "pct" ? pct(value) : level(value);

/** The inputs the page lists, in the order a 4:20am reader wants them:
 * what has already moved overnight first, then the volatility family, then
 * the prior close's context. */
const INPUTS: [keyof ForecastSnapshot, string, Format][] = [
  ["overnight_futures_change_pct", "Index futures since the close", "pct"],
  ["pre_market_change_pct", "Pre-market vs. prior close", "pct"],
  ["premarket_window_change_pct", "Opening pre-market window", "pct"],
  ["vix_overnight_level", "VIX overnight", "level"],
  ["vix_level", "VIX (prior close)", "level"],
  ["vix9d_level", "VIX9D (prior close)", "level"],
  ["vix3m_level", "VIX3M (prior close)", "level"],
  ["vxn_level", "VXN (prior close)", "level"],
  ["rvx_level", "RVX (prior close)", "level"],
  ["iv_rank_pct", "IV rank (252 sessions)", "level"],
  ["symbol_iv_pct", "Implied vol, leverage-scaled", "level"],
  ["realized_vol_20d_pct", "Realised vol, 20 sessions", "level"],
  ["futures_daily_change_pct", "Index futures, last session", "pct"],
  ["prev_close", "Prior close", "level"],
  ["us_10y_yield_pct", "10-year yield", "level"],
  ["dxy_level", "Dollar index", "level"],
  ["wti_crude_usd", "WTI crude", "level"],
];

export function inputRows(snapshot: ForecastSnapshot): InputRow[] {
  const observed = new Map(snapshot.input_observations.map((o) => [o.field, o]));
  const missing = new Set(snapshot.missing_inputs);
  return INPUTS.flatMap(([field, label, format]) => {
    const raw = snapshot[field];
    const value = typeof raw === "number" ? raw : null;
    // RVX belongs to the Russell funds alone; an absent field nobody asked
    // for is not a missing input.
    if (value === null && !missing.has(String(field))) return [];
    return [
      {
        field,
        label:
          field === "overnight_futures_change_pct"
            ? `${snapshot.overnight_futures_symbol} since the close`
            : label,
        value: formatted(value, format),
        observed: observedText(observed.get(String(field))),
        missing: value === null,
      },
    ];
  });
}

// ------------------------------------------------------------------
// The day's inputs: what is scheduled for the session (FOMC, a megacap
// earnings reaction, CPI, jobs, PPI, PCE -- research/forecast_generator/
// events.py), what the FOMC / earnings factor made of it, and the few
// market readings a morning reader looks at first.

export interface EventRow {
  key: string;
  kind: string;
  event: string;
  impact: string;
  /** "08:30 ET", "at the open", or "" when the report gave no time. */
  when: string;
  detail: string | null;
}

const KIND_LABEL: Record<string, string> = {
  fomc: "Fed",
  earnings: "Earnings",
  cpi: "Inflation",
  ppi: "Inflation",
  pce: "Inflation",
  jobs: "Jobs",
};

export function kindLabel(kind: string): string {
  return KIND_LABEL[kind] ?? "Event";
}

export function scheduledRows(events: readonly ScheduledEvent[]): EventRow[] {
  return events.map((event, index) => ({
    key: `${event.kind}-${event.session}-${index}`,
    kind: event.kind,
    event: event.event,
    impact: event.impact,
    when: event.time_et ? `${event.time_et} ET` : event.kind === "earnings" ? "at the open" : "",
    detail: event.detail,
  }));
}

function easternClock(iso: string): string | null {
  const at = new Date(iso);
  if (Number.isNaN(at.getTime())) return null;
  return at.toLocaleTimeString("en-US", {
    timeZone: "America/New_York",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  });
}

/** What kind a catalyst named in words is (a report made elsewhere has no kind). */
export function catalystKind(event: string): string {
  if (/\bFOMC\b|\bFed\b|rate decision/i.test(event)) return "fomc";
  if (/earning/i.test(event)) return "earnings";
  if (/payroll|employment|jobs/i.test(event)) return "jobs";
  if (/\bCPI\b|\bPPI\b|\bPCE\b|inflation|price index/i.test(event)) return "cpi";
  return "other";
}

/** A report's own next_day_catalysts as rows: its time is an ISO stamp or
 * HH:MM in UTC (engine/core/risk_report.py), shown in Eastern when it can be. */
export function catalystRows(
  catalysts: GeneratedReport["execution_signals"]["next_day_catalysts"],
): EventRow[] {
  return catalysts.map((catalyst, index) => {
    const time = catalyst.time_utc ?? "";
    let when = "";
    if (/^\d{2}:\d{2}$/.test(time)) when = `${time} UTC`;
    else if (time) when = easternClock(time) ? `${easternClock(time)} ET` : time;
    return {
      key: `catalyst-${index}`,
      kind: catalystKind(catalyst.event),
      event: catalyst.event,
      impact: catalyst.impact,
      when,
      detail: null,
    };
  });
}

/** The day's events a report carries: the generator's calendar when its
 * snapshot kept one (generator v2 on), else the report's catalysts -- an
 * LLM's report, a pasted file, or one kept before the calendar. */
export function reportEvents(
  report: GeneratedReport,
  snapshot: Partial<ForecastSnapshot> | null | undefined,
): { rows: EventRow[]; from: "calendar" | "report" } {
  if (Array.isArray(snapshot?.scheduled_events)) {
    return { rows: scheduledRows(snapshot.scheduled_events), from: "calendar" };
  }
  return { rows: catalystRows(report.execution_signals?.next_day_catalysts ?? []), from: "report" };
}

const UNKNOWN_TEXT: Record<string, string> = {
  earnings: "megacap earnings",
  fomc: "FOMC",
  macro: "CPI, jobs, PPI and PCE",
};

/** What a calendar cannot speak for, in words: "megacap earnings not known
 * yet". Empty when every calendar covers the session. */
export function unknownText(unknown: readonly string[] | undefined): string {
  const named = (unknown ?? []).map((kind) => UNKNOWN_TEXT[kind] ?? kind);
  return named.length ? `${named.join(", ")} not known yet` : "";
}

/** "CPI inflation report (November 2026) 08:30 ET · FOMC … 14:00 ET". A day
 * with nothing listed reads "nothing scheduled" only when every calendar
 * covers it; otherwise it says what is not known (a later session's
 * earnings, almost always: EDGAR names one only the evening before). */
export function eventSummary(
  events: readonly ScheduledEvent[],
  unknown?: readonly string[],
): string {
  const gap = unknownText(unknown);
  if (!events.length) {
    if (!gap) return "nothing scheduled";
    const covered = (["fomc", "macro"] as const).filter((kind) => !unknown?.includes(kind));
    const none = covered.length
      ? `no ${covered.map((kind) => (kind === "fomc" ? "FOMC decision" : "CPI, jobs, PPI or PCE release")).join(" or ")}; `
      : "";
    return `${none}${gap}`;
  }
  const listed = scheduledRows(events)
    .map((row) => (row.when ? `${row.event} ${row.when}` : row.event))
    .join(" · ");
  return gap ? `${listed} · ${gap}` : listed;
}

const CLASS_TEXT: Record<EventClass, string> = {
  fomc: "An FOMC decision session",
  earnings: "A megacap earnings reaction session",
  none: "No FOMC decision or megacap earnings reaction",
  not_fomc: "No FOMC decision, and whether a megacap reported is not known yet",
};

const times = (value: number) => `×${value.toFixed(2)}`;

/** What the FOMC / earnings factor made of the report's own session; null
 * for a report made before it (nothing to say). */
export function eventFactorText(factor: EventFactor | null | undefined): string | null {
  if (factor === undefined) return null;
  if (factor === null) return "This run left the FOMC / earnings factor out.";
  const label = factor.target_label;
  if (!label) return "Past the FOMC calendar's end: the session's range is not scaled.";
  const scale = factor.classes[label];
  const sample =
    label === "not_fomc"
      ? "it keeps the usual mix of earnings and quiet days"
      : `from ${scale.sessions.toLocaleString("en-US")} such sessions in the last ${factor.window_sessions.toLocaleString("en-US")}`;
  return `${CLASS_TEXT[label]}: the session's range is ${times(factor.target_multiplier)} the usual; ${sample}.`;
}

/** How each class has moved this fund, as measured on the run's history:
 * the evidence behind the factor, raw (before shrinking toward ×1). */
export function measuredText(factor: EventFactor | null | undefined): string | null {
  if (!factor) return null;
  const part = (label: EventClass, name: string) => {
    const scale = factor.classes[label];
    return scale?.raw_ratio != null
      ? `${name} ${times(scale.raw_ratio)} (${scale.sessions.toLocaleString("en-US")})`
      : null;
  };
  const parts = [
    part("earnings", "earnings reaction sessions"),
    part("fomc", "FOMC days"),
    part("none", "quiet days"),
  ].filter(Boolean);
  if (!parts.length) return null;
  return `Measured on this fund's last ${factor.window_sessions.toLocaleString("en-US")} sessions, each day's move against the usual: ${parts.join(", ")}.`;
}

/** The few market readings the day's summary leads with, in this order. */
const DIGEST: (keyof ForecastSnapshot)[] = [
  "overnight_futures_change_pct",
  "pre_market_change_pct",
  "vxn_level",
  "vix_level",
  "us_10y_yield_pct",
];

export function inputDigest(snapshot: ForecastSnapshot | null | undefined): InputRow[] {
  if (!snapshot) return [];
  const rows = inputRows({
    ...snapshot,
    input_observations: snapshot.input_observations ?? [],
    missing_inputs: snapshot.missing_inputs ?? [],
  });
  return DIGEST.flatMap((field) => {
    const row = rows.find((r) => r.field === field);
    return row && !row.missing ? [row] : [];
  });
}

/** "4:20 AM" style, Eastern, for the as-of line. */
export function easternTime(iso: string): string {
  return new Date(iso).toLocaleString("en-US", {
    timeZone: "America/New_York",
    month: "short",
    day: "numeric",
    hour: "numeric",
    minute: "2-digit",
  });
}

// ------------------------------------------------------------------
// The hand-off to the Live page's RiskReportPanel: the tab leaves the
// report in this browser tab's sessionStorage, the panel takes it once.
// Session storage can be missing or refuse (a private window, a blocked
// site), so every access is guarded; the hand-off is a convenience, and
// the report can always be downloaded and pasted instead.

const HANDOFF_KEY = "vai.forecast.handoff";

export function handOffReport(report: GeneratedReport, storage?: Storage): boolean {
  try {
    (storage ?? window.sessionStorage).setItem(HANDOFF_KEY, JSON.stringify(report, null, 2));
    return true;
  } catch {
    return false;
  }
}

export function takeHandedOffReport(storage?: Storage): string | null {
  try {
    const store = storage ?? window.sessionStorage;
    const text = store.getItem(HANDOFF_KEY);
    store.removeItem(HANDOFF_KEY);
    return text;
  } catch {
    return null;
  }
}

export function reportFileName(report: GeneratedReport): string {
  return `${report.symbol.toLowerCase()}_${report.target_session}_forecast.json`;
}
