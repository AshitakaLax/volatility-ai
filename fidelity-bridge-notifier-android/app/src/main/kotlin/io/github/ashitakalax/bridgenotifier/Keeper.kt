package io.github.ashitakalax.bridgenotifier

import android.app.backup.BackupManager
import android.content.Context
import android.net.Uri
import android.os.Handler
import android.os.Looper
import android.provider.OpenableColumns
import io.github.ashitakalax.bridgenotifier.core.Account
import io.github.ashitakalax.bridgenotifier.core.AccountBackup
import io.github.ashitakalax.bridgenotifier.core.BackupFile
import java.io.FileNotFoundException
import java.time.Instant
import java.util.concurrent.Executors

/** The backup file the app keeps written: the document chosen for it, its name, the key its passphrase made. */
data class KeptFile(val uri: String, val name: String, val key: BackupFile.Key)

/**
 * Keeps the accounts where uninstalling the app does not reach (README,
 * "Reinstalling"). Android's own backup (AccountsBackupAgent) is told
 * when they change and takes them on its next pass. The backup file, if one
 * is kept, is written again then, on a thread of its own: one writing after
 * another, each with the accounts as they were when they changed.
 */
object Keeper {
    private val writer = Executors.newSingleThreadExecutor { task ->
        Thread(task, "backup-file").apply { isDaemon = true }
    }
    private val main = Handler(Looper.getMainLooper())

    /**
     * The accounts went from [before] to [accounts] (Prefs.accounts). A
     * change neither backup keeps (a "Mute 1 h") is nothing to either. With
     * no account left, the file keeps the last ones: it is a backup.
     */
    fun changed(
        context: Context,
        before: List<Account>,
        accounts: List<Account>,
        file: KeptFile?,
        writtenHash: String?,
        failing: Boolean,
    ) {
        val hash = AccountBackup.fingerprint(accounts)
        if (hash != AccountBackup.fingerprint(before)) BackupManager(context).dataChanged()
        if (file == null || accounts.isEmpty()) return
        // Unless the file already holds them.
        if (hash == writtenHash && !failing) return
        write(context.applicationContext, file, accounts, hash)
    }

    /**
     * The app is in sight. Android's backup is told the accounts may have
     * changed: an app updated from a version that never kept them has never
     * said so. The backup file is written again if it does not hold the
     * accounts as they are, and otherwise checked to be still there.
     */
    fun refresh(context: Context) {
        val prefs = Prefs(context)
        val accounts = prefs.accounts
        if (accounts.isEmpty()) return
        BackupManager(context).dataChanged()
        val file = prefs.keptFile ?: return
        val app = context.applicationContext
        val hash = AccountBackup.fingerprint(accounts)
        if (hash != prefs.keptHash || prefs.keptError != null) return write(app, file, accounts, hash)
        writer.execute {
            val found = runCatching { displayName(app, Uri.parse(file.uri)) ?: throw FileNotFoundException() }
            main.post {
                val now = Prefs(app)
                if (now.keptFile?.uri != file.uri) return@post
                found.onSuccess(now::keptFound).onFailure { now.keptFailed(problem(app, it)) }
                MonitorState.update { it }
            }
        }
    }

    /** [accounts] sealed into [file] now; [done] hears why that failed, or null. */
    fun write(app: Context, file: KeptFile, accounts: List<Account>, hash: String, done: ((String?) -> Unit)? = null) {
        writer.execute {
            val problem = try {
                val text = BackupFile.seal(accounts, file.key, Instant.now())
                val out = app.contentResolver.openOutputStream(Uri.parse(file.uri), "wt") ?: throw FileNotFoundException()
                out.use { it.write(text.toByteArray(Charsets.UTF_8)) }
                null
            } catch (e: Exception) {
                problem(app, e)
            }
            main.post {
                val prefs = Prefs(app)
                // Unless it was stopped or another chosen meanwhile: then this was for no file kept now.
                if (prefs.keptFile?.uri == file.uri) {
                    if (problem == null) prefs.keptWritten(hash, System.currentTimeMillis()) else prefs.keptFailed(problem)
                    MonitorState.update { it }
                }
                done?.invoke(problem)
            }
        }
    }

    /** The document's name as its provider says it now: null if it says none, thrown if it is gone. */
    fun displayName(context: Context, uri: Uri): String? =
        context.contentResolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)?.use { cursor ->
            if (!cursor.moveToFirst()) throw FileNotFoundException()
            cursor.getString(0)
        } ?: throw FileNotFoundException()

    /** Why the file could not be reached, in words. */
    fun problem(context: Context, error: Throwable): String = when (error) {
        is FileNotFoundException -> context.getString(R.string.keep_error_gone)
        is SecurityException -> context.getString(R.string.keep_error_denied)
        else -> error.message ?: error.javaClass.simpleName
    }
}
