package io.github.ashitakalax.bridgenotifier.core

import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.jsonObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * The status's `algorithm` part. The vector is what the trader notifier sends
 * (fidelity_gateway/tests/test_algorithm_feed.py checks its feed makes exactly
 * it): the two sides agree on the part's shape through that one file.
 */
class AlgorithmTest {
    private fun obj(text: String): JsonObject = Json.parseToJsonElement(text).jsonObject

    private val vector: JsonObject = Json.parseToJsonElement(
        javaClass.getResource("/vectors/algorithm-part-v1.json")!!.readText(),
    ).jsonObject

    @Test
    fun theVectorNamesWhatTradesAndWhy() {
        val algorithm = Algorithm.parse(vector["algorithm"] as JsonObject)!!
        assertEquals("Forecast Window, TQQQ", algorithm.name)
        assertEquals("forecast_window", algorithm.strategyId)
        assertEquals("buys each 0.2% dip, sells each lot at +20%", algorithm.summary)
        assertEquals("Paper trial of forecast-window-tqqq-61f9cf-0", algorithm.reason)
        assertEquals("2026-12-15T06:43:05.273519+00:00", algorithm.changedAt)
        assertTrue(algorithm.switched)
        assertFalse(algorithm.reported)
        assertNull(algorithm.error)
    }

    @Test
    fun theStatusCarriesIt() {
        val status = BridgeStatus.parse(obj("""{"algorithm": ${vector["algorithm"]}}"""))
        assertEquals("Forecast Window, TQQQ", status.algorithm?.name)
    }

    @Test
    fun aListenerThatRelaysNoneLeavesItNull() {
        assertNull(BridgeStatus.parse(obj("""{"engine": null}""")).algorithm)
        assertNull(Algorithm.parse(obj("""{"summary": "no name"}""")))
    }

    @Test
    fun theConfigsOwnIsNotASwitch() {
        val algorithm = Algorithm.parse(obj("""{"strategyId": "ultimate", "source": "config"}"""))!!
        assertEquals("ultimate", algorithm.name)
        assertFalse(algorithm.switched)
        assertNull(algorithm.changedAt)
    }
}
