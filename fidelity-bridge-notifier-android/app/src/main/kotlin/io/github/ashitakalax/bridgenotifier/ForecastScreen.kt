package io.github.ashitakalax.bridgenotifier

import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.LinearLayout
import io.github.ashitakalax.bridgenotifier.core.Forecast
import io.github.ashitakalax.bridgenotifier.core.ForecastReport
import io.github.ashitakalax.bridgenotifier.core.HorizonForecast

/**
 * The forecast for the coming session: the risk report in force for the
 * fund, as the web UI's Forecast tab shows it -- the expected move and the
 * day's range (in percent and from the close in dollars), the report's four
 * signals, every horizon ahead, and what it was made with. From the status's
 * `forecast` (the trader notifier relays the web server's report). A
 * forecast's downside is not something wrong: no figure here is red.
 */
class ForecastScreen(
    private val ui: Ui,
    prefs: Prefs,
    private val go: (Tab) -> Unit,
) : Screen {
    /** The horizons in percent returns, or as prices from the close. */
    private enum class Show { PERCENT, PRICE }

    private val views = ForecastViews(ui, prefs)
    private var show = Show.PERCENT
    private var last: MonitorState.Snapshot? = null
    private val eyebrow = ui.eyebrow("")
    private val freshness = ui.text(size = 12f, bold = true)
    private val content = ui.column(gap = 12)
    override val view: View

    init {
        val (scroll, page) = ui.page()
        page.addView(
            ui.column().apply {
                addView(eyebrow)
                addView(ui.title(ui.string(R.string.forecast_title)))
                addView(freshness)
            },
        )
        page.addView(content)
        view = scroll
    }

    override fun save(state: Bundle) {
        state.putString(SHOW, show.name)
    }

    override fun restore(state: Bundle) {
        show = Show.entries.firstOrNull { it.name == state.getString(SHOW) } ?: show
    }

    override fun render(snapshot: MonitorState.Snapshot) {
        last = snapshot
        content.removeAllViews()
        val shown = snapshot.shownForecast()
        if (shown == null) {
            eyebrow.text = listOfNotNull(snapshot.account?.name, snapshot.status.symbol).joinToString(" · ")
            freshness.visibility = View.GONE
            content.addView(views.empty(ui.string(R.string.fc_none_title), ui.string(R.string.fc_none_body)))
            return
        }
        val forecast = shown.forecast
        val session = forecast.session ?: forecast.calendar?.session
        eyebrow.text = listOfNotNull(forecast.symbol, Format.sessionDate(session)).joinToString(" · ")
        freshness.visibility = View.VISIBLE
        views.freshness(freshness, shown)
        views.failure(forecast)?.let(content::addView)
        val report = forecast.report?.takeIf { session == null || it.session == session }
        if (report == null) {
            content.addView(
                views.empty(
                    ui.string(R.string.fc_no_report_title, Format.sessionDate(session) ?: ui.string(R.string.fc_the_session)),
                    ui.string(R.string.fc_no_report_body),
                ) { go(Tab.NEWS) },
            )
            return
        }
        content.addView(hero(report, forecast))
        report.day?.let { content.addView(range(report, it)) }
        content.addView(signals(report))
        if (report.horizons.isNotEmpty()) content.addView(ahead(report))
        if (report.catalysts.isNotEmpty()) content.addView(catalysts(report))
        content.addView(madeWith(report))
    }

    /** The expected move, in percent and dollars, and the chance it closes up. */
    private fun hero(report: ForecastReport, forecast: Forecast): View = ui.column(gap = 4).apply {
        background = ui.rounded(R.color.accent_fill, radius = 16)
        setPadding(ui.dp(18), ui.dp(18), ui.dp(18), ui.dp(18))
        val day = Format.sessionWhen(report.session)
        addView(
            ui.text(
                if (day != null) ui.string(R.string.fc_hero_tag_day, day) else ui.string(R.string.fc_hero_tag),
                size = 13f,
                color = R.color.on_fill,
                bold = true,
            ).apply {
                isAllCaps = true
                letterSpacing = 0.04f
            },
        )
        // Read into locals: a property of core's classes (another module) is
        // never smart-cast after a null check.
        val move = report.expectedMove
        val close = report.basePrice
        addView(ui.text(move?.let { "±" + Format.plainPercent(it) } ?: "—", size = 34f, color = R.color.on_fill, bold = true))
        if (move != null && close != null) {
            addView(ui.text(ui.string(R.string.fc_hero_price, Format.money(close * move / 100), Format.money(close)), color = R.color.on_fill))
        }
        val small = listOfNotNull(
            report.day?.probUp?.let { ui.string(R.string.fc_hero_up, Format.share(it)) },
            report.factor?.let {
                when (it.label) {
                    "earnings" -> ui.string(R.string.fc_hero_earnings, Format.times(it.multiplier))
                    "fomc" -> ui.string(R.string.fc_hero_fomc, Format.times(it.multiplier))
                    else -> null
                }
            },
        ).joinToString(" · ")
        if (small.isNotEmpty()) addView(ui.text(small, size = 13f, color = R.color.on_fill).apply { alpha = 0.9f })
        if (forecast.calendar?.events?.isNotEmpty() == true || report.factor != null) ui.tappable(this) { go(Tab.NEWS) }
    }

    /** The day's range: the bar, its 5%, median and 95% in percent and price, and the worst 5%. */
    private fun range(report: ForecastReport, day: HorizonForecast): View = ui.card(padding = 16, gap = 10).apply {
        addView(ui.label(ui.string(R.string.fc_range_header)))
        addView(RangeBar(ui).apply { horizon = day }, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ui.dp(28)))
        addView(
            ui.row(gap = 8).apply {
                gravity = Gravity.TOP
                addView(point(ui.string(R.string.fc_low), day.p05, report, Gravity.START), LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
                addView(point(ui.string(R.string.fc_median), day.median, report, Gravity.CENTER_HORIZONTAL), LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
                addView(point(ui.string(R.string.fc_high), day.p95, report, Gravity.END), LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f))
            },
        )
        addView(ui.text(ui.string(R.string.fc_range_legend), size = 12f, color = R.color.muted))
        day.es5?.let { es ->
            val price = report.price(es)?.let { " (${Format.money(it)})" }.orEmpty()
            addView(ui.text(ui.string(R.string.fc_es, Format.signedPercent(es) + price), size = 12f, color = R.color.muted))
        }
    }

    /** One end of the range, or its middle: its name, the percent, and the price it means. */
    private fun point(name: String, percent: Double?, report: ForecastReport, align: Int): View = ui.column(gap = 1).apply {
        gravity = align
        addView(ui.text(name, size = 12f, color = R.color.muted).apply { gravity = align })
        addView(ui.text(percent?.let(Format::signedPercent) ?: "—", size = 15f, bold = true, tabular = true).apply { gravity = align })
        report.price(percent)?.let { addView(ui.text(Format.money(it), size = 12f, color = R.color.ink_soft, tabular = true).apply { gravity = align }) }
    }

    /** The report's four signals, two by two. */
    private fun signals(report: ForecastReport): View = ui.column(gap = 8).apply {
        addView(
            ui.row(gap = 8).apply {
                addView(tile(ui.string(R.string.fc_regime), views.words(report.regime)))
                addView(tile(ui.string(R.string.fc_volatility), views.words(report.volatility)))
            },
        )
        addView(
            ui.row(gap = 8).apply {
                addView(tile(ui.string(R.string.fc_gap), views.words(report.gapRisk)))
                addView(tile(ui.string(R.string.fc_skew), views.words(report.skew)))
            },
        )
    }

    private fun tile(label: String, value: String): View = ui.card(padding = 12, gap = 2).apply {
        addView(ui.text(label, size = 12f, color = R.color.muted))
        addView(ui.text(value, size = 15f, bold = true))
        contentDescription = "$label: $value"
        // Both tiles of a row as tall as the taller: a value on two lines keeps the grid square.
        layoutParams = LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.MATCH_PARENT, 1f)
    }

    /** Every horizon: its median, and its 90% range, in percent or as prices. */
    private fun ahead(report: ForecastReport): View = ui.card(padding = 16, gap = 0).apply {
        addView(
            ui.row(gap = 8).apply {
                addView(
                    ui.grow(
                        ui.column(gap = 2).apply {
                            addView(ui.label(ui.string(R.string.fc_ahead_header)))
                            addView(ui.text(ui.string(R.string.fc_ahead_caption), size = 12f, color = R.color.muted))
                        },
                    ),
                )
                addView(toggle(report.basePrice != null), views.wrap())
            },
        )
        report.horizons.forEachIndexed { index, horizon ->
            addView(views.rule().apply { (layoutParams as LinearLayout.LayoutParams).topMargin = ui.dp(if (index == 0) 10 else 0) })
            addView(horizonRow(report, horizon))
        }
    }

    private fun horizonRow(report: ForecastReport, horizon: HorizonForecast): View = ui.row(gap = 12).apply {
        gravity = Gravity.TOP
        setPadding(0, ui.dp(10), 0, ui.dp(10))
        val prices = show == Show.PRICE && report.basePrice != null
        fun shown(percent: Double?): String = when {
            percent == null -> "—"
            prices -> report.price(percent)?.let(Format::money) ?: "—"
            else -> Format.signedPercent(percent, digits = 1)
        }
        addView(ui.text(views.horizonName(horizon), size = 14f, bold = true), LinearLayout.LayoutParams(ui.dp(76), ViewGroup.LayoutParams.WRAP_CONTENT))
        addView(
            ui.grow(
                ui.column(gap = 2).apply {
                    addView(ui.text(shown(horizon.median), size = 15f, bold = true, tabular = true))
                    addView(ui.text(ui.string(R.string.fc_between, shown(horizon.p05), shown(horizon.p95)), size = 12f, color = R.color.ink_soft, tabular = true))
                },
            ),
        )
        horizon.probUp?.let {
            addView(ui.text(ui.string(R.string.fc_up_share, Format.share(it)), size = 12f, color = R.color.muted, tabular = true).apply { gravity = Gravity.END }, views.wrap())
        }
    }

    /** "%" or "$": the horizons as returns or as prices from the close. */
    private fun toggle(canPrice: Boolean): View = ui.row(gap = 0).apply {
        background = ui.rounded(R.color.line, radius = 10)
        setPadding(ui.dp(3), ui.dp(3), ui.dp(3), ui.dp(3))
        for ((which, label) in listOf(Show.PERCENT to R.string.fc_unit_percent, Show.PRICE to R.string.fc_unit_price)) {
            if (which == Show.PRICE && !canPrice) continue
            val on = show == which
            addView(
                ui.text(ui.string(label), size = 13f, color = if (on) R.color.ink else R.color.ink_soft, bold = on).apply {
                    gravity = Gravity.CENTER
                    minWidth = ui.dp(40)
                    minHeight = ui.dp(32)
                    background = ui.rounded(if (on) R.color.card else R.color.line, radius = 8)
                    isSelected = on
                    contentDescription = ui.string(if (which == Show.PRICE) R.string.fc_unit_price_spoken else R.string.fc_unit_percent_spoken)
                    if (!on) {
                        ui.tappable(this) {
                            show = which
                            last?.let(::render)
                        }
                    }
                },
                views.wrap(),
            )
        }
    }

    /** What the report itself names as the day's events; the News page has them in full. */
    private fun catalysts(report: ForecastReport): View = ui.card(padding = 14, gap = 0).apply {
        addView(
            ui.row(gap = 12).apply {
                addView(
                    ui.grow(
                        ui.column(gap = 2).apply {
                            addView(
                                ui.text(
                                    ui.context.resources.getQuantityString(R.plurals.fc_events, report.catalysts.size, report.catalysts.size),
                                    bold = true,
                                ),
                            )
                            addView(ui.text(report.catalysts.joinToString(" · ") { it.event }, size = 12f, color = R.color.muted))
                        },
                    ),
                )
                addView(ui.text(ui.string(R.string.fc_see_news), size = 13f, color = R.color.accent, bold = true), views.wrap())
            },
        )
        ui.tappable(this) { go(Tab.NEWS) }
    }

    /** The model, when and by whom it was made and kept, the close it starts from, and its sources. */
    private fun madeWith(report: ForecastReport): View = ui.column(gap = 2).apply {
        setPadding(ui.dp(4), 0, ui.dp(4), 0)
        val made = listOfNotNull(
            report.model,
            Format.easternAt(report.madeAt)?.let { ui.string(R.string.fc_made_at, it) },
            report.keptBy,
        ).joinToString(" · ")
        addView(ui.text(made, size = 12f, color = R.color.muted))
        val from = listOfNotNull(
            report.basePrice?.let { ui.string(R.string.fc_from_close, Format.money(it)) },
            report.confidence?.let { ui.string(R.string.fc_confidence, Format.share(it)) },
        ).joinToString(" · ")
        if (from.isNotEmpty()) addView(ui.text(from, size = 12f, color = R.color.muted))
    }

    private companion object {
        const val SHOW = "forecast_show"
    }
}
