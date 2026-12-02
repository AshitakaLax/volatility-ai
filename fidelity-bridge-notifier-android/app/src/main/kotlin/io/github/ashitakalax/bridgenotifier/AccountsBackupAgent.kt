package io.github.ashitakalax.bridgenotifier

import android.app.backup.BackupAgent
import android.app.backup.BackupDataInput
import android.app.backup.BackupDataOutput
import android.app.backup.FullBackupDataOutput
import android.os.Build
import android.os.ParcelFileDescriptor
import io.github.ashitakalax.bridgenotifier.core.Account
import io.github.ashitakalax.bridgenotifier.core.AccountBackup
import java.io.DataInputStream
import java.io.DataOutputStream
import java.io.FileInputStream
import java.io.FileOutputStream
import java.io.IOException

/**
 * Android's own backup of the app: its accounts (AccountBackup) and
 * nothing else. They go only into a backup end-to-end encrypted with the
 * phone's screen lock, or a transfer straight to a new phone (Android 9 and
 * later). Into any other backup nothing goes, and what an earlier one put in
 * is taken back out.
 *
 * Android brings them back when the app is installed again with the same
 * signing key, before it first opens. The app then watches them and says
 * so on its Connect page (Prefs.restoreFromAndroid, MainActivity).
 */
class AccountsBackupAgent : BackupAgent() {
    override fun onBackup(oldState: ParcelFileDescriptor?, data: BackupDataOutput, newState: ParcelFileDescriptor) {
        val accounts = Prefs(this).accounts
        val keep = ownerOnly(data) && accounts.isNotEmpty()
        val stamp = if (keep) AccountBackup.fingerprint(accounts) else NOTHING
        // Written only when it changed: the backup keeps what it was given last.
        if (stamp != read(oldState)) {
            if (keep) {
                val bytes = AccountBackup.encode(accounts).toByteArray(Charsets.UTF_8)
                data.writeEntityHeader(KEY, bytes.size)
                data.writeEntityData(bytes, bytes.size)
            } else {
                data.writeEntityHeader(KEY, -1) // out again, if an earlier backup put it in
            }
        }
        write(newState, stamp)
    }

    override fun onRestore(data: BackupDataInput, appVersionCode: Int, newState: ParcelFileDescriptor) {
        var kept = emptyList<Account>()
        while (data.readNextHeader()) {
            if (data.key == KEY && data.dataSize > 0) {
                val bytes = ByteArray(data.dataSize)
                data.readEntityData(bytes, 0, bytes.size)
                kept = AccountBackup.decode(String(bytes, Charsets.UTF_8))
            } else {
                data.skipEntityData()
            }
        }
        if (kept.isNotEmpty()) Prefs(this).restoreFromAndroid(kept)
        write(newState, if (kept.isEmpty()) NOTHING else AccountBackup.fingerprint(kept))
    }

    /** Never the app's files and settings whole: its history and the rest stay on the phone. */
    override fun onFullBackup(data: FullBackupDataOutput) = Unit

    private companion object {
        const val KEY = "accounts"
        const val NOTHING = "-"

        /** Whether only the phone's owner can read this backup: end-to-end encrypted, or phone to phone. */
        fun ownerOnly(data: BackupDataOutput): Boolean {
            if (Build.VERSION.SDK_INT < Build.VERSION_CODES.P) return false
            val owner = BackupAgent.FLAG_CLIENT_SIDE_ENCRYPTION_ENABLED or BackupAgent.FLAG_DEVICE_TO_DEVICE_TRANSFER
            return data.transportFlags and owner != 0
        }

        // The state files are Android's: read and written, never closed here.
        fun read(state: ParcelFileDescriptor?): String? = state?.let {
            try {
                DataInputStream(FileInputStream(it.fileDescriptor)).readUTF()
            } catch (_: IOException) {
                null
            }
        }

        fun write(state: ParcelFileDescriptor, stamp: String) {
            try {
                DataOutputStream(FileOutputStream(state.fileDescriptor)).writeUTF(stamp)
            } catch (_: IOException) {
                // Then the next backup writes the accounts again: no harm.
            }
        }
    }
}
