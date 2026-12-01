package io.github.ashitakalax.bridgenotifier

import android.annotation.SuppressLint
import android.graphics.Canvas
import android.graphics.Paint
import android.view.View
import android.view.ViewGroup
import android.widget.LinearLayout
import android.widget.TextView
import io.github.ashitakalax.bridgenotifier.core.Account
import io.github.ashitakalax.bridgenotifier.core.Forecast
import io.github.ashitakalax.bridgenotifier.core.Forecasts
import io.github.ashitakalax.bridgenotifier.core.HorizonForecast
import io.github.ashitakalax.bridgenotifier.core.Reading
import java.util.Locale
import kotlin.math.abs
import kotlin.math.max

/** The forecast the News and Forecast pages show, and the account whose listener sent it. */
data class ShownForecast(
    val account: Account,
    val state: MonitorState.AccountState,
    val forecast: Forecast,
    /** Sent by the account shown itself, not borrowed from another for its fund. */
    val own: Boolean,
)

/**
 * The account shown's own forecast; else one another account sends for its
 * fund; else the first any sends (Forecasts.pick). A Fidelity bridge sends
 * none, so a Fidelity account shows its fund's from the trader notifier.
 */
fun MonitorState.Snapshot.shownForecast(): ShownForecast? {
    val sent = accounts.mapNotNull { each -> stateOf(each.id).status.forecast?.let { each.id to it } }
    val (id, forecast) = Forecasts.pick(account?.id, status.symbol, sent) ?: return null
    val from = accounts.firstOrNull { it.id == id } ?: return null
    return ShownForecast(from, stateOf(id), forecast, own = id == account?.id)
}

/** What the News and Forecast pages are drawn from, beyond Ui's blocks. */
class ForecastViews(private val ui: Ui, private val prefs: Prefs) {
    /** "● Live", or "● Last heard 4 minutes ago", and whose listener it came from when borrowed. */
    fun freshness(view: TextView, shown: ShownForecast) {
        val (fresh, color) = Verdict.freshness(ui, shown.state, prefs.heardAt(shown.account.id))
        val line = if (shown.own) fresh else ui.string(R.string.fc_via, fresh, shown.account.name)
        view.text = ui.string(R.string.fresh_dot, line)
        view.setTextColor(ui.color(color))
    }

    /** The last refresh failed: since when, and why. What was read before still shows below it. */
    fun failure(forecast: Forecast): View? {
        val error = forecast.error ?: return null
        val since = forecast.errorSince?.let(Format::clockTime)
        return ui.column(gap = 2).apply {
            background = ui.rounded(R.color.status_warn_soft, radius = 12)
            setPadding(ui.dp(14), ui.dp(10), ui.dp(14), ui.dp(10))
            addView(
                ui.text(
                    if (since != null) ui.string(R.string.fc_failing_since, since) else ui.string(R.string.fc_failing),
                    size = 13f,
                    color = R.color.status_warn,
                    bold = true,
                ),
            )
            addView(ui.text(error, size = 12f, color = R.color.ink_soft))
        }
    }

    /** "Today · Fri, Dec 4", "Tomorrow · Sat, Dec 5", or the date alone further off. */
    fun dayTitle(session: String?): String {
        val date = Format.sessionDate(session) ?: return session.orEmpty()
        val near = Format.sessionWhen(session)?.takeIf { it == "Today" || it == "Tomorrow" }
        return if (near != null) "$near · $date" else date
    }

    /** What no calendar can say yet, other than earnings: "the FOMC", "CPI, jobs, PPI and PCE". */
    fun unknownNames(kinds: List<String>): String? = kinds.mapNotNull {
        when (it) {
            "fomc" -> ui.string(R.string.unknown_fomc)
            "macro" -> ui.string(R.string.unknown_macro)
            else -> null
        }
    }.takeIf { it.isNotEmpty() }?.joinToString(" and ")

    /** A card that says there is nothing to show yet, and why. */
    fun empty(title: String, body: String, onClick: (() -> Unit)? = null): View = ui.card(padding = 18, gap = 6).apply {
        addView(ui.text(title, size = 17f, bold = true))
        addView(ui.text(body, color = R.color.ink_soft))
        onClick?.let { ui.tappable(this, it) }
    }

    /** A small rounded label in its own colours. */
    fun pill(value: String, fill: Int, ink: Int): TextView = ui.text(value, size = 11f, color = ink, bold = true).apply {
        setPadding(ui.dp(8), ui.dp(2), ui.dp(8), ui.dp(2))
        background = ui.rounded(fill, radius = 8)
    }

    /** "Inflation · high impact": what kind of event, and how much it moves the index. */
    fun impactPill(kind: String, impact: String): TextView {
        val (fill, ink) = when (impact) {
            "high" -> R.color.status_warn_soft to R.color.status_warn
            "low" -> R.color.line to R.color.ink_soft
            else -> R.color.accent_soft to R.color.accent
        }
        return pill(ui.string(R.string.event_pill, kind(kind), impactWord(impact)), fill, ink)
    }

    fun kind(kind: String): String = ui.string(
        when (kind) {
            "fomc" -> R.string.kind_fomc
            "earnings" -> R.string.kind_earnings
            "cpi", "ppi", "pce" -> R.string.kind_inflation
            "jobs" -> R.string.kind_jobs
            else -> R.string.kind_other
        },
    )

    fun impactWord(impact: String): String = ui.string(
        when (impact) {
            "high" -> R.string.impact_high
            "low" -> R.string.impact_low
            else -> R.string.impact_medium
        },
    )

    /** A report's signal words as a reader says them: "Mean-reverting range". */
    fun words(raw: String?): String = raw?.let { WORDS[it] ?: it.replace('_', ' ').replaceFirstChar(Char::uppercase) } ?: "—"

    /** A market reading as it reads: +0.42% for a move, 27.30 for a level, 4.12% for a yield. */
    fun reading(reading: Reading): String = when (reading.kind) {
        "change" -> Format.signedPercent(reading.value)
        "percent" -> Format.plainPercent(reading.value)
        else -> String.format(Locale.US, "%.2f", reading.value)
    }

    /** A horizon's name: 1 day, 1 week, ... */
    fun horizonName(horizon: HorizonForecast): String = when (horizon.key) {
        "tomorrow" -> ui.string(R.string.h_day)
        "next_week" -> ui.string(R.string.h_week)
        "next_month" -> ui.string(R.string.h_month)
        "next_quarter" -> ui.string(R.string.h_quarter)
        "next_year" -> ui.string(R.string.h_year)
        else -> horizon.label ?: horizon.key.replace('_', ' ')
    }

    fun rule(): View = View(ui.context).apply {
        setBackgroundColor(ui.color(R.color.line))
        layoutParams = LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ui.dp(1))
    }

    /** Its own width, in a row or a column: a pill or a figure, never stretched. */
    fun wrap(): LinearLayout.LayoutParams =
        LinearLayout.LayoutParams(ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT)

    private companion object {
        val WORDS = mapOf(
            "mean_reverting_range" to "Mean-reverting range",
            "low_vol_uptrend" to "Low-volatility uptrend",
            "high_vol_downtrend" to "High-volatility downtrend",
            "breakout_expansion" to "Breakout",
            "event_driven" to "Event-driven",
            "bearish_tail" to "Bearish tail",
            "bullish_tail" to "Bullish tail",
        )
    }
}

/**
 * One horizon's range as a bar about zero: the 90% of its scenarios shaded,
 * the middle half solid, the median a line across it. The scale is the same
 * either side of zero, so a lopsided day looks lopsided.
 */
@SuppressLint("ViewConstructor")
class RangeBar(private val ui: Ui) : View(ui.context) {
    var horizon: HorizonForecast? = null
        set(value) {
            field = value
            contentDescription = value?.let(::describe)
            invalidate()
        }

    private val track = paint(R.color.track)
    private val wide = paint(R.color.accent).apply { alpha = 80 }
    private val middle = paint(R.color.accent_fill)
    private val median = paint(R.color.ink)
    private val zero = paint(R.color.line_strong)

    override fun onMeasure(widthMeasureSpec: Int, heightMeasureSpec: Int) {
        setMeasuredDimension(MeasureSpec.getSize(widthMeasureSpec), resolveSize(ui.dp(28), heightMeasureSpec))
    }

    override fun onDraw(canvas: Canvas) {
        super.onDraw(canvas)
        val day = horizon ?: return
        val low = day.p05 ?: return
        val high = day.p95 ?: return
        val reach = max(max(abs(low), abs(high)), 1e-9) * 1.08
        val w = width.toFloat()
        fun x(value: Double): Float = ((value + reach) / (2 * reach) * w).toFloat()
        val bar = ui.dp(12).toFloat()
        val top = (height - bar) / 2
        val bottom = top + bar
        val round = bar / 2
        canvas.drawRoundRect(0f, top, w, bottom, round, round, track)
        canvas.drawRoundRect(x(low), top, x(high), bottom, round, round, wide)
        val p25 = day.p25
        val p75 = day.p75
        if (p25 != null && p75 != null) canvas.drawRoundRect(x(p25), top, x(p75), bottom, round, round, middle)
        val half = ui.dp(1).toFloat() / 2
        canvas.drawRect(x(0.0) - half, 0f, x(0.0) + half, height.toFloat(), zero)
        val line = ui.dp(2).toFloat() / 2
        canvas.drawRect(x(day.median) - line, top - ui.dp(4), x(day.median) + line, bottom + ui.dp(4), median)
    }

    private fun describe(day: HorizonForecast): String = ui.string(
        R.string.range_description,
        Format.signedPercent(day.median),
        day.p25?.let(Format::signedPercent) ?: "?",
        day.p75?.let(Format::signedPercent) ?: "?",
        day.p05?.let(Format::signedPercent) ?: "?",
        day.p95?.let(Format::signedPercent) ?: "?",
    )

    private fun paint(color: Int) = Paint(Paint.ANTI_ALIAS_FLAG).apply { this.color = ui.color(color) }
}
