package org.leitoropds.core

import kotlin.test.Test
import kotlin.test.assertFalse
import kotlin.test.assertTrue

class ReleaseVersionTest {
    @Test
    fun comparesStableVersionsNumerically() {
        assertTrue(isNewerRelease("v1.10.0", "1.9.9"))
        assertFalse(isNewerRelease("v1.0.0", "1.0.0"))
        assertFalse(isNewerRelease("v2.0.0-rc.1", "1.0.0"))
        assertFalse(isNewerRelease("v0.9.0", "1.0.0"))
        assertFalse(isNewerRelease("latest", "1.0.0"))
    }
}
