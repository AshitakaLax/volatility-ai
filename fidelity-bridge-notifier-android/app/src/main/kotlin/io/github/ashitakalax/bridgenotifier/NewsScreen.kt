package io.github.ashitakalax.bridgenotifier

import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.LinearLayout
import io.github.ashitakalax.bridgenotifier.core.CalendarDay
import io.github.ashitakalax.bridgenotifier.core.EventFactor
import io.github.ashitakalax.bridgenotifier.core.ForecastCalendar
import io.github.ashitakalax.bridgenotifier.core.Reading
import io.github.ashitakalax.bridgenotifier.core.ScheduledEvent
import kotlin.math.abs
import kotlin.math.roundToInt

/**
 * The day's news for the fund: what is scheduled for the coming session (an
 * FOMC decision, a megacap earnings reaction, the CPI, jobs, PPI and PCE
 * releases), how that moves the forecast, the market readings the forecast
 * was made from, and the next few sessions. From the status's `forecast`
 * (the trader notifier relays the web server's calendar); a scheduled event
 * is not a warning, so nothing here is red.
 */
class NewsScreen(
    private val ui: Ui,
    prefs: Prefs,
    private val go: (Tab) -> Unit,
) : Screen {
    private val views = ForecastViews(ui, prefs)
    private val eyebrow = ui.eyebrow("")
    private val freshness = ui.text(size = 12f, bold = true)
    private val content = ui.column(gap = 12)
    override val view: View

    init {
        val (scroll, page) = ui.page()
        page.addView(
            ui.column().apply {
                addView(eyebrow)
                addView(ui.title(ui.string(R.string.news_title)))
                addView(freshness)
            },
        )
        page.addView(content)
        view = scroll
    }

    override fun render(snapshot: MonitorState.Snapshot) {
        content.removeAllViews()
        val shown = snapshot.shownForecast()
        if (shown == null) {
            eyebrow.text = listOfNotNull(snapshot.account?.name, snapshot.status.symbol).joinToString(" · ")
            freshness.visibility = View.GONE
            content.addView(views.empty(ui.string(R.string.news_none_title), ui.string(R.string.fc_none_body)))
            return
        }
        val forecast = shown.forecast
        val calendar = forecast.calendar
        val session = calendar?.session ?: forecast.session
        eyebrow.text = listOfNotNull(forecast.symbol, Format.sessionDate(session)).joinToString(" · ")
        freshness.visibility = View.VISIBLE
        views.freshness(freshness, shown)
        views.failure(forecast)?.let(content::addView)
        if (calendar == null) {
            content.addView(views.empty(ui.string(R.string.news_no_calendar_title), ui.string(R.string.news_no_calendar_body)))
            return
        }
        content.addView(today(calendar, session))
        // What the report in force made of the day, when it is this day's report.
        val report = forecast.report?.takeIf { it.session == session }
        report?.factor?.let { content.addView(effect(it, forecast.symbol)) }
        report?.readings?.takeIf { it.isNotEmpty() }?.let { content.addView(markets(it, report.madeAt)) }
        if (calendar.ahead.isNotEmpty()) content.addView(ahead(calendar.ahead))
        if (calendar.notes.isNotEmpty()) {
            content.addView(
                ui.column(gap = 4).apply {
                    setPadding(ui.dp(4), 0, ui.dp(4), 0)
                    for (note in calendar.notes) addView(ui.text(note, size = 12f, color = R.color.muted))
                },
            )
        }
    }

    /** The coming session: each event at its New York time, or that nothing is scheduled. */
    private fun today(calendar: ForecastCalendar, session: String?): View = ui.card(padding = 16, gap = 10).apply {
        addView(
            ui.row(gap = 8).apply {
                addView(ui.grow(ui.label(views.dayTitle(session))))
                addView(dayPill(calendar), views.wrap())
            },
        )
        val earningsUnknown = "earnings" in calendar.unknown
        if (calendar.events.isEmpty()) {
            addView(
                ui.text(
                    ui.string(if (calendar.quiet) R.string.news_nothing else R.string.news_nothing_listed),
                    color = R.color.ink_soft,
                ),
            )
        }
        calendar.events.forEachIndexed { index, event ->
            if (index > 0) addView(views.rule())
            addView(eventRow(event))
        }
        if (earningsUnknown) addView(ui.text(ui.string(R.string.news_unknown_earnings), size = 12f, color = R.color.muted))
    }

    /** "2 events", "Quiet", or "Not all known" beside the day's name. */
    private fun dayPill(calendar: ForecastCalendar): View = when {
        calendar.events.isNotEmpty() -> views.pill(
            ui.context.resources.getQuantityString(R.plurals.news_events, calendar.events.size, calendar.events.size),
            R.color.accent_soft,
            R.color.accent,
        )
        calendar.quiet -> views.pill(ui.string(R.string.news_quiet), R.color.status_ok_soft, R.color.status_ok)
        else -> views.pill(ui.string(R.string.news_not_all_known), R.color.line, R.color.ink_soft)
    }

    private fun eventRow(event: ScheduledEvent): View = ui.row(gap = 12).apply {
        gravity = Gravity.TOP
        setPadding(0, ui.dp(2), 0, ui.dp(2))
        addView(timeBox(event), LinearLayout.LayoutParams(ui.dp(68), ViewGroup.LayoutParams.WRAP_CONTENT))
        addView(
            ui.grow(
                ui.column(gap = 4).apply {
                    addView(ui.text(event.event, size = 15f, bold = true))
                    addView(views.impactPill(event.kind, event.impact), views.wrap())
                    event.detail?.let { addView(ui.text(it.replaceFirstChar(Char::uppercase), size = 12f, color = R.color.muted)) }
                },
            ),
        )
    }

    /**
     * Its New York time, "08:30" over "ET"; an earnings reaction has none of
     * its own -- its move is the open.
     */
    private fun timeBox(event: ScheduledEvent): View = ui.column().apply {
        val clock = Format.eastern(event.timeEt ?: OPEN)?.removeSuffix(" ET") ?: event.timeEt.orEmpty()
        addView(ui.text(clock, size = 14f, bold = true, tabular = true))
        addView(
            ui.text(
                ui.string(if (event.timeEt == null) R.string.news_at_open else R.string.news_et),
                size = 11f,
                color = R.color.muted,
            ),
        )
        contentDescription = if (event.timeEt == null) ui.string(R.string.news_at_open_spoken) else Format.eastern(event.timeEt)
    }

    /** How the report's FOMC / earnings factor scaled the day: the multiplier, in words, and the evidence. */
    private fun effect(factor: EventFactor, symbol: String?): View = ui.card(padding = 16, gap = 6).apply {
        addView(ui.label(ui.string(R.string.news_effect_header)))
        val label = factor.label
        if (label == null) {
            addView(ui.text(ui.string(R.string.news_effect_unscaled), color = R.color.ink_soft))
            return@apply
        }
        addView(
            ui.row(gap = 10).apply {
                gravity = Gravity.BOTTOM
                addView(ui.text(Format.times(factor.multiplier), size = 26f, bold = true, tabular = true), views.wrap())
                addView(ui.grow(ui.text(ui.string(R.string.news_effect_range), size = 13f, color = R.color.ink_soft)))
            },
        )
        addView(ui.text(sentence(label, factor.multiplier)))
        measured(factor, symbol)?.let { addView(ui.text(it, size = 12f, color = R.color.muted)) }
        ui.tappable(this) { go(Tab.FORECAST) }
    }

    private fun sentence(label: String, multiplier: Double): String {
        val day = ui.string(
            when (label) {
                "fomc" -> R.string.class_fomc
                "earnings" -> R.string.class_earnings
                "none" -> R.string.class_none
                else -> R.string.class_not_fomc
            },
        )
        val change = ((multiplier - 1) * 100).roundToInt()
        return when {
            change > 0 -> ui.string(R.string.news_effect_wider, day, "$change%")
            change < 0 -> ui.string(R.string.news_effect_narrower, day, "${abs(change)}%")
            else -> ui.string(R.string.news_effect_same, day)
        }
    }

    /** "Measured on TQQQ's last 1,260 sessions: earnings reactions ×1.18 (130 days), ..." */
    private fun measured(factor: EventFactor, symbol: String?): String? {
        val parts = listOf(
            "earnings" to R.string.news_measured_earnings,
            "fomc" to R.string.news_measured_fomc,
            "none" to R.string.news_measured_quiet,
        ).mapNotNull { (name, words) ->
            val scale = factor.classes[name] ?: return@mapNotNull null
            val raw = scale.rawRatio ?: return@mapNotNull null
            ui.string(words, Format.times(raw), String.format(java.util.Locale.US, "%,d", scale.sessions))
        }
        if (parts.isEmpty()) return null
        val window = factor.windowSessions?.let { String.format(java.util.Locale.US, "%,d", it) } ?: "?"
        return ui.string(R.string.news_measured, symbol ?: ui.string(R.string.news_the_fund), window, parts.joinToString(", "))
    }

    /** The market's readings the report was made from, the overnight move first. */
    private fun markets(readings: List<Reading>, madeAt: String?): View = ui.card(padding = 16, gap = 0).apply {
        addView(ui.label(ui.string(R.string.news_markets_header)).apply { setPadding(0, 0, 0, ui.dp(6)) })
        readings.forEachIndexed { index, reading ->
            if (index > 0) addView(views.rule())
            addView(
                ui.row(gap = 12).apply {
                    minimumHeight = ui.dp(44)
                    addView(ui.grow(ui.text(reading.label, color = R.color.ink_soft)))
                    addView(ui.text(views.reading(reading), size = 15f, bold = true, tabular = true), views.wrap())
                },
            )
        }
        Format.easternAt(madeAt)?.let {
            addView(ui.text(ui.string(R.string.news_markets_note, it), size = 12f, color = R.color.muted).apply { setPadding(0, ui.dp(8), 0, 0) })
        }
    }

    /**
     * The next few sessions: each one's events, or that none is scheduled.
     * A later session's megacap earnings are almost never known (SEC filings
     * name a reaction session only the evening before), so that is said once
     * under the list; any other gap, on its own day.
     */
    private fun ahead(days: List<CalendarDay>): View = ui.card(padding = 16, gap = 0).apply {
        addView(ui.label(ui.string(R.string.news_ahead_header)).apply { setPadding(0, 0, 0, ui.dp(4)) })
        days.forEachIndexed { index, day ->
            if (index > 0) addView(views.rule())
            addView(
                ui.row(gap = 12).apply {
                    gravity = Gravity.TOP
                    setPadding(0, ui.dp(10), 0, ui.dp(10))
                    addView(
                        ui.text(Format.sessionDate(day.session) ?: day.session, size = 13f, color = R.color.ink_soft, bold = true),
                        LinearLayout.LayoutParams(ui.dp(84), ViewGroup.LayoutParams.WRAP_CONTENT),
                    )
                    addView(
                        ui.grow(
                            ui.column(gap = 4).apply {
                                if (day.events.isEmpty()) addView(ui.text(ui.string(R.string.news_ahead_none), size = 14f, color = R.color.muted))
                                for (event in day.events) addView(aheadLine(event))
                                views.unknownNames(day.unknown)?.let {
                                    addView(ui.text(ui.string(R.string.news_ahead_unknown, it), size = 12f, color = R.color.muted))
                                }
                            },
                        ),
                    )
                },
            )
        }
        if (days.any { "earnings" in it.unknown }) {
            addView(views.rule())
            addView(ui.text(ui.string(R.string.news_ahead_earnings), size = 12f, color = R.color.muted).apply { setPadding(0, ui.dp(10), 0, 0) })
        }
    }

    /** "● 08:30 ET  CPI inflation report (November 2026)", the dot in its impact's colour. */
    private fun aheadLine(event: ScheduledEvent): View = ui.row(gap = 8).apply {
        gravity = Gravity.TOP
        addView(
            ui.text("●", size = 10f, color = if (event.high) R.color.status_warn else R.color.accent).apply {
                setPadding(0, ui.dp(3), 0, 0)
                contentDescription = views.impactWord(event.impact)
            },
            views.wrap(),
        )
        val time = event.timeEt?.let(Format::eastern) ?: ui.string(R.string.news_at_open_spoken)
        addView(ui.grow(ui.text(ui.string(R.string.news_ahead_line, time, event.event), size = 14f)))
    }

    private companion object {
        /** The regular session's open, New York: when an earnings reaction lands. */
        const val OPEN = "09:30"
    }
}
