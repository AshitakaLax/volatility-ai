package io.github.ashitakalax.bridgenotifier.core

import java.time.Instant
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * The accounts as kept outside the app: Android's backup's text and the
 * passphrase-sealed backup file. The vector, backup-file-v1.json, was
 * sealed by an independent implementation (Python's `cryptography`,
 * written from BackupFile's description) with the passphrase
 * "correct horse battery staple" and 1,000 rounds. Every later version of
 * the app must still open it: it is what a phone's saved file looks like.
 */
class BackupTest {
    private val vector = javaClass.getResource("/vectors/backup-file-v1.json")!!.readText()
    private val passphrase = "correct horse battery staple"

    private val fidelity = Account(
        id = "a1",
        url = "ws://192.168.1.10:8766/notifications",
        apiKey = "example-fidelity-notify-key-0123456789",
        label = "Fidelity (real money)",
        broker = Broker.FIDELITY,
        paper = false,
        mutedKinds = setOf("heartbeat", "session"),
    )
    private val alpaca = Account(
        id = "a2",
        url = "ws://192.168.1.10:8767/notifications/paper-ultimate",
        apiKey = "example-alpaca-notifier-key-0123456789",
        label = "Ultimate (paper)",
        broker = Broker.ALPACA,
        paper = true,
        summary = true,
    )

    /** A key quick to make: the rounds are the file's to say, and tests need not wait for 600,000. */
    private fun quickKey(words: String = passphrase) = BackupFile.derive(words.toCharArray(), iterations = 1_000)

    @Test
    fun theVectorOpensWithItsPassphrase() {
        val file = BackupFile.read(vector)!!
        assertEquals(Instant.parse("2026-12-02T15:04:05Z"), file.savedAt)
        assertEquals(2, file.count)
        assertEquals(listOf(fidelity, alpaca), BackupFile.open(file, BackupFile.keyFor(file, passphrase.toCharArray())))
    }

    @Test
    fun anyOtherPassphraseOpensNothing() {
        val file = BackupFile.read(vector)!!
        assertNull(BackupFile.open(file, BackupFile.keyFor(file, "correct horse battery stapler".toCharArray())))
        assertNull(BackupFile.open(file, BackupFile.keyFor(file, "Correct horse battery staple".toCharArray())))
        // The right passphrase with another file's salt is another key.
        assertNull(BackupFile.open(file, quickKey()))
    }

    @Test
    fun whatTheHeaderSaysCannotBeChangedUnnoticed() {
        val key = BackupFile.keyFor(BackupFile.read(vector)!!, passphrase.toCharArray())
        val changed = listOf(
            vector.replace("\"accounts\": 2", "\"accounts\": 3"),
            vector.replace("2026-12-02T15:04:05Z", "2026-12-03T15:04:05Z"),
        )
        for (text in changed) {
            val file = BackupFile.read(text)!!
            assertNull(text, BackupFile.open(file, key))
        }
        // A byte of the sealed accounts changed.
        val sealed = Regex("\"sealed\": \"(.)").find(vector)!!.groups[1]!!
        val flipped = vector.replaceRange(sealed.range, if (sealed.value == "A") "B" else "A")
        assertNull(BackupFile.open(BackupFile.read(flipped)!!, key))
    }

    @Test
    fun aFileSealedHereOpensAgainAndEachWritingIsSealedAfresh() {
        val key = quickKey()
        val at = Instant.parse("2026-12-02T10:14:00.789Z")
        val first = BackupFile.seal(listOf(fidelity, alpaca), key, at)
        val second = BackupFile.seal(listOf(fidelity, alpaca), key, at)
        // A fresh nonce each time: the same accounts never seal to the same text.
        assertNotEquals(first, second)
        for (text in listOf(first, second)) {
            val file = BackupFile.read(text)!!
            assertEquals(Instant.parse("2026-12-02T10:14:00Z"), file.savedAt)
            assertEquals(2, file.count)
            assertEquals(listOf(fidelity, alpaca), BackupFile.open(file, BackupFile.keyFor(file, passphrase.toCharArray())))
        }
        // A person who finds the file is told what it is; the keys are nowhere in it.
        assertTrue("Restore them on the app's Connect page" in first)
        assertFalse(fidelity.apiKey in first)
        assertFalse(alpaca.url in first)
    }

    @Test
    fun aNewFileIsMadeWithOwaspsRounds() {
        val key = BackupFile.derive("a passphrase long enough".toCharArray())
        assertEquals(600_000, key.iterations)
        assertEquals(16, key.salt.size)
        val text = BackupFile.seal(listOf(alpaca), key, Instant.parse("2026-12-02T10:14:00Z"))
        assertTrue("\"iterations\": 600000" in text)
        val file = BackupFile.read(text)!!
        assertEquals(listOf(alpaca), BackupFile.open(file, key))
    }

    @Test
    fun aPassphraseBeyondAsciiWorksToo() {
        val key = quickKey("pässwörd 🔑 très long")
        val file = BackupFile.read(BackupFile.seal(listOf(fidelity), key, Instant.EPOCH))!!
        assertEquals(listOf(fidelity), BackupFile.open(file, BackupFile.keyFor(file, "pässwörd 🔑 très long".toCharArray())))
        assertNull(BackupFile.open(file, BackupFile.keyFor(file, "passwort 🔑 très long".toCharArray())))
        assertThrows(IllegalArgumentException::class.java) { BackupFile.derive(CharArray(0)) }
    }

    @Test
    fun whatIsNotABackupFileIsNotRead() {
        for (text in listOf(
            "",
            "not json",
            "[]",
            """{"format":"something-else/v1"}""",
            vector.replace("fidelity-bridge-notifier-backup/v1", "fidelity-bridge-notifier-backup/v2"),
            vector.replace("PBKDF2WithHmacSHA256", "PBKDF2WithHmacSHA1"),
            vector.replace("AES/GCM/NoPadding", "AES/CBC/PKCS5Padding"),
            vector.replace("2026-12-02T15:04:05Z", "yesterday"),
            vector.replace("\"iterations\": 1000", "\"iterations\": 0"),
            vector.replace("\"iterations\": 1000", "\"iterations\": 2000000000"),
            vector.replace("\"iterations\": 1000", "\"iterations\": \"1000\""),
            vector.replace("ZGVmZ2hpamtsbW5v", "ZGVmZ2hp"), // a 6-byte nonce
            vector.replace("AAECAwQFBgcICQoLDA0ODw==", "not base64!"),
            Accounts.encode(listOf(fidelity)), // the app's own settings are not a backup
        )) {
            assertNull(text, BackupFile.read(text))
        }
    }

    @Test
    fun theAppKeepsTheKeyNeverThePassphrase() {
        val key = quickKey()
        val kept = key.encode()
        assertFalse(passphrase in kept)
        assertEquals(key, BackupFile.Key.decode(kept))
        // Printed anywhere, a key shows nothing of its secret.
        assertEquals("BackupFile.Key(iterations=1000)", key.toString())
        // A file sealed with the kept key opens with the passphrase.
        val file = BackupFile.read(BackupFile.seal(listOf(alpaca), BackupFile.Key.decode(kept)!!, Instant.EPOCH))!!
        assertEquals(listOf(alpaca), BackupFile.open(file, BackupFile.keyFor(file, passphrase.toCharArray())))
        for (text in listOf(null, "", "{}", """{"iterations":1000,"salt":"AAECAwQFBgcICQoLDA0ODw==","secret":"c2hvcnQ="}""")) {
            assertNull(text, BackupFile.Key.decode(text))
        }
    }

    @Test
    fun theBackupsKeepTheAccountsButNotAMomentaryMute() {
        val muted = alpaca.copy(mutedUntil = 1_800_000_000_000)
        val text = AccountBackup.encode(listOf(fidelity, muted))
        assertFalse("mutedUntil" in text)
        assertEquals(listOf(fidelity, alpaca), AccountBackup.decode(text))
        // "Mute 1 h" is no change to keep; a new name is.
        assertEquals(AccountBackup.fingerprint(listOf(fidelity, alpaca)), AccountBackup.fingerprint(listOf(fidelity, muted)))
        assertNotEquals(
            AccountBackup.fingerprint(listOf(fidelity, alpaca)),
            AccountBackup.fingerprint(listOf(fidelity, alpaca.copy(label = "Ultimate (real money)"))),
        )
        // Not the accounts' own format: nothing.
        assertEquals(emptyList<Account>(), AccountBackup.decode(Accounts.encode(listOf(fidelity))))
        assertEquals(emptyList<Account>(), AccountBackup.decode(null))
        assertEquals(emptyList<Account>(), AccountBackup.decode("{"))
    }

    @Test
    fun aRestoreFillsOnlyAnAppWithNoAccountsOfItsOwn() {
        assertEquals(listOf(alpaca), AccountBackup.restore(emptyList(), listOf(alpaca)))
        assertNull(AccountBackup.restore(listOf(fidelity), listOf(alpaca)))
        assertNull(AccountBackup.restore(emptyList(), emptyList()))
        assertNotNull(AccountBackup.restore(emptyList(), AccountBackup.decode(AccountBackup.encode(listOf(fidelity)))))
    }
}
