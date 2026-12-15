package org.leitoropds.app

import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.widget.TextView
import org.json.JSONObject
import org.leitoropds.core.isNewerRelease
import java.net.HttpURLConnection
import java.net.URI

private const val REQUEST_TIMEOUT_MS = 5_000

class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
        findViewById<TextView>(R.id.installed_version).text =
            getString(R.string.installed_version, BuildConfig.VERSION_NAME)

        Thread {
            val tag = runCatching { latestTag() }.getOrNull() ?: return@Thread
            if (isNewerRelease(tag, BuildConfig.VERSION_NAME)) {
                runOnUiThread { showUpdate(tag) }
            }
        }.start()
    }

    private fun latestTag(): String? {
        val endpoint = "https://api.github.com/repos/${BuildConfig.REPOSITORY}/releases/latest"
        val connection = URI(endpoint).toURL().openConnection() as HttpURLConnection
        try {
            connection.connectTimeout = REQUEST_TIMEOUT_MS
            connection.readTimeout = REQUEST_TIMEOUT_MS
            connection.setRequestProperty("Accept", "application/vnd.github+json")
            return if (connection.responseCode == HttpURLConnection.HTTP_OK) {
                connection.inputStream.bufferedReader().use {
                    JSONObject(it.readText()).optString("tag_name")
                }
            } else {
                null
            }
        } finally {
            connection.disconnect()
        }
    }

    private fun showUpdate(tag: String) {
        if (isFinishing || isDestroyed) return
        val release = "https://github.com/${BuildConfig.REPOSITORY}/releases/tag/$tag"
        AlertDialog.Builder(this)
            .setTitle(R.string.update_title)
            .setMessage(getString(R.string.update_message, tag))
            .setNegativeButton(R.string.update_dismiss, null)
            .setPositiveButton(R.string.update_open) { _, _ ->
                runCatching { startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(release))) }
            }
            .show()
    }
}
