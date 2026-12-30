package com.ravcut.app

import androidx.compose.runtime.mutableStateListOf

// MOCK DATA: Phase 6 me backend se aayega
data class Segment(val speaker: String?, val text: String) // null = narration
data class Message(val fromUser: Boolean, val segments: List<Segment>)
data class Person(val name: String, val about: String)

val cast = listOf(
    Person("Isha", "Tez, confident, jaldi impress nahi hoti. (draft)"),
    Person("Meher", "Shaant, samajhdar, Isha ki dost. (draft)"),
    Person("Vivaan", "Chalak, masoom banne me expert. (draft)"),
    Person("Kabir", "Mazakiya, memes ka shaukeen. (draft)"),
    Person("Miss Sharma", "Strict lekin fair teacher. (draft)")
)

fun opening() = Message(false, listOf(
    Segment(null, "Isha apni notebook band karti hai aur tumhari taraf dekhti hai."),
    Segment("Isha", "Tumhe har baat mein comment karna zaroori lagta hai?"),
    Segment(null, "Meher apni hansi rokne ki koshish karti hai."),
    Segment("Meher", "Tum dono kabhi normal baat bhi kar sakte ho?")
))

fun mockReply() = Message(false, listOf(
    Segment(null, "[MOCK] AI abhi connected nahi hai. Ye sirf design test hai.")
))

object Store {
    val messages = mutableStateListOf(opening())
    val memories = mutableStateListOf("[MOCK] Tum college me naye student ho.")
    fun restart() { messages.clear(); messages.add(opening()) }
}
