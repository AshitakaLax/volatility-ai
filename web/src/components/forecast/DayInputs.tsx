import { CalendarDays } from "lucide-react";

import { Badge } from "@/components/ui/primitives";
import {
  eventFactorText,
  eventSummary,
  inputDigest,
  kindLabel,
  measuredText,
  reportEvents,
  scheduledRows,
  unknownText,
  type EventRow,
} from "@/lib/forecast";
import { sessionDay } from "@/lib/riskReport";
import type { GeneratedReport, SessionCalendar } from "@/types/forecast";
import type { KeptInputs } from "@/types/riskReport";

/**
 * The day's inputs: what is scheduled for a session -- an FOMC decision, a
 * megacap earnings reaction, the CPI, jobs, PPI and PCE releases
 * (research/forecast_generator/events.py) -- and, for a report, what the
 * FOMC / earnings factor made of its session and the market readings it
 * opened on. Scheduled events are not warnings: nothing here is red.
 */

const NOTHING =
  "Nothing scheduled: no FOMC decision, megacap earnings reaction, or CPI, jobs, PPI or PCE release.";
// When a calendar cannot speak for the day (the notes say which), an empty
// list is not a quiet day.
const NOTHING_LISTED = "Nothing listed by the calendars that cover this session; see below.";

export function EventList({ rows, empty }: { rows: EventRow[]; empty: string }) {
  if (!rows.length) return <p className="text-xs text-muted-foreground">{empty}</p>;
  return (
    <ul className="space-y-2">
      {rows.map((row) => (
        <li key={row.key} className="flex gap-3 text-sm">
          <span className="w-20 shrink-0 pt-0.5 text-xs text-muted-foreground tabular-nums">
            {row.when || "—"}
          </span>
          <span className="min-w-0 flex-1">
            <span className="flex flex-wrap items-center gap-x-2 gap-y-1">
              <span className="font-medium">{row.event}</span>
              <Badge className={row.impact === "high" ? "font-semibold" : "font-normal"}>
                {kindLabel(row.kind)} · {row.impact}
              </Badge>
            </span>
            {row.detail ? (
              <span className="mt-0.5 block text-xs text-muted-foreground">{row.detail}</span>
            ) : null}
          </span>
        </li>
      ))}
    </ul>
  );
}

/** The Next session card's calendar: the coming session's events, then a
 * line for each of the few sessions after it. */
export function ComingSessions({ calendar }: { calendar: SessionCalendar | undefined }) {
  if (!calendar?.session) {
    return calendar?.notes.length ? (
      <p className="text-xs text-muted-foreground">{calendar.notes.join(" ")}</p>
    ) : null;
  }
  return (
    <section
      className="space-y-3 rounded-md border border-border p-3"
      aria-label="On the calendar"
      data-testid="session-calendar"
    >
      <p className="flex items-center gap-2 text-xs font-medium">
        <CalendarDays className="size-3.5" />
        On the calendar · {sessionDay(calendar.session)}
      </p>
      <EventList
        rows={scheduledRows(calendar.events)}
        empty={
          calendar.unknown?.length ? `Nothing listed; ${unknownText(calendar.unknown)}.` : NOTHING
        }
      />
      {calendar.ahead.length ? (
        <dl className="grid grid-cols-[auto_1fr] gap-x-3 gap-y-1 border-t border-border/60 pt-2 text-xs">
          {calendar.ahead.map((day) => (
            <div key={day.session} className="contents">
              <dt className="whitespace-nowrap text-muted-foreground">{sessionDay(day.session)}</dt>
              <dd className={day.events.length ? "text-foreground" : "text-muted-foreground"}>
                {eventSummary(day.events, day.unknown)}
              </dd>
            </div>
          ))}
        </dl>
      ) : null}
      {calendar.notes.length ? (
        <ul className="space-y-1 text-xs text-muted-foreground">
          {calendar.notes.map((note) => (
            <li key={note}>{note}</li>
          ))}
        </ul>
      ) : null}
    </section>
  );
}

/** A report's own day: its session's events (the generator's calendar, or
 * the report's catalysts when it was made elsewhere), the event factor, and
 * the market readings it opened on. */
export function DayInputs({
  report,
  session,
  inputs,
}: {
  report: GeneratedReport;
  session: string;
  inputs: KeptInputs | null;
}) {
  const snapshot = inputs?.snapshot;
  const events = reportEvents(report, snapshot);
  const factor = inputs?.diagnostics?.event_factor;
  const effect = eventFactorText(factor);
  const measured = measuredText(factor);
  const digest = inputDigest(snapshot);
  const notes = snapshot?.calendar_notes ?? [];

  return (
    <section
      className="space-y-3 rounded-md border border-border p-3"
      aria-label="The day's inputs"
      data-testid="day-inputs"
    >
      <p className="text-sm font-medium">The day's inputs · {sessionDay(session)}</p>
      <EventList
        rows={events.rows}
        empty={
          events.from === "report"
            ? "This report lists no catalysts."
            : notes.length
              ? NOTHING_LISTED
              : NOTHING
        }
      />
      {events.from === "report" && events.rows.length ? (
        <p className="text-xs text-muted-foreground">As the report itself lists them.</p>
      ) : null}
      {effect ? (
        <div className="space-y-1 text-xs">
          <p className="text-foreground">{effect}</p>
          {measured ? <p className="text-muted-foreground">{measured}</p> : null}
        </div>
      ) : null}
      {digest.length ? (
        <div className="flex flex-wrap gap-x-5 gap-y-1 border-t border-border/60 pt-2 text-xs">
          {digest.map((row) => (
            <span key={row.field} className="whitespace-nowrap">
              <span className="text-muted-foreground">{row.label}</span>{" "}
              <span className="font-medium tabular-nums">{row.value}</span>
            </span>
          ))}
        </div>
      ) : null}
      {notes.length ? (
        <ul className="space-y-1 text-xs text-muted-foreground">
          {notes.map((note) => (
            <li key={note}>{note}</li>
          ))}
        </ul>
      ) : null}
    </section>
  );
}
