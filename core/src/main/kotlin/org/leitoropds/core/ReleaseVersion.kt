package org.leitoropds.core

private val stableVersion = Regex("v?([0-9]+)\\.([0-9]+)\\.([0-9]+)")

private fun parseVersion(value: String): List<Long>? =
    stableVersion.matchEntire(value)?.groupValues?.drop(1)?.map {
        it.toLongOrNull() ?: return null
    }

fun isNewerRelease(
    tag: String,
    installed: String,
): Boolean {
    val remote = parseVersion(tag)
    val local = parseVersion(installed)
    if (remote == null || local == null) return false
    return remote.indices.firstOrNull { remote[it] != local[it] }
        ?.let { remote[it] > local[it] } ?: false
}
