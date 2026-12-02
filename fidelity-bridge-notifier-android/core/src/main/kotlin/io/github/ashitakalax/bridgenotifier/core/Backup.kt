package io.github.ashitakalax.bridgenotifier.core

import java.security.GeneralSecurityException
import java.security.MessageDigest
import java.security.SecureRandom
import java.time.Instant
import java.time.format.DateTimeParseException
import java.time.temporal.ChronoUnit
import java.util.Base64
import javax.crypto.Cipher
import javax.crypto.SecretKeyFactory
import javax.crypto.spec.GCMParameterSpec
import javax.crypto.spec.PBEKeySpec
import javax.crypto.spec.SecretKeySpec
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.put

/**
 * The accounts as kept where uninstalling the app does not reach: each
 * listener's address and key, the name and broker its hello gave, and what
 * it notifies about. Nothing else: no history, no Activity, no place in a
 * listener's stream, no "Mute 1 h". An app restored from it starts as if
 * each account had just been added. Android's own backup keeps this text as
 * it is, and only where that backup is end-to-end encrypted. The backup file
 * keeps it sealed with a passphrase ([BackupFile]).
 */
object AccountBackup {
    const val FORMAT = "fidelity-bridge-notifier-accounts/v1"

    fun encode(accounts: List<Account>): String = buildJsonObject {
        put("format", FORMAT)
        put("accounts", Accounts.toJson(accounts.map { it.copy(mutedUntil = null) }))
    }.toString()

    /** What [encode] wrote; empty for anything else. */
    fun decode(text: String?): List<Account> {
        val obj = text?.let(::parseObject) ?: return emptyList()
        if (obj.string("format") != FORMAT) return emptyList()
        return Accounts.fromJson(obj["accounts"] as? JsonArray)
    }

    /**
     * Alike for two lists the backups would keep alike, so a change they
     * do not keep (a "Mute 1 h") writes nothing again.
     */
    fun fingerprint(accounts: List<Account>): String =
        MessageDigest.getInstance("SHA-256").digest(encode(accounts).toByteArray(Charsets.UTF_8)).toHex()

    /**
     * What an app holding [current] takes from a restore of [kept]: all of
     * it into an app with no account yet (just installed), nothing into one
     * that has its own. Null for nothing.
     */
    fun restore(current: List<Account>, kept: List<Account>): List<Account>? =
        kept.takeIf { current.isEmpty() && it.isNotEmpty() }
}

/**
 * The backup file: [AccountBackup]'s text sealed with a passphrase. It is for
 * the reinstalls Android's own backup cannot restore: an app signed with
 * another key (a debug build), another phone, a phone whose backup is off.
 *
 * The passphrase makes a 256-bit key (PBKDF2-HMAC-SHA256, [ITERATIONS]
 * rounds over a random salt). AES-256-GCM seals the accounts with a fresh
 * nonce each time, and its tag covers the plain header too, so neither the
 * accounts nor what the header says about them can be changed unnoticed. The
 * app keeps the key, never the passphrase, to write the file again whenever
 * an account changes.
 */
object BackupFile {
    const val FORMAT = "fidelity-bridge-notifier-backup/v1"

    /** OWASP's count for PBKDF2-HMAC-SHA256 (2023): about a second on a phone, once per restore. */
    const val ITERATIONS = 600_000

    /** The shortest passphrase a new file takes: the file may sit where other apps or a computer read it. */
    const val MIN_PASSPHRASE = 8

    const val SUGGESTED_NAME = "bridge-notifier-backup.json"

    /** A file larger than this is not this app's (a few kB hold many accounts). */
    const val MAX_BYTES = 1_000_000

    private const val KDF = "PBKDF2WithHmacSHA256"
    private const val CIPHER = "AES/GCM/NoPadding"
    private const val ABOUT =
        "Bridge Notifier's accounts, sealed with the passphrase chosen for this file. Restore them on the app's Connect page."
    private const val SALT_BYTES = 16
    private const val NONCE_BYTES = 12
    private const val KEY_BYTES = 32
    private const val TAG_BITS = 128

    /** More rounds than this app ever asks for: refused rather than ground through for minutes. */
    private const val MAX_ITERATIONS = 10_000_000

    private val random = SecureRandom()
    private val pretty = Json { prettyPrint = true }

    /** The key a passphrase made, with the salt and rounds that made it. */
    class Key internal constructor(salt: ByteArray, val iterations: Int, secret: ByteArray) {
        private val saltBytes = salt.copyOf()
        internal val secret: ByteArray = secret.copyOf()

        val salt: ByteArray get() = saltBytes.copyOf()

        /** For the app's own settings, which keep it to write the file again. */
        fun encode(): String = buildJsonObject {
            put("iterations", iterations)
            put("salt", b64(saltBytes))
            put("secret", b64(secret))
        }.toString()

        override fun equals(other: Any?): Boolean = other is Key && other.iterations == iterations &&
            other.saltBytes.contentEquals(saltBytes) && other.secret.contentEquals(secret)

        override fun hashCode(): Int = 31 * saltBytes.contentHashCode() + iterations

        // Never the secret, wherever a key ends up printed.
        override fun toString(): String = "BackupFile.Key(iterations=$iterations)"

        companion object {
            /** What [encode] wrote; null for anything else. */
            fun decode(text: String?): Key? {
                val obj = text?.let(::parseObject) ?: return null
                val iterations = obj.long("iterations")?.takeIf { it in 1..MAX_ITERATIONS }?.toInt() ?: return null
                val salt = obj.string("salt")?.let(::unb64)?.takeIf { it.size in SALT_BYTES..64 } ?: return null
                val secret = obj.string("secret")?.let(::unb64)?.takeIf { it.size == KEY_BYTES } ?: return null
                return Key(salt, iterations, secret)
            }
        }
    }

    /** A backup file as read: what its header says, before a passphrase opens it. */
    class Sealed internal constructor(
        val savedAt: Instant,
        /** How many accounts it holds. */
        val count: Int,
        internal val salt: ByteArray,
        internal val iterations: Int,
        internal val nonce: ByteArray,
        internal val data: ByteArray,
        internal val header: ByteArray,
    )

    /** The key [passphrase] makes: a new file's, with a new salt, unless [salt] and [iterations] say whose. */
    fun derive(passphrase: CharArray, salt: ByteArray = bytes(SALT_BYTES), iterations: Int = ITERATIONS): Key {
        require(passphrase.isNotEmpty()) { "no passphrase" }
        require(iterations in 1..MAX_ITERATIONS) { "rounds out of range: $iterations" }
        val spec = PBEKeySpec(passphrase, salt, iterations, KEY_BYTES * 8)
        try {
            return Key(salt, iterations, SecretKeyFactory.getInstance(KDF).generateSecret(spec).encoded)
        } finally {
            spec.clearPassword()
        }
    }

    /** The key [passphrase] makes for [file]: with its own salt and rounds. */
    fun keyFor(file: Sealed, passphrase: CharArray): Key = derive(passphrase, file.salt, file.iterations)

    /** [accounts] sealed with [key], as the file's whole text. A fresh nonce unless one is given (for tests). */
    fun seal(accounts: List<Account>, key: Key, savedAt: Instant, nonce: ByteArray = bytes(NONCE_BYTES)): String {
        require(nonce.size == NONCE_BYTES) { "a GCM nonce is $NONCE_BYTES bytes" }
        val saved = savedAt.truncatedTo(ChronoUnit.SECONDS).toString()
        val salt = b64(key.salt)
        val cipher = Cipher.getInstance(CIPHER)
        cipher.init(Cipher.ENCRYPT_MODE, SecretKeySpec(key.secret, "AES"), GCMParameterSpec(TAG_BITS, nonce))
        cipher.updateAAD(header(saved, accounts.size, key.iterations, salt))
        val sealed = cipher.doFinal(AccountBackup.encode(accounts).toByteArray(Charsets.UTF_8))
        val file = buildJsonObject {
            put("format", FORMAT)
            put("about", ABOUT)
            put("savedAt", saved)
            put("accounts", accounts.size)
            put("kdf", KDF)
            put("iterations", key.iterations)
            put("salt", salt)
            put("cipher", CIPHER)
            put("nonce", b64(nonce))
            put("sealed", b64(sealed))
        }
        return pretty.encodeToString(JsonObject.serializer(), file) + "\n"
    }

    /** What the file's header says, or null when [text] is not a backup file this app can open. */
    fun read(text: String): Sealed? {
        val obj = parseObject(text) ?: return null
        if (obj.string("format") != FORMAT || obj.string("kdf") != KDF || obj.string("cipher") != CIPHER) return null
        val saved = obj.string("savedAt") ?: return null
        val savedAt = try {
            Instant.parse(saved)
        } catch (_: DateTimeParseException) {
            return null
        }
        val count = obj.long("accounts")?.takeIf { it in 0..10_000 }?.toInt() ?: return null
        val iterations = obj.long("iterations")?.takeIf { it in 1..MAX_ITERATIONS }?.toInt() ?: return null
        val saltText = obj.string("salt") ?: return null
        val salt = unb64(saltText)?.takeIf { it.size in SALT_BYTES..64 } ?: return null
        val nonce = obj.string("nonce")?.let(::unb64)?.takeIf { it.size == NONCE_BYTES } ?: return null
        val data = obj.string("sealed")?.let(::unb64)?.takeIf { it.size > TAG_BITS / 8 } ?: return null
        return Sealed(savedAt, count, salt, iterations, nonce, data, header(saved, count, iterations, saltText))
    }

    /** The accounts in [file], or null when [key] is not its passphrase's or the file was changed. */
    fun open(file: Sealed, key: Key): List<Account>? {
        val plain = try {
            val cipher = Cipher.getInstance(CIPHER)
            cipher.init(Cipher.DECRYPT_MODE, SecretKeySpec(key.secret, "AES"), GCMParameterSpec(TAG_BITS, file.nonce))
            cipher.updateAAD(file.header)
            cipher.doFinal(file.data)
        } catch (_: GeneralSecurityException) {
            return null
        }
        return AccountBackup.decode(String(plain, Charsets.UTF_8)).takeIf { it.isNotEmpty() }
    }

    /** What the tag covers besides the accounts: the header, as the file spells it. */
    private fun header(savedAt: String, count: Int, iterations: Int, salt: String): ByteArray =
        listOf(FORMAT, savedAt, count.toString(), KDF, iterations.toString(), salt, CIPHER)
            .joinToString("\n")
            .toByteArray(Charsets.UTF_8)

    private fun bytes(size: Int): ByteArray = ByteArray(size).also(random::nextBytes)

    private fun b64(bytes: ByteArray): String = Base64.getEncoder().encodeToString(bytes)

    private fun unb64(text: String): ByteArray? = try {
        Base64.getDecoder().decode(text)
    } catch (_: IllegalArgumentException) {
        null
    }
}
