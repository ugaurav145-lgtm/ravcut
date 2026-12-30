package com.ravcut.app

import org.junit.Assert.*
import org.junit.Test

class StoreTest {
    @Test
    fun openingIsOneCard() {
        assertEquals(4, opening().segments.size)
        assertFalse(opening().fromUser)
    }

    @Test
    fun restartClearsChat() {
        Store.messages.add(Message(true, listOf(Segment(null, "hi"))))
        Store.restart()
        assertEquals(1, Store.messages.size)
    }

    @Test
    fun mockReplyIsMarked() {
        assertTrue(mockReply().segments.first().text.startsWith("[MOCK]"))
    }
}
