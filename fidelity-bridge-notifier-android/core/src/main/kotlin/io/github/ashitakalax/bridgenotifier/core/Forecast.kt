package io.github.ashitakalax.bridgenotifier.core

import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive

/**
 * The status's `forecast` part (PROTOCOL.md): what is scheduled for the
 * coming session, and the risk report in force for the account's fund, as
 * the web UI's Forecast tab shows them. The trader notifier relays it from the
 * web server; null from a listener that sends none (a Fidelity bridge, or a
 * trader notifier older than this).
 */
data class Forecast(
    val symbol: String?,
    /** The coming session (yyyy-mm-dd, New York): today before the close, else the next. */
    val session: String?,
    val calendar: ForecastCalendar?,
    /** The report in force for [session]; null before one is kept for it. */
    val report: ForecastReport?,
    /** Why the last refresh failed; what was read before it is still here. */
    val error: String?,
    /** When the refreshes began failing (ISO-8601, UTC). */
    val errorSince: String?,
) {
    companion object {
        fun parse(obj: JsonObject?): Forecast? = obj?.let {
            Forecast(
                symbol = it.string("symbol"),
                session = it.string("session"),
                calendar = ForecastCalendar.parse(it["calendar"] as? JsonObject),
                report = ForecastReport.parse(it["report"] as? JsonObject),
                error = it.string("error"),
                errorSince = it.string("errorSince"),
            )
        }
    }
}

/**
 * One scheduled event on a session: an FOMC decision, a megacap earnings
 * reaction, or a CPI, jobs, PPI or PCE release.
 */
data class ScheduledEvent(
    /** fomc, earnings, cpi, jobs, ppi or pce; others may come: show them. */
    val kind: String,
    val event: String,
    /** low, medium or high. */
    val impact: String,
    /** "08:30" New York time; null for an earnings reaction, whose move is the open. */
    val timeEt: String?,
    val timeUtc: String?,
    val detail: String?,
    val source: String?,
) {
    val high: Boolean get() = impact == "high"

    companion object {
        fun parse(obj: JsonObject?): ScheduledEvent? {
            val event = obj?.string("event") ?: return null
            return ScheduledEvent(
                kind = obj.string("kind") ?: "other",
                event = event,
                impact = obj.string("impact") ?: "medium",
                timeEt = obj.string("timeEt"),
                timeUtc = obj.string("timeUtc"),
                detail = obj.string("detail"),
                source = obj.string("source"),
            )
        }

        internal fun parseAll(element: Any?): List<ScheduledEvent> =
            (element as? JsonArray).orEmpty().mapNotNull { parse(it as? JsonObject) }
    }
}

/** A later session on the calendar: what is scheduled, and what is not known yet. */
data class CalendarDay(
    val session: String,
    val events: List<ScheduledEvent>,
    /** What no calendar can rule in or out yet: earnings, fomc, macro. */
    val unknown: List<String>,
)

/** The coming session's calendar, and the few sessions after it. */
data class ForecastCalendar(
    val session: String?,
    val events: List<ScheduledEvent>,
    /** What no calendar can rule in or out for the session: earnings, fomc, macro. */
    val unknown: List<String>,
    /** Where a calendar cannot speak for the session (it has run out, a refresh has not run). */
    val notes: List<String>,
    val ahead: List<CalendarDay>,
) {
    /** Nothing scheduled, and every calendar can say so. */
    val quiet: Boolean get() = events.isEmpty() && unknown.isEmpty()

    companion object {
        fun parse(obj: JsonObject?): ForecastCalendar? = obj?.let {
            ForecastCalendar(
                session = it.string("session"),
                events = ScheduledEvent.parseAll(it["events"]),
                unknown = words(it["unknown"]),
                notes = words(it["notes"]),
                ahead = (it["ahead"] as? JsonArray).orEmpty().mapNotNull { day ->
                    val each = day as? JsonObject ?: return@mapNotNull null
                    CalendarDay(
                        session = each.string("session") ?: return@mapNotNull null,
                        events = ScheduledEvent.parseAll(each["events"]),
                        unknown = words(each["unknown"]),
                    )
                },
            )
        }
    }
}

/** One horizon of a report: its median, middle half and 90% ranges, in percent. */
data class HorizonForecast(
    /** tomorrow, next_week, next_month, next_quarter or next_year. */
    val key: String,
    val label: String?,
    val days: Int?,
    val median: Double,
    val mean: Double?,
    val p05: Double?,
    val p25: Double?,
    val p75: Double?,
    val p95: Double?,
    /** The chance it ends up, 0 to 1. */
    val probUp: Double?,
    /** The average of the worst 5%. */
    val es5: Double?,
) {
    companion object {
        fun parse(obj: JsonObject?): HorizonForecast? {
            if (obj == null) return null
            return HorizonForecast(
                key = obj.string("key") ?: return null,
                label = obj.string("label"),
                days = obj.long("days")?.toInt(),
                median = obj.double("median") ?: return null,
                mean = obj.double("mean"),
                p05 = obj.double("p05"),
                p25 = obj.double("p25"),
                p75 = obj.double("p75"),
                p95 = obj.double("p95"),
                probUp = obj.double("probUp"),
                es5 = obj.double("es5"),
            )
        }
    }
}

/** A market reading the report was made from: "NQ=F since the close", +0.42, change. */
data class Reading(
    val field: String,
    val label: String,
    val value: Double,
    /** change (a signed percent), level (a number), percent (an unsigned percent). */
    val kind: String,
)

/** How one class of session has moved the fund against the usual day. */
data class ClassScale(val sessions: Int, val rawRatio: Double?, val ratio: Double)

/**
 * The FOMC / megacap-earnings factor the report's run measured: which class
 * its session is in, and how much that widened or narrowed its 1-day range.
 */
data class EventFactor(
    /** fomc, earnings, none or not_fomc; null past the FOMC calendar (not scaled). */
    val label: String?,
    val multiplier: Double,
    val windowSessions: Int?,
    val classes: Map<String, ClassScale>,
)

/** A catalyst the report itself names (an LLM's report names its own). */
data class Catalyst(val event: String, val impact: String, val timeUtc: String?)

/** The risk report in force for the coming session, as a phone needs it. */
data class ForecastReport(
    val sha256: String?,
    val session: String?,
    /** When it was made (ISO-8601, UTC). */
    val madeAt: String?,
    /** "Chronos-2", "Historical baseline", or the start of what the report says. */
    val model: String,
    val modelDetail: String?,
    /** "kept by the forecast service", as the web page says it. */
    val keptBy: String?,
    /** The close the forecast starts from. */
    val basePrice: Double?,
    /** The expected 1-day move, in percent either way. */
    val expectedMove: Double?,
    val regime: String?,
    val volatility: String?,
    val gapRisk: String?,
    val skew: String?,
    /** The share of its outside sources that loaded, 0 to 1. */
    val confidence: Double?,
    val coverage: String?,
    /** In order: a day, a week, a month, a quarter, a year. */
    val horizons: List<HorizonForecast>,
    val catalysts: List<Catalyst>,
    val factor: EventFactor?,
    /** The overnight move first; empty for a report made elsewhere. */
    val readings: List<Reading>,
) {
    fun horizon(key: String): HorizonForecast? = horizons.firstOrNull { it.key == key }

    /** The 1-day horizon: the session the report is for. */
    val day: HorizonForecast? get() = horizon(Forecasts.DAY)

    /** A return in percent as a price, from the close it starts from. */
    fun price(percent: Double?): Double? = if (percent == null || basePrice == null) null else basePrice * (1 + percent / 100)

    companion object {
        fun parse(obj: JsonObject?): ForecastReport? = obj?.let {
            val factor = it["factor"] as? JsonObject
            ForecastReport(
                sha256 = it.string("sha256"),
                session = it.string("session"),
                madeAt = it.string("madeAt"),
                model = it.string("model") ?: "unnamed model",
                modelDetail = it.string("modelDetail"),
                keptBy = it.string("keptBy"),
                basePrice = it.double("basePrice"),
                expectedMove = it.double("expectedMove"),
                regime = it.string("regime"),
                volatility = it.string("volatility"),
                gapRisk = it.string("gapRisk"),
                skew = it.string("skew"),
                confidence = it.double("confidence"),
                coverage = it.string("coverage"),
                horizons = (it["horizons"] as? JsonArray).orEmpty()
                    .mapNotNull { h -> HorizonForecast.parse(h as? JsonObject) }
                    .sortedBy { h -> Forecasts.HORIZONS.indexOf(h.key).let { i -> if (i < 0) Int.MAX_VALUE else i } },
                catalysts = (it["catalysts"] as? JsonArray).orEmpty().mapNotNull { c ->
                    val each = c as? JsonObject ?: return@mapNotNull null
                    Catalyst(
                        event = each.string("event") ?: return@mapNotNull null,
                        impact = each.string("impact") ?: "medium",
                        timeUtc = each.string("timeUtc"),
                    )
                },
                factor = factor?.let { f ->
                    EventFactor(
                        label = f.string("label"),
                        multiplier = f.double("multiplier") ?: 1.0,
                        windowSessions = f.long("windowSessions")?.toInt(),
                        classes = (f["classes"] as? JsonObject).orEmpty().mapNotNull { (name, value) ->
                            val scale = value as? JsonObject ?: return@mapNotNull null
                            val ratio = scale.double("ratio") ?: return@mapNotNull null
                            name to ClassScale(scale.long("sessions")?.toInt() ?: 0, scale.double("rawRatio"), ratio)
                        }.toMap(),
                    )
                },
                readings = (it["readings"] as? JsonArray).orEmpty().mapNotNull { r ->
                    val each = r as? JsonObject ?: return@mapNotNull null
                    Reading(
                        field = each.string("field") ?: return@mapNotNull null,
                        label = each.string("label") ?: return@mapNotNull null,
                        value = each.double("value") ?: return@mapNotNull null,
                        kind = each.string("kind") ?: "level",
                    )
                },
            )
        }
    }
}

/** What the News and Forecast pages need beyond the parts themselves. */
object Forecasts {
    const val DAY = "tomorrow"

    /** A report's horizons, in order. */
    val HORIZONS = listOf(DAY, "next_week", "next_month", "next_quarter", "next_year")

    /**
     * The forecast the pages show for the account shown, and the account it
     * came from: its own listener's when that sends one; else another
     * account's for the same fund; else the first any account sends. Null
     * when none does. [sent] is each account's forecast, in the accounts' order.
     */
    fun pick(currentId: String?, symbol: String?, sent: List<Pair<String, Forecast>>): Pair<String, Forecast>? {
        sent.firstOrNull { it.first == currentId }?.let { return it }
        if (symbol != null) sent.firstOrNull { it.second.symbol.equals(symbol, ignoreCase = true) }?.let { return it }
        return sent.firstOrNull()
    }
}

private fun words(element: Any?): List<String> =
    (element as? JsonArray).orEmpty().mapNotNull { (it as? JsonPrimitive)?.takeIf { p -> p.isString }?.content }
