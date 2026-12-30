package com.ravcut.app

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.*
import androidx.compose.ui.unit.*

@Composable
fun Page(title: String, content: @Composable ColumnScope.() -> Unit) {
    Column(
        Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Text(title, fontSize = 26.sp)
        content()
    }
}

@Composable
fun Art() {
    Box(Modifier.fillMaxWidth().height(200.dp).background(Charcoal), contentAlignment = Alignment.Center) {
        Text("[MOCK ARTWORK]")
    }
}

@Composable
fun Home(go: (String) -> Unit) = Page("RAVCUT") {
    Art()
    Text("She Hates Me", fontSize = 22.sp)
    Text("Progress: Day 1 (mock)")
    Button({ go("story") }) { Text("Story dekho") }
    Button({ go("chat") }) { Text("Continue") }
    TextButton({ go("characters") }) { Text("Characters") }
    TextButton({ go("settings") }) { Text("Settings") }
}

@Composable
fun Story(go: (String) -> Unit) {
    var confirm by remember { mutableStateOf(false) }
    Page("She Hates Me") {
        Art()
        Text("College drama, comedy, rivalry, slow-burn")
        Text("St. Xavier's College me tumhara pehla din, aur Isha se takraar.")
        Text("Cast: " + cast.joinToString { it.name })
        Button({ go("chat") }) { Text("Start / Resume") }
        OutlinedButton({ confirm = true }) { Text("Restart") }
    }
    if (confirm) AlertDialog(
        onDismissRequest = { confirm = false },
        title = { Text("Restart karein?") },
        text = { Text("Abhi ki chat hat jayegi.") },
        confirmButton = { TextButton({ Store.restart(); confirm = false }) { Text("Haan") } },
        dismissButton = { TextButton({ confirm = false }) { Text("Nahi") } }
    )
}

@Composable
fun Characters() = Page("Characters") {
    cast.forEach {
        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(12.dp)) {
                Text(it.name, fontSize = 20.sp)
                Text(it.about)
                Text("Speaking style, motivation, emotion, relationship, events: Phase 4")
            }
        }
    }
}

@Composable
fun Memory() = Page("Memory") {
    if (Store.memories.isEmpty()) Text("Koi memory saved nahi.")
    Store.memories.toList().forEach {
        Text(it)
        TextButton({ Store.memories.remove(it) }) { Text("Delete") }
    }
    Text("Promises, incidents, relationship history: Phase 5")
}

@Composable
fun Settings(go: (String) -> Unit) = Page("Settings") {
    var large by remember { mutableStateOf(false) }
    var portraits by remember { mutableStateOf(true) }
    var narration by remember { mutableStateOf(true) }
    Toggle("Bada text", large) { large = it }
    Toggle("Portraits", portraits) { portraits = it }
    Toggle("Narration", narration) { narration = it }
    Text("Ye preferences Phase 6 me save aur apply hongi.")
    Button({ go("account") }) { Text("Account aur Privacy") }
}

@Composable
fun Toggle(label: String, on: Boolean, change: (Boolean) -> Unit) {
    Row(Modifier.fillMaxWidth(), Arrangement.SpaceBetween, Alignment.CenterVertically) {
        Text(label)
        Switch(on, change)
    }
}

@Composable
fun Account() = Page("Account aur Privacy") {
    Text("Login abhi nahi hai.")
    OutlinedButton({}, enabled = false) { Text("Data export (Phase 6)") }
    OutlinedButton({}, enabled = false) { Text("Account delete (Phase 6)") }
}
