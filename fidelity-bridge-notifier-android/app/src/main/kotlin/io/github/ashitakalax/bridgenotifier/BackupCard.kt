package io.github.ashitakalax.bridgenotifier

import android.app.Activity
import android.app.AlertDialog
import android.content.ActivityNotFoundException
import android.content.Context
import android.content.Intent
import android.graphics.Typeface
import android.net.Uri
import android.os.Handler
import android.os.Looper
import android.provider.DocumentsContract
import android.provider.OpenableColumns
import android.text.InputType
import android.view.Gravity
import android.view.View
import android.view.WindowManager
import android.widget.EditText
import android.widget.TextView
import android.widget.Toast
import io.github.ashitakalax.bridgenotifier.core.Account
import io.github.ashitakalax.bridgenotifier.core.AccountBackup
import io.github.ashitakalax.bridgenotifier.core.BackupFile
import java.io.ByteArrayOutputStream
import java.io.FileNotFoundException

/**
 * The Connect page's part in keeping the accounts across a reinstall
 * (README, "Reinstalling"):
 *
 * - [notice]: the start-up check found that Android's backup brought them
 *   back with the app, and says so until that is acknowledged;
 * - [offer]: with no account, restore them from a backup file;
 * - [card]: with accounts, the backup file the app keeps. It is chosen once
 *   and sealed with a passphrase, and Keeper writes it again whenever an
 *   account changes. Restoring from a file instead is here too.
 *
 * Files are chosen in Android's own picker, opened on Documents.
 */
class BackupCard(
    private val ui: Ui,
    private val prefs: Prefs,
    /** startActivityForResult, which only the activity can do. */
    private val start: (Intent, Int) -> Unit,
    /** A file's accounts took the place of [old]: the page, MonitorState and the service catch up. */
    private val replaced: (old: List<Account>) -> Unit,
    private val redraw: () -> Unit,
) {
    private val main = Handler(Looper.getMainLooper())

    private val noticeBody = ui.text(size = 13f, color = R.color.ink_soft)

    /** Android's backup brought the accounts back: said until OK. */
    val notice: View = ui.card(gap = 8).apply {
        background = ui.rounded(R.color.status_ok_soft, radius = 14, stroke = R.color.status_ok)
        addView(
            ui.row(gap = 10).apply {
                addView(ui.mark("✓", R.color.status_ok_fill, ui.string(R.string.mark_ok)))
                addView(ui.grow(ui.text(ui.string(R.string.restored_title), size = 15f, bold = true)))
            },
        )
        addView(noticeBody)
        addView(
            ui.button(ui.string(R.string.restored_ok), filled = false) {
                prefs.restoredNames = null
                redraw()
            },
        )
    }

    /** No account yet: perhaps there is a backup file to restore them from. */
    val offer: View = ui.card(gap = 8).apply {
        addView(ui.label(ui.string(R.string.restore_header)))
        addView(ui.text(ui.string(R.string.restore_intro), size = 13f, color = R.color.muted))
        addView(ui.button(ui.string(R.string.restore_button), filled = true, ::chooseToRestore))
    }

    /** The file's line, after a mark when it is kept or failing. */
    private val fileRow = ui.row(gap = 10).apply { setPadding(0, ui.dp(4), 0, 0) }
    private val fileLine = ui.text(size = 13f)
    private val fileActions = ui.row(gap = 8)

    /** The backup file kept, or the offer to keep one; and restoring from one. */
    val card: View = ui.card(gap = 8).apply {
        addView(ui.label(ui.string(R.string.keep_header)))
        addView(ui.text(ui.string(R.string.keep_android), size = 12f, color = R.color.muted))
        addView(fileRow)
        addView(fileActions)
        addView(
            link(ui.string(R.string.restore_link), ::chooseToRestore),
        )
    }

    fun render() {
        val accounts = prefs.accounts
        val names = prefs.restoredNames
        notice.visibility = if (names != null && accounts.isNotEmpty()) View.VISIBLE else View.GONE
        if (names != null) noticeBody.text = ui.string(R.string.restored_body, names.joinToString(", "))
        offer.visibility = if (accounts.isEmpty()) View.VISIBLE else View.GONE
        card.visibility = if (accounts.isEmpty()) View.GONE else View.VISIBLE
        if (accounts.isNotEmpty()) renderFile(accounts)
    }

    private fun renderFile(accounts: List<Account>) {
        val file = prefs.keptFile
        val error = prefs.keptError
        fileRow.removeAllViews()
        fileActions.removeAllViews()
        when {
            file == null -> {
                fileLine.text = ui.string(R.string.keep_none)
                fileLine.setTextColor(ui.color(R.color.ink_soft))
                fileActions.addView(ui.grow(ui.button(ui.string(R.string.keep_button), filled = false, ::chooseToKeep)))
            }
            error != null -> {
                fileRow.addView(ui.mark("!", R.color.status_bad_fill, ui.string(R.string.mark_fail)))
                fileLine.text = ui.string(R.string.keep_failed, file.name, error)
                fileLine.setTextColor(ui.color(R.color.status_bad))
                fileActions.addView(ui.grow(ui.button(ui.string(R.string.keep_choose_again), filled = false, ::chooseToKeep)))
                fileActions.addView(ui.grow(ui.button(ui.string(R.string.keep_stop), filled = false, ::confirmStop)))
            }
            else -> {
                fileRow.addView(ui.mark("✓", R.color.status_ok_fill, ui.string(R.string.mark_ok)))
                val current = prefs.keptHash == AccountBackup.fingerprint(accounts) && prefs.keptAt > 0
                fileLine.text = if (current) {
                    ui.string(R.string.keep_kept, file.name, count(accounts.size), Format.relative(prefs.keptAt))
                } else {
                    ui.string(R.string.keep_writing, file.name)
                }
                fileLine.setTextColor(ui.color(R.color.ink))
                fileActions.addView(ui.grow(ui.button(ui.string(R.string.keep_stop), filled = false, ::confirmStop)))
            }
        }
        fileRow.addView(ui.grow(fileLine))
    }

    /** The picker's answer, if it was this card's question. */
    fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?): Boolean {
        val uri = data?.data?.takeIf { resultCode == Activity.RESULT_OK }
        when (requestCode) {
            REQUEST_KEEP -> uri?.let(::keepIn)
            REQUEST_RESTORE -> uri?.let(::restoreFrom)
            else -> return false
        }
        return true
    }

    // Keeping a backup file: the picker makes it, a passphrase seals it, Keeper writes it.

    private fun chooseToKeep() = launch(
        Intent(Intent.ACTION_CREATE_DOCUMENT)
            .addCategory(Intent.CATEGORY_OPENABLE)
            .setType("application/json")
            .putExtra(Intent.EXTRA_TITLE, BackupFile.SUGGESTED_NAME),
        REQUEST_KEEP,
    )

    private fun keepIn(uri: Uri) {
        val context = ui.context
        try {
            context.contentResolver.takePersistableUriPermission(uri, READ_WRITE)
        } catch (_: SecurityException) {
            // Not a place the app may write again later: no use for a file it keeps up to date.
            return toast(ui.string(R.string.keep_not_writable))
        }
        val name = runCatching { Keeper.displayName(context, uri) }.getOrNull() ?: BackupFile.SUGGESTED_NAME
        askPassphrase(
            title = ui.string(R.string.passphrase_new_title),
            message = ui.string(R.string.passphrase_new_body, BackupFile.MIN_PASSPHRASE),
            twice = true,
            action = ui.string(R.string.keep_save),
            cancelled = { letGo(uri, made = true) },
        ) { passphrase, done ->
            work({ BackupFile.derive(passphrase) }) { derived ->
                val key = derived.getOrElse { return@work done(Keeper.problem(context, it)) }
                val before = prefs.keptFile
                val file = KeptFile(uri.toString(), name, key)
                val accounts = prefs.accounts
                prefs.keptFile = file
                Keeper.write(context.applicationContext, file, accounts, AccountBackup.fingerprint(accounts)) { problem ->
                    if (problem == null) {
                        // The file kept before is not written any more: the app lets it go.
                        if (before != null && before.uri != file.uri) release(Uri.parse(before.uri))
                        done(null)
                        toast(ui.string(R.string.keep_done, name))
                    } else {
                        prefs.keptFile = before
                        done(ui.string(R.string.keep_write_failed, problem))
                    }
                    redraw()
                }
            }
        }
    }

    private fun confirmStop() {
        val file = prefs.keptFile ?: return
        AlertDialog.Builder(ui.context)
            .setTitle(ui.string(R.string.keep_stop_title, file.name))
            .setMessage(ui.string(R.string.keep_stop_body))
            .setNegativeButton(android.R.string.cancel, null)
            .setPositiveButton(ui.string(R.string.keep_stop_confirm)) { _, _ ->
                prefs.keptFile = null
                release(Uri.parse(file.uri))
                redraw()
            }
            .show()
    }

    // Restoring: the picker opens a file, its passphrase opens the accounts, they take the place of these.

    private fun chooseToRestore() = launch(
        // Any type: what a provider calls a .json file varies, and the file says itself whether it is one.
        Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*"),
        REQUEST_RESTORE,
    )

    private fun restoreFrom(uri: Uri) {
        val context = ui.context.applicationContext
        work({ read(context, uri) }) { result ->
            val (text, name) = result.getOrElse {
                return@work toast(ui.string(R.string.restore_unreadable, Keeper.problem(context, it)))
            }
            val file = text?.let(BackupFile::read) ?: return@work toast(ui.string(R.string.restore_not_ours))
            askPassphrase(
                title = ui.string(R.string.passphrase_open_title),
                message = ui.string(
                    R.string.passphrase_open_body,
                    name,
                    count(file.count),
                    Format.clockAt(file.savedAt.toEpochMilli()),
                ),
                twice = false,
                action = ui.string(R.string.restore_open),
            ) { passphrase, done ->
                work({ BackupFile.keyFor(file, passphrase).let { key -> key to BackupFile.open(file, key) } }) { opened ->
                    val (key, accounts) = opened.getOrNull() ?: (null to null)
                    if (key == null || accounts == null) return@work done(ui.string(R.string.passphrase_wrong))
                    done(null)
                    confirmReplace(accounts) { adopt(uri, name, key, file, accounts) }
                }
            }
        }
    }

    private fun confirmReplace(restored: List<Account>, then: () -> Unit) {
        val current = prefs.accounts
        if (current.isEmpty()) return then()
        AlertDialog.Builder(ui.context)
            .setTitle(ui.string(R.string.restore_replace_title, count(current.size)))
            .setMessage(ui.string(R.string.restore_replace_body, restored.joinToString(", ") { it.name }))
            .setNegativeButton(android.R.string.cancel, null)
            .setPositiveButton(ui.string(R.string.restore_replace_confirm)) { _, _ -> then() }
            .show()
    }

    /**
     * The file's accounts in place of these, watched from now on. The file
     * is the one the app keeps from now on too, with the same passphrase,
     * when the app may write it; if not, the one kept before (if any) stays.
     */
    private fun adopt(uri: Uri, name: String, key: BackupFile.Key, file: BackupFile.Sealed, restored: List<Account>) {
        val writable = try {
            ui.context.contentResolver.takePersistableUriPermission(uri, READ_WRITE)
            true
        } catch (_: SecurityException) {
            false
        }
        val old = prefs.accounts
        if (writable) {
            prefs.keptFile?.takeIf { it.uri != uri.toString() }?.let { release(Uri.parse(it.uri)) }
            prefs.keptFile = KeptFile(uri.toString(), name, key)
            // It holds these accounts already: nothing to write until one changes.
            prefs.keptWritten(AccountBackup.fingerprint(restored), file.savedAt.toEpochMilli())
        }
        prefs.replaceAccounts(restored)
        replaced(old)
        toast(
            if (writable) {
                ui.string(R.string.restore_done, count(restored.size), name)
            } else {
                ui.string(R.string.restore_done_plain, count(restored.size))
            },
        )
        redraw()
    }

    // The passphrase, asked in a dialog that stays up until it works.

    /**
     * Asks for a passphrase -- [twice], and long enough, for a new file --
     * and hands it to [submit], which says through `done` whether it worked
     * (null) or why not, said under the field.
     */
    private fun askPassphrase(
        title: String,
        message: String,
        twice: Boolean,
        action: String,
        cancelled: () -> Unit = {},
        submit: (CharArray, done: (String?) -> Unit) -> Unit,
    ) {
        val first = field(R.string.passphrase_hint)
        val again = if (twice) field(R.string.passphrase_again_hint) else null
        val working = ui.text(ui.string(R.string.passphrase_working), size = 13f, color = R.color.muted).apply {
            visibility = View.GONE
        }
        val body = ui.column(gap = 10).apply {
            setPadding(ui.dp(24), ui.dp(8), ui.dp(24), 0)
            addView(ui.text(message, color = R.color.ink_soft))
            addView(first)
            again?.let { addView(it) }
            addView(working)
        }
        val dialog = AlertDialog.Builder(ui.context)
            .setTitle(title)
            .setView(body)
            .setPositiveButton(action, null)
            .setNegativeButton(android.R.string.cancel, null)
            .create()
        var finished = false
        dialog.setOnDismissListener { if (!finished) cancelled() }
        dialog.setOnShowListener {
            val ok = dialog.getButton(AlertDialog.BUTTON_POSITIVE)
            val cancel = dialog.getButton(AlertDialog.BUTTON_NEGATIVE)
            fun busy(on: Boolean) {
                ok.isEnabled = !on
                cancel.isEnabled = !on
                dialog.setCancelable(!on)
                working.visibility = if (on) View.VISIBLE else View.GONE
            }
            ok.setOnClickListener {
                val typed = first.text.toString()
                when {
                    typed.isEmpty() -> first.error = ui.string(R.string.passphrase_empty)
                    again != null && typed.length < BackupFile.MIN_PASSPHRASE ->
                        first.error = ui.string(R.string.passphrase_short, BackupFile.MIN_PASSPHRASE)
                    again != null && typed != again.text.toString() -> again.error = ui.string(R.string.passphrase_mismatch)
                    else -> {
                        busy(true)
                        submit(typed.toCharArray()) { problem ->
                            if (problem == null) {
                                finished = true
                                if (dialog.isShowing) runCatching { dialog.dismiss() }
                            } else {
                                busy(false)
                                first.error = problem
                                first.requestFocus()
                            }
                        }
                    }
                }
            }
        }
        dialog.window?.setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_STATE_VISIBLE)
        dialog.show()
        first.requestFocus()
    }

    private fun field(hint: Int): EditText = EditText(ui.context).apply {
        this.hint = ui.string(hint)
        // Single line first: set after the input type, it would show the passphrase in clear.
        isSingleLine = true
        inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_VARIATION_PASSWORD
        // A password field takes the monospace face; a passphrase reads better in the page's.
        typeface = Typeface.SANS_SERIF
        textSize = 15f
        setTextColor(ui.color(R.color.ink))
        setHintTextColor(ui.color(R.color.muted))
        minHeight = ui.dp(48)
        setPadding(ui.dp(12), 0, ui.dp(12), 0)
        background = ui.rounded(R.color.card, radius = 10, stroke = R.color.line_strong)
    }

    private fun link(label: String, onClick: () -> Unit): TextView =
        ui.text(label, size = 13f, color = R.color.accent, bold = true).apply {
            minHeight = ui.dp(44)
            gravity = Gravity.CENTER_VERTICAL
            ui.tappable(this, onClick)
        }

    private fun launch(intent: Intent, request: Int) {
        // Opened on Documents, where a phone keeps such files: the picker can go anywhere from there.
        intent.putExtra(DocumentsContract.EXTRA_INITIAL_URI, DocumentsContract.buildDocumentUri(STORAGE, DOCUMENTS))
            .addFlags(READ_WRITE or Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION)
        try {
            start(intent, request)
        } catch (_: ActivityNotFoundException) {
            toast(ui.string(R.string.keep_no_picker))
        }
    }

    /** A file chosen and not kept after all: let go, and taken away again if the picker made it, empty, for this. */
    private fun letGo(uri: Uri, made: Boolean) {
        if (prefs.keptFile?.uri == uri.toString()) return // the file already kept, chosen again: it stays
        val context = ui.context.applicationContext
        Thread {
            if (made) {
                runCatching {
                    if (size(context, uri) == 0L) DocumentsContract.deleteDocument(context.contentResolver, uri)
                }
            }
            runCatching { context.contentResolver.releasePersistableUriPermission(uri, READ_WRITE) }
        }.start()
    }

    private fun release(uri: Uri) {
        val context = ui.context.applicationContext
        Thread { runCatching { context.contentResolver.releasePersistableUriPermission(uri, READ_WRITE) } }.start()
    }

    /** [task] off the main thread, [then] back on it with how it went. */
    private fun <T> work(task: () -> T, then: (Result<T>) -> Unit) {
        Thread {
            val result = runCatching(task)
            main.post { then(result) }
        }.apply {
            isDaemon = true
            name = "backup"
        }.start()
    }

    private fun count(accounts: Int): String =
        ui.context.resources.getQuantityString(R.plurals.accounts_count, accounts, accounts)

    private fun toast(message: String) {
        Toast.makeText(ui.context, message, Toast.LENGTH_LONG).show()
    }

    private companion object {
        const val REQUEST_KEEP = 51
        const val REQUEST_RESTORE = 52
        const val READ_WRITE = Intent.FLAG_GRANT_READ_URI_PERMISSION or Intent.FLAG_GRANT_WRITE_URI_PERMISSION
        const val STORAGE = "com.android.externalstorage.documents"
        const val DOCUMENTS = "primary:Documents"

        /** The file's text (null if too big to be one of this app's) and its name. */
        fun read(context: Context, uri: Uri): Pair<String?, String> {
            val name = runCatching { Keeper.displayName(context, uri) }.getOrNull() ?: BackupFile.SUGGESTED_NAME
            val input = context.contentResolver.openInputStream(uri) ?: throw FileNotFoundException()
            val text = input.use { stream ->
                val out = ByteArrayOutputStream()
                val buffer = ByteArray(8192)
                while (true) {
                    val n = stream.read(buffer)
                    if (n < 0) break
                    out.write(buffer, 0, n)
                    if (out.size() > BackupFile.MAX_BYTES) return@use null
                }
                out.toString("UTF-8")
            }
            return text to name
        }

        fun size(context: Context, uri: Uri): Long? =
            context.contentResolver.query(uri, arrayOf(OpenableColumns.SIZE), null, null, null)?.use { cursor ->
                if (cursor.moveToFirst() && !cursor.isNull(0)) cursor.getLong(0) else null
            }
    }
}
