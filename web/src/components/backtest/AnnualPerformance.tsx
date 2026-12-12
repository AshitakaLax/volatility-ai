import { useMemo, useState } from "react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/primitives";
import { useElementWidth } from "@/hooks/useElementWidth";
import { annualRows, type YearRow } from "@/lib/annual";
import { cn, pct, usd } from "@/lib/utils";
import type { Fund } from "@/types/backtest";

/**
 * The configuration on screen, year by year, beside buying the fund and
 * never selling: what each calendar year returned and what the balance
 * stood at when it closed.
 *
 * Read from the daily equity curve the report carries and the fund's
 * year-end closes (Fund.hold; lib/annual.ts, the engine's own
 * annual_returns arithmetic), so it is the run's top pick, or a re-run
 * configuration once its detail is in -- the fund result the chart and
 * trade log below use.
 *
 * TWO CHARTS, NOT TWO AXES. A return is a percent and a balance is dollars,
 * so each gets its own chart on one shared year axis, and hovering a year
 * marks it in both. The balance chart goes logarithmic when the balances
 * span more than 20x -- a 3x fund held through 2000-02 falls ~99.98%, and on
 * a linear axis the strategy's line would be a flat stroke along the top.
 *
 * Strategy is the one categorical hue (--series-1), buy and hold the gray
 * reference beside it: the pairing index.css validated for both themes.
 */

interface Props {
  ticker: string | null;
  fund: Fund;
}

const PAD = { top: 14, right: 16, bottom: 24, left: 60 };
const RETURNS_HEIGHT = 220;
const BALANCE_HEIGHT = 240;
/** Room for the lines' direct labels past the last year; none on a phone,
 * where the legend above names the lines instead. */
function labelRoom(width: number): number {
  return width < 520 ? 0 : 84;
}

export function AnnualPerformance({ ticker, fund }: Props) {
  const rows = useMemo(
    () => annualRows(fund.equity.dates, fund.equity.equity, fund.hold),
    [fund.equity, fund.hold],
  );
  const hasHold = rows.some((row) => row.holdReturnPct !== undefined);
  const [hover, setHover] = useState<number | null>(null);
  const [ref, width] = useElementWidth();

  if (rows.length === 0) return null;
  const partial = rows.some((row) => row.partial);
  const beat = hasHold
    ? rows.filter((r) => r.holdReturnPct !== undefined && r.returnPct > r.holdReturnPct).length
    : 0;
  const compared = rows.filter((r) => r.holdReturnPct !== undefined).length;

  return (
    <Card>
      <CardHeader>
        <CardTitle>Year by year{ticker ? ` — ${ticker}` : ""}</CardTitle>
        <p className="text-xs text-muted-foreground">
          Each calendar year&apos;s return and the balance at its close, measured from the
          previous year&apos;s close
          {hasHold
            ? `, beside buying ${ticker ?? "the fund"} at the first bar and never selling. The strategy beat holding in ${beat} of ${compared} years.`
            : ". This report predates buy and hold by year; re-run it to see the comparison."}
          {partial ? " Part years are marked *." : ""}
        </p>
      </CardHeader>
      <CardContent className="space-y-5">
        <Legend hasHold={hasHold} />
        <div ref={ref} className="min-w-0 space-y-5" onMouseLeave={() => setHover(null)}>
          {width > 0 ? (
            <>
              <ReturnBars
                rows={rows}
                width={width}
                hasHold={hasHold}
                hover={hover}
                onHover={setHover}
              />
              <BalanceLines
                rows={rows}
                width={width}
                hasHold={hasHold}
                hover={hover}
                onHover={setHover}
              />
            </>
          ) : null}
        </div>
        <YearTable rows={rows} hasHold={hasHold} hover={hover} onHover={setHover} />
      </CardContent>
    </Card>
  );
}

/* ------------------------------------------------------------------ */
/* Shared geometry                                                     */
/* ------------------------------------------------------------------ */

interface ChartProps {
  rows: YearRow[];
  width: number;
  hasHold: boolean;
  hover: number | null;
  onHover: (index: number | null) => void;
}

/** One band per year across the plot; both charts use it, so they line up. */
function yearBands(count: number, width: number) {
  const left = PAD.left;
  const right = width - PAD.right - labelRoom(width);
  const band = Math.max(1, (right - left) / count);
  return { left, right, band, center: (i: number) => left + band * (i + 0.5) };
}

/** Every k-th year labelled, so labels stay ~44px apart. */
function labelEvery(band: number): number {
  return Math.max(1, Math.ceil(44 / band));
}

function niceStep(span: number, count: number): number {
  const raw = span / Math.max(1, count);
  const magnitude = 10 ** Math.floor(Math.log10(raw));
  const unit = raw / magnitude;
  return (unit <= 1 ? 1 : unit <= 2 ? 2 : unit <= 5 ? 5 : 10) * magnitude;
}

function linearTicks(lo: number, hi: number, count: number): number[] {
  const step = niceStep(hi - lo || 1, count);
  const ticks: number[] = [];
  for (let v = Math.ceil(lo / step) * step; v <= hi + step * 1e-9; v += step) {
    ticks.push(Number(v.toPrecision(12)));
  }
  return ticks;
}

function compactUsd(value: number): string {
  const abs = Math.abs(value);
  if (abs >= 1e9) return `$${Number((value / 1e9).toPrecision(3))}B`;
  if (abs >= 1e6) return `$${Number((value / 1e6).toPrecision(3))}M`;
  if (abs >= 1e3) return `$${Number((value / 1e3).toPrecision(3))}k`;
  return `$${Number(value.toPrecision(3))}`;
}

function YearAxis({ rows, width, height }: { rows: YearRow[]; width: number; height: number }) {
  const { center, band } = yearBands(rows.length, width);
  const every = labelEvery(band);
  return (
    <>
      {rows.map((row, i) =>
        // The last year always, and a regular one only if it keeps clear of it.
        i === rows.length - 1 || (i % every === 0 && rows.length - 1 - i >= every) ? (
          <text
            key={row.year}
            x={center(i)}
            y={height - 6}
            textAnchor="middle"
            className="fill-muted-foreground text-[11px]"
          >
            {row.year}
            {row.partial ? "*" : ""}
          </text>
        ) : null,
      )}
    </>
  );
}

function HitTargets({ rows, width, height, onHover }: ChartProps & { height: number }) {
  const { left, band } = yearBands(rows.length, width);
  return (
    <>
      {rows.map((row, i) => (
        <rect
          key={`hit-${row.year}`}
          x={left + band * i}
          y={PAD.top}
          width={band}
          height={height - PAD.top - PAD.bottom}
          fill="transparent"
          onMouseEnter={() => onHover(i)}
        />
      ))}
    </>
  );
}

function Tooltip({
  row,
  x,
  width,
  hasHold,
}: {
  row: YearRow;
  x: number;
  width: number;
  hasHold: boolean;
}) {
  const boxWidth = 200;
  const left = x + 12 + boxWidth > width ? x - 12 - boxWidth : x + 12;
  return (
    <div
      className="tnum pointer-events-none absolute top-1 z-10 space-y-1 rounded-md border border-border bg-card px-2.5 py-2 text-xs shadow-md"
      style={{ left: Math.max(0, left), width: boxWidth }}
    >
      <p className="font-medium text-foreground">
        {row.year}
        {row.partial ? ` (${row.firstDate} to ${row.lastDate})` : ""}
      </p>
      <p className="flex items-center justify-between gap-2 text-foreground">
        <span className="flex items-center gap-1.5">
          <span className="size-2 rounded-sm bg-series-1" />
          Strategy
        </span>
        <span>
          {pct(row.returnPct, 2, true)} · {usd(row.endBalance, 0)}
        </span>
      </p>
      {hasHold && row.holdReturnPct !== undefined ? (
        <p className="flex items-center justify-between gap-2 text-foreground">
          <span className="flex items-center gap-1.5">
            <span className="size-2 rounded-sm bg-muted-foreground" />
            Buy and hold
          </span>
          <span>
            {pct(row.holdReturnPct, 2, true)} · {usd(row.holdBalance, 0)}
          </span>
        </p>
      ) : null}
    </div>
  );
}

/* ------------------------------------------------------------------ */
/* Return per year: grouped bars                                       */
/* ------------------------------------------------------------------ */

/** A bar from the baseline with its far end rounded (4px, less on a thin bar). */
function barPath(x: number, w: number, base: number, end: number): string {
  const h = Math.abs(end - base);
  const r = Math.min(4, w / 2, h);
  if (h < 0.5) return `M${x},${base}h${w}`;
  const dir = end < base ? 1 : -1; // up the screen is negative y
  const tip = end;
  return [
    `M${x},${base}`,
    `V${tip + dir * r}`,
    `Q${x},${tip} ${x + r},${tip}`,
    `H${x + w - r}`,
    `Q${x + w},${tip} ${x + w},${tip + dir * r}`,
    `V${base}`,
    "Z",
  ].join(" ");
}

function ReturnBars(props: ChartProps) {
  const { rows, width, hasHold, hover } = props;
  const height = RETURNS_HEIGHT;
  const values = rows.flatMap((r) =>
    hasHold && r.holdReturnPct !== undefined ? [r.returnPct, r.holdReturnPct] : [r.returnPct],
  );
  const ticks = linearTicks(Math.min(0, ...values), Math.max(0, ...values), 5);
  const lo = Math.min(ticks[0] ?? 0, ...values);
  const hi = Math.max(ticks[ticks.length - 1] ?? 0, ...values);
  const plotTop = PAD.top;
  const plotBottom = height - PAD.bottom;
  const y = (v: number) => plotBottom - ((v - lo) / (hi - lo || 1)) * (plotBottom - plotTop);
  const { left, right, band, center } = yearBands(rows.length, width);
  // Two bars per year with a 2px surface gap between them; the group
  // keeps ~25% of its band as space either side.
  const groupWidth = band * 0.75;
  const barCount = hasHold ? 2 : 1;
  const barWidth = Math.max(1, (groupWidth - (barCount - 1) * 2) / barCount);
  const shown = hover !== null ? rows[hover] : undefined;

  return (
    <div className="relative">
      <p className="mb-1 text-xs font-medium text-muted-foreground">Return each year</p>
      <svg
        width={width}
        height={height}
        viewBox={`0 0 ${width} ${height}`}
        className="tnum block max-w-full"
        role="img"
        aria-label="Return each calendar year, strategy beside buy and hold; the table below holds every value"
      >
        {ticks.map((t) => (
          <g key={t}>
            <line
              x1={left}
              x2={right}
              y1={y(t)}
              y2={y(t)}
              className="stroke-border"
              strokeWidth={1}
            />
            <text
              x={left - 8}
              y={y(t) + 4}
              textAnchor="end"
              className="fill-muted-foreground text-[11px]"
            >
              {`${Number(t.toFixed(1))}%`}
            </text>
          </g>
        ))}
        {shown && hover !== null ? (
          <rect
            x={left + band * hover}
            y={plotTop}
            width={band}
            height={plotBottom - plotTop}
            className="fill-foreground/5"
          />
        ) : null}
        {rows.map((row, i) => {
          const start = center(i) - groupWidth / 2;
          const faded = hover !== null && hover !== i;
          return (
            <g key={row.year} opacity={faded ? 0.55 : 1}>
              <path
                d={barPath(start, barWidth, y(0), y(row.returnPct))}
                className="fill-series-1"
              />
              {hasHold && row.holdReturnPct !== undefined ? (
                <path
                  d={barPath(start + barWidth + 2, barWidth, y(0), y(row.holdReturnPct))}
                  className="fill-muted-foreground"
                />
              ) : null}
            </g>
          );
        })}
        <line
          x1={left}
          x2={right}
          y1={y(0)}
          y2={y(0)}
          className="stroke-muted-foreground/70"
          strokeWidth={1}
        />
        <YearAxis rows={rows} width={width} height={height} />
        <HitTargets {...props} height={height} />
      </svg>
      {shown && hover !== null ? (
        <Tooltip row={shown} x={center(hover)} width={width} hasHold={hasHold} />
      ) : null}
    </div>
  );
}

/* ------------------------------------------------------------------ */
/* Balance at year end: two lines                                      */
/* ------------------------------------------------------------------ */

function logTicks(lo: number, hi: number): number[] {
  const ticks: number[] = [];
  for (let p = Math.floor(Math.log10(lo)); p <= Math.ceil(Math.log10(hi)); p++) {
    for (const m of [1, 2, 5]) {
      const v = m * 10 ** p;
      if (v >= lo && v <= hi) ticks.push(v);
    }
  }
  // Too many on a wide span: keep the powers of ten alone.
  return ticks.length > 7 ? ticks.filter((v) => Math.log10(v) % 1 === 0) : ticks;
}

function BalanceLines(props: ChartProps) {
  const { rows, width, hasHold, hover } = props;
  const height = BALANCE_HEIGHT;
  const first = rows[0] as YearRow;
  const points = (pick: (r: YearRow) => number | undefined) => [
    first.startBalance,
    ...rows.map(pick),
  ];
  const strategy = points((r) => r.endBalance);
  const hold = hasHold ? points((r) => r.holdBalance) : [];
  const values = [...strategy, ...hold].filter(
    (v): v is number => v !== undefined && Number.isFinite(v) && v > 0,
  );
  const min = Math.min(...values);
  const max = Math.max(...values);
  const log = max / min > 20;
  const ticks = log ? logTicks(min, max) : linearTicks(Math.min(0, min), max, 5);
  const lo = log ? min / 1.15 : Math.min(ticks[0] ?? 0, min);
  const hi = log ? max * 1.15 : Math.max(ticks[ticks.length - 1] ?? max, max);
  const plotTop = PAD.top;
  const plotBottom = height - PAD.bottom;
  const scale = (v: number) => (log ? Math.log10(v) : v);
  const y = (v: number) =>
    plotBottom - ((scale(v) - scale(lo)) / (scale(hi) - scale(lo) || 1)) * (plotBottom - plotTop);
  const { left, right, center } = yearBands(rows.length, width);
  // The opening balance sits at the first band's left edge, each year's
  // close at its band's centre -- the same x the year's bars use above.
  const x = (k: number) => (k === 0 ? left : center(k - 1));
  const path = (series: (number | undefined)[]) =>
    series
      .map((v, k) =>
        v !== undefined && v > 0 ? `${k === 0 ? "M" : "L"}${x(k)},${y(v)}` : "",
      )
      .filter(Boolean)
      .join(" ");
  const lastStrategy = strategy[strategy.length - 1] ?? first.startBalance;
  const lastHold = hold[hold.length - 1];
  // Direct labels at the right end, nudged apart when the lines finish close.
  let labelStrategy = y(lastStrategy);
  let labelHold = lastHold !== undefined && lastHold > 0 ? y(lastHold) : null;
  if (labelHold !== null && Math.abs(labelHold - labelStrategy) < 14) {
    const mid = (labelHold + labelStrategy) / 2;
    const up = labelStrategy <= labelHold;
    labelStrategy = mid + (up ? -7 : 7);
    labelHold = mid + (up ? 7 : -7);
  }
  const shown = hover !== null ? rows[hover] : undefined;

  return (
    <div className="relative">
      <p className="mb-1 text-xs font-medium text-muted-foreground">
        Balance at year end{log ? " (log scale)" : ""}
      </p>
      <svg
        width={width}
        height={height}
        viewBox={`0 0 ${width} ${height}`}
        className="tnum block max-w-full"
        role="img"
        aria-label="Balance at each year end, strategy beside buy and hold; the table below holds every value"
      >
        {ticks.map((t) => (
          <g key={t}>
            <line
              x1={left}
              x2={right}
              y1={y(t)}
              y2={y(t)}
              className="stroke-border"
              strokeWidth={1}
            />
            <text
              x={left - 8}
              y={y(t) + 4}
              textAnchor="end"
              className="fill-muted-foreground text-[11px]"
            >
              {compactUsd(t)}
            </text>
          </g>
        ))}
        {shown && hover !== null ? (
          <line
            x1={center(hover)}
            x2={center(hover)}
            y1={plotTop}
            y2={plotBottom}
            className="stroke-foreground/30"
            strokeWidth={1}
          />
        ) : null}
        {hasHold ? (
          <path
            d={path(hold)}
            className="fill-none stroke-muted-foreground"
            strokeWidth={2}
            strokeLinejoin="round"
          />
        ) : null}
        <path
          d={path(strategy)}
          className="fill-none stroke-series-1"
          strokeWidth={2}
          strokeLinejoin="round"
        />
        {shown && hover !== null ? (
          <>
            {hasHold && shown.holdBalance !== undefined && shown.holdBalance > 0 ? (
              <circle
                cx={center(hover)}
                cy={y(shown.holdBalance)}
                r={4.5}
                className="fill-muted-foreground stroke-card"
                strokeWidth={2}
              />
            ) : null}
            <circle
              cx={center(hover)}
              cy={y(shown.endBalance)}
              r={4.5}
              className="fill-series-1 stroke-card"
              strokeWidth={2}
            />
          </>
        ) : null}
        {labelRoom(width) > 0 ? (
          <text
            x={right + 8}
            y={labelStrategy + 4}
            className="fill-foreground text-[11px] font-medium"
          >
            Strategy
          </text>
        ) : null}
        {labelHold !== null && labelRoom(width) > 0 ? (
          <text x={right + 8} y={labelHold + 4} className="fill-muted-foreground text-[11px]">
            Buy and hold
          </text>
        ) : null}
        <YearAxis rows={rows} width={width} height={height} />
        <HitTargets {...props} height={height} />
      </svg>
      {shown && hover !== null ? (
        <Tooltip row={shown} x={center(hover)} width={width} hasHold={hasHold} />
      ) : null}
    </div>
  );
}

/* ------------------------------------------------------------------ */
/* Legend and table                                                    */
/* ------------------------------------------------------------------ */

function Legend({ hasHold }: { hasHold: boolean }) {
  return (
    <div className="flex flex-wrap gap-x-4 gap-y-1 text-xs text-muted-foreground">
      <span className="flex items-center gap-1.5">
        <span className="size-2.5 rounded-sm bg-series-1" />
        Strategy
      </span>
      {hasHold ? (
        <span className="flex items-center gap-1.5">
          <span className="size-2.5 rounded-sm bg-muted-foreground" />
          Buy and hold
        </span>
      ) : null}
    </div>
  );
}

function YearTable({
  rows,
  hasHold,
  hover,
  onHover,
}: {
  rows: YearRow[];
  hasHold: boolean;
  hover: number | null;
  onHover: (index: number | null) => void;
}) {
  return (
    <div className="overflow-x-auto" onMouseLeave={() => onHover(null)}>
      <table className={cn("w-full text-sm", hasHold ? "min-w-[760px]" : "min-w-[520px]")}>
        <thead>
          <tr className="border-b border-border text-left text-xs text-muted-foreground">
            <th className="pb-2 font-medium">Year</th>
            <th className="pb-2 text-right font-medium">Start balance</th>
            <th className="pb-2 text-right font-medium">End balance</th>
            {hasHold ? (
              <th
                className="pb-2 text-right font-medium"
                title="The starting balance, bought into the fund at the first bar and never sold"
              >
                Hold balance
              </th>
            ) : null}
            <th className="pb-2 text-right font-medium">Return</th>
            {hasHold ? (
              <>
                <th className="pb-2 text-right font-medium">Hold return</th>
                <th
                  className="pb-2 text-right font-medium"
                  title="The strategy's return less buy and hold's, in percentage points"
                >
                  vs hold
                </th>
              </>
            ) : null}
            <th
              className="pb-2 text-right font-medium"
              title="Deepest fall from a peak within the year, the previous close included"
            >
              Max DD in year
            </th>
          </tr>
        </thead>
        <tbody className="tnum">
          {rows.map((row, i) => {
            const edge =
              row.holdReturnPct !== undefined ? row.returnPct - row.holdReturnPct : undefined;
            return (
              <tr
                key={row.year}
                className={cn(
                  "border-b border-border/50 last:border-0",
                  hover === i && "bg-foreground/5",
                )}
                onMouseEnter={() => onHover(i)}
              >
                <td
                  className="py-1.5 font-medium"
                  title={row.partial ? `${row.firstDate} to ${row.lastDate}` : undefined}
                >
                  {row.year}
                  {row.partial ? "*" : ""}
                </td>
                <td className="py-1.5 text-right text-muted-foreground">
                  {usd(row.startBalance)}
                </td>
                <td className="py-1.5 text-right">{usd(row.endBalance)}</td>
                {hasHold ? (
                  <td className="py-1.5 text-right text-muted-foreground">
                    {usd(row.holdBalance)}
                  </td>
                ) : null}
                <td
                  className={cn(
                    "py-1.5 text-right",
                    row.returnPct >= 0 ? "text-profit" : "text-loss",
                  )}
                >
                  {pct(row.returnPct, 2, true)}
                </td>
                {hasHold ? (
                  <>
                    <td className="py-1.5 text-right text-muted-foreground">
                      {pct(row.holdReturnPct, 2, true)}
                    </td>
                    <td
                      className={cn(
                        "py-1.5 text-right",
                        edge === undefined ? "" : edge >= 0 ? "text-profit" : "text-loss",
                      )}
                    >
                      {edge === undefined ? "--" : `${edge >= 0 ? "+" : "−"}${Math.abs(edge).toFixed(2)} pts`}
                    </td>
                  </>
                ) : null}
                <td className="py-1.5 text-right text-muted-foreground">
                  {pct(row.maxDrawdownPct)}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
