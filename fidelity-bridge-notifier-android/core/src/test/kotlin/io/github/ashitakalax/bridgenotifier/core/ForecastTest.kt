package io.github.ashitakalax.bridgenotifier.core

import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.jsonObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * The status's `forecast` part. The vector is what the trader notifier sends
 * (fidelity_gateway/tests/test_forecast_feed.py checks its feed makes exactly
 * it): the two sides agree on the part's shape through that one file.
 */
class ForecastTest {
    private fun obj(text: String): JsonObject = Json.parseToJsonElement(text).jsonObject

    private val vector: JsonObject = Json.parseToJsonElement(
        javaClass.getResource("/vectors/forecast-part-v1.json")!!.readText(),
    ).jsonObject

    private val forecast: Forecast = Forecast.parse(vector["forecast"] as JsonObject)!!

    @Test
    fun theVectorsCalendarIsTheComingSessions() {
        assertEquals("TQQQ", forecast.symbol)
        assertEquals("2026-12-04", forecast.session)
        val calendar = forecast.calendar!!
        assertEquals("2026-12-04", calendar.session)
        assertEquals(listOf("jobs", "earnings"), calendar.events.map { it.kind })
        val jobs = calendar.events[0]
        assertEquals("Employment Situation jobs report (November 2026)", jobs.event)
        assertEquals("08:30", jobs.timeEt)
        assertTrue(jobs.high)
        // An earnings reaction has no time of its own: its move is the open.
        assertNull(calendar.events[1].timeEt)
        assertEquals("AVGO reported after the previous close; the move lands at the open", calendar.events[1].detail)
        assertFalse(calendar.quiet)
        assertEquals(1, calendar.notes.size)
        assertEquals(listOf("2026-12-07", "2026-12-10"), calendar.ahead.map { it.session })
        assertEquals(listOf("earnings"), calendar.ahead[0].unknown)
        assertEquals(listOf("cpi"), calendar.ahead[1].events.map { it.kind })
        assertNull(forecast.error)
    }

    @Test
    fun theVectorsReportIsInForceForThatSession() {
        val report = forecast.report!!
        assertEquals("2026-12-04", report.session)
        assertEquals("Chronos-2", report.model)
        assertEquals("kept by the forecast service", report.keptBy)
        assertEquals(52.13, report.basePrice!!, 1e-9)
        // Half the 1-day 90% range, as the generator makes it.
        assertEquals(6.5, report.expectedMove!!, 1e-9)
        assertEquals("mean_reverting_range", report.regime)
        assertEquals(listOf("tomorrow", "next_week", "next_month", "next_quarter", "next_year"), report.horizons.map { it.key })
        assertEquals(252, report.horizon("next_year")!!.days)
        val day = report.day!!
        assertEquals(0.1, day.median, 1e-9)
        assertEquals(-6.6, day.p05!!, 1e-9)
        assertEquals(6.4, day.p95!!, 1e-9)
        assertEquals(0.52, day.probUp!!, 1e-9)
        assertEquals(1, day.days)
        // A percent as a price, from the close it starts from.
        assertEquals(52.13 * 1.064, report.price(6.4)!!, 1e-9)
        assertEquals(2, report.catalysts.size)
        assertNull(report.catalysts[1].timeUtc)
        val factor = report.factor!!
        assertEquals("earnings", factor.label)
        assertEquals(1.14, factor.multiplier, 1e-9)
        assertEquals(1260, factor.windowSessions)
        assertEquals(130, factor.classes.getValue("earnings").sessions)
        assertEquals(1.18, factor.classes.getValue("earnings").rawRatio!!, 1e-9)
        assertEquals(listOf("overnight_futures_change_pct", "vxn_level", "vix_level", "us_10y_yield_pct"), report.readings.map { it.field })
        assertEquals("NQ=F since the close", report.readings[0].label)
        assertEquals("change", report.readings[0].kind)
    }

    @Test
    fun aStatusCarriesItAndSaysWhichFundItIsFor() {
        val status = BridgeStatus.parse(obj("""{"engine":null,"trader":null,"forecast":${vector["forecast"]}}"""))
        assertEquals(forecast, status.forecast)
        assertEquals("TQQQ", status.symbol)
        // A listener that sends none: no forecast, and the fund from the book.
        val older = BridgeStatus.parse(obj("""{"book":{"symbol":"RSP","open":[],"closed":[],"today":{}}}"""))
        assertNull(older.forecast)
        assertEquals("RSP", older.symbol)
    }

    @Test
    fun aForecastStillToComeOrNotReadIsSaidNotDropped() {
        val waiting = Forecast.parse(obj("""{"symbol":"TQQQ","session":"2026-12-04","calendar":null,"report":null,"error":null,"errorSince":null}"""))!!
        assertNull(waiting.report)
        assertNull(waiting.calendar)
        val failing = Forecast.parse(
            obj("""{"symbol":"TQQQ","session":null,"calendar":null,"report":null,"error":"The web server did not answer.","errorSince":"2026-12-04T12:01:00Z"}"""),
        )!!
        assertEquals("The web server did not answer.", failing.error)
        assertEquals("2026-12-04T12:01:00Z", failing.errorSince)
    }

    @Test
    fun whatAListenerSendsWrongIsLeftOutNeverAnError() {
        val forecast = Forecast.parse(
            obj(
                """{"symbol":"TQQQ","calendar":{"session":"2026-12-04","events":[{"kind":"cpi"},7,{"event":"FOMC"}],
                "unknown":["earnings",3],"ahead":[{"events":[]},{"session":"2026-12-07"}]},
                "report":{"horizons":[{"key":"next_year","median":5},{"key":"tomorrow"},{"key":"tomorrow","median":0.2},
                {"key":"someday","median":1}],"readings":[{"field":"x","value":1},{"field":"vix_level","label":"VIX","value":18.9}],
                "factor":{"classes":{"fomc":{"sessions":40},"earnings":{"sessions":130,"ratio":1.1}}}}}""",
            ),
        )!!
        val calendar = forecast.calendar!!
        // An event without its name, and anything not an object, is left out; a missing impact reads medium.
        assertEquals(listOf("FOMC"), calendar.events.map { it.event })
        assertEquals("medium", calendar.events[0].impact)
        assertEquals("other", calendar.events[0].kind)
        assertEquals(listOf("earnings"), calendar.unknown)
        assertEquals(listOf("2026-12-07"), calendar.ahead.map { it.session })
        val report = forecast.report!!
        // In their order, a horizon this app does not know last; one without a median left out.
        assertEquals(listOf("tomorrow", "next_year", "someday"), report.horizons.map { it.key })
        assertEquals("unnamed model", report.model)
        assertEquals(listOf("vix_level"), report.readings.map { it.field })
        assertEquals(setOf("earnings"), report.factor!!.classes.keys)
        assertEquals(1.0, report.factor!!.multiplier, 1e-9)
        assertNull(report.price(1.0)) // no close to start from
    }

    @Test
    fun aDayWithNothingScheduledIsQuietOnlyWhenEveryCalendarCanSaySo() {
        val known = ForecastCalendar.parse(obj("""{"session":"2026-12-08","events":[],"unknown":[]}"""))!!
        val unknown = ForecastCalendar.parse(obj("""{"session":"2026-12-08","events":[],"unknown":["earnings"]}"""))!!
        assertTrue(known.quiet)
        assertFalse(unknown.quiet)
    }

    @Test
    fun thePagesShowTheAccountsOwnForecastElseOneForItsFundElseAny() {
        fun sent(symbol: String) = Forecast(symbol, "2026-12-04", null, null, null, null)
        val tqqq = "alpaca-1" to sent("TQQQ")
        val rsp = "alpaca-2" to sent("RSP")
        assertEquals(tqqq, Forecasts.pick("alpaca-1", "TQQQ", listOf(rsp, tqqq)))
        // The Fidelity account sends none: another account's for its fund.
        assertEquals(rsp, Forecasts.pick("fidelity", "RSP", listOf(tqqq, rsp)))
        assertEquals(rsp, Forecasts.pick("fidelity", "rsp", listOf(tqqq, rsp)))
        // None for its fund: the first any account sends.
        assertEquals(tqqq, Forecasts.pick("fidelity", "SPY", listOf(tqqq, rsp)))
        assertEquals(tqqq, Forecasts.pick("fidelity", null, listOf(tqqq, rsp)))
        assertNull(Forecasts.pick("fidelity", "TQQQ", emptyList()))
        assertNotNull(Forecasts.pick(null, null, listOf(rsp)))
    }
}
