package com.ravcut.app

import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.*
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.text.*
import androidx.compose.ui.text.font.*
import androidx.compose.ui.unit.*
import kotlinx.coroutines.delay

@OptIn(ExperimentalFoundationApi::class)
@Composable
fun Chat(go: (String) -> Unit) {
    var input by remember { mutableStateOf("") }
    var loading by remember { mutableStateOf(false) }
    val list = rememberLazyListState()
    val clipboard = LocalClipboardManager.current
    val pending = Store.messages.lastOrNull()?.fromUser == true

    LaunchedEffect(Store.messages.size) {
        if (Store.messages.isNotEmpty()) list.animateScrollToItem(Store.messages.lastIndex)
    }
    LaunchedEffect(loading) {
        if (loading) {
            delay(800)
            Store.messages.add(mockReply())
            loading = false
        }
    }

    Column(Modifier.fillMaxSize()) {
        Row(Modifier.fillMaxWidth().padding(8.dp), verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text("She Hates Me", fontSize = 20.sp)
                Text("❤ 0   💔 100 (mock)", fontSize = 13.sp)
            }
            TextButton({ go("memory") }) { Text("Memory") }
            TextButton({ go("characters") }) { Text("Cast") }
        }
        LazyColumn(Modifier.weight(1f).padding(horizontal = 10.dp), state = list, verticalArrangement = Arrangement.spacedBy(10.dp)) {
            items(Store.messages) { m ->
                val text = buildAnnotatedString {
                    m.segments.forEachIndexed { i, s ->
                        if (i > 0) append("\n\n")
                        if (m.fromUser) append(s.text)
                        else if (s.speaker == null) withStyle(SpanStyle(Color.Gray, fontStyle = FontStyle.Italic)) { append(s.text) }
                        else {
                            withStyle(SpanStyle(fontWeight = FontWeight.Bold)) { append(s.speaker + ": ") }
                            append("\"" + s.text + "\"")
                        }
                    }
                }
                Box(Modifier.fillMaxWidth(), contentAlignment = if (m.fromUser) Alignment.CenterEnd else Alignment.CenterStart) {
                    Text(text, color = Color.White, fontSize = 16.sp, lineHeight = 24.sp, modifier = Modifier.fillMaxWidth(0.85f)
                        .wrapContentWidth(if (m.fromUser) Alignment.End else Alignment.Start)
                        .background(if (m.fromUser) Red else Charcoal, RoundedCornerShape(16.dp))
                        .combinedClickable(onClick = {}, onLongClick = { clipboard.setText(text) })
                        .padding(12.dp))
                }
            }
        }
        if (loading) LinearProgressIndicator(Modifier.fillMaxWidth())
        if (pending && !loading) TextButton({ loading = true }) { Text("Jawab nahi aaya. Retry") }
        Row {
            val lastUser = Store.messages.indexOfLast { it.fromUser }
            if (lastUser >= 0 && !loading) {
                TextButton({
                    input = Store.messages[lastUser].segments.first().text
                    while (Store.messages.size > lastUser) Store.messages.removeAt(Store.messages.lastIndex)
                }) { Text("Edit last") }
                if (!pending) TextButton({
                    Store.messages.removeAt(Store.messages.lastIndex)
                    loading = true
                }) { Text("Regenerate") }
            }
        }
        Row(Modifier.padding(8.dp), verticalAlignment = Alignment.CenterVertically) {
            OutlinedTextField(input, { input = it }, Modifier.weight(1f), placeholder = { Text("Message likho") }, maxLines = 4)
            Spacer(Modifier.width(8.dp))
            Button({
                Store.messages.add(Message(true, listOf(Segment(null, input.trim()))))
                input = ""
                loading = true
            }, enabled = input.isNotBlank() && !loading && !pending) { Text("Send") }
        }
    }
}
