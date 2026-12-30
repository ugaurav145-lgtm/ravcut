package com.ravcut.app

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.*
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.*
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.*

@Composable
fun Page(title: String, content: @Composable ColumnScope.() -> Unit) {
    Column(
        Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp)
    ) {
        Text(title, fontSize = 26.sp, fontWeight = FontWeight.Bold)
        content()
    }
}

@Composable
fun Art() {
    Box(
        Modifier.fillMaxWidth().height(300.dp).clip(RoundedCornerShape(20.dp))
            .background(Brush.verticalGradient(listOf(Red, Charcoal, Color.Black))),
        contentAlignment = Alignment.BottomStart
    ) {
        Column(Modifier.padding(20.dp)) {
            Text("SHE HATES ME", fontSize = 30.sp, fontWeight = FontWeight.Black)
            Text("College drama • Slow-burn")
            Text("Artwork baad me aayega", fontSize = 12.sp, color = Color.Gray)
        }
    }
}

@Composable
fun Home(go: (String) -> Unit) = Page("RAVCUT") {
    Art()
    Text("Progress: Day 1 (mock)", color = Color.Gray)
    Button({ go("chat") }, Modifier.fillMaxWidth().height(52.dp)) { Text("Continue story") }
    OutlinedButton({ go("story") }, Modifier.fillMaxWidth().height(52.dp)) { Text("Story details") }
    Row(Modifier.fillMaxWidth(), Arrangement.SpaceEvenly) {
        TextButton({ go("characters") }) { Text("Characters") }
        TextButton({ go("memory") }) { Text("Memory") }
        TextButton({ go("settings") }) { Text("Settings") }
    }
}

@Composable
fun Story(go: (String) -> Unit) {
    var confirm by remember { mutableStateOf(false) }
    Page("Story") {
        Art()
        Text("St. Xavier's College me tumhara pehla din, aur Isha se takraar.")
        Text("Cast: " + cast.joinToString { it.name }, color = Color.Gray)
        Button({ go("chat") }, Modifier.fillMaxWidth().height(52.dp)) { Text("Start / Resume") }
        OutlinedButton({ confirm = true }, Modifier.fillMaxWidth()) { Text("Restart") }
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
            Column(Modifier.padding(16.dp)) {
                Text(it.name, fontSize = 20.sp, fontWeight = FontWeight.Bold)
                Text(it.about)
                Text("Baaki details Phase 4 me", fontSize = 12.sp, color = Color.Gray)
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
    Text("Promises, incidents, relationship history: Phase 5", color = Color.Gray)
}

@Composable
fun Settings(go: (String) -> Unit) = Page("Settings") {
    var large by remember { mutableStateOf(false) }
    var portraits by remember { mutableStateOf(true) }
    var narration by remember { mutableStateOf(true) }
    Toggle("Bada text", large) { large = it }
    Toggle("Portraits", portraits) { portraits = it }
    Toggle("Narration", narration) { narration = it }
    Text("Ye preferences Phase 6 me save aur apply hongi.", color = Color.Gray)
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
