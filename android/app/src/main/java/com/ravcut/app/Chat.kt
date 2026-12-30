package com.ravcut.app

import androidx.activity.compose.LocalOnBackPressedDispatcherOwner
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.*
import androidx.compose.foundation.shape.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.*
import androidx.compose.ui.draw.clip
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
    var menuFor by remember { mutableStateOf(-1) }
    val list = rememberLazyListState()
    val clipboard = LocalClipboardManager.current
    val back = LocalOnBackPressedDispatcherOwner.current?.onBackPressedDispatcher
    val pending = Store.messages.lastOrNull()?.fromUser == true
    val lastUser = Store.messages.indexOfLast { it.fromUser }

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
        Row(Modifier.fillMaxWidth().padding(4.dp), verticalAlignment = Alignment.CenterVertically) {
            TextButton({ back?.onBackPressed() }) { Text("‹", fontSize = 32.sp, color = Color.White) }
            Box(Modifier.size(44.dp).clip(CircleShape).background(Red), contentAlignment = Alignment.Center) {
                Text("SH", fontWeight = FontWeight.Bold)
            }
            Column(Modifier.weight(1f).padding(start = 10.dp)) {
                Text("She Hates Me", fontSize = 18.sp, fontWeight = FontWeight.Bold)
                Text("❤ 0   💔 100 (mock)", fontSize = 12.sp)
            }
            TextButton({ go("memory") }) { Text("Memory") }
            TextButton({ go("characters") }) { Text("Cast") }
        }
        HorizontalDivider(color = Charcoal)
        LazyColumn(
            Modifier.weight(1f).padding(horizontal = 12.dp),
            state = list,
            contentPadding = PaddingValues(vertical = 12.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            itemsIndexed(Store.messages) { index, m ->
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
                Column(Modifier.fillMaxWidth(), horizontalAlignment = if (m.fromUser) Alignment.End else Alignment.Start) {
                    Box {
                        Text(
                            text,
                            color = Color.White,
                            fontSize = 16.sp,
                            lineHeight = 24.sp,
                            modifier = Modifier.widthIn(max = 320.dp)
                                .clip(RoundedCornerShape(18.dp))
                                .background(if (m.fromUser) Red else Charcoal)
                                .combinedClickable(onClick = {}, onLongClick = { menuFor = index })
                                .padding(14.dp)
                        )
                        DropdownMenu(menuFor == index, { menuFor = -1 }) {
                            DropdownMenuItem({ Text("Copy") }, {
                                clipboard.setText(text)
                                menuFor = -1
                            })
                            if (index == lastUser && !loading) DropdownMenuItem({ Text("Edit") }, {
                                input = m.segments.first().text
                                while (Store.messages.size > index) Store.messages.removeAt(Store.messages.lastIndex)
                                menuFor = -1
                            })
                            if (!m.fromUser && lastUser >= 0 && index == Store.messages.lastIndex && !loading) DropdownMenuItem({ Text("Regenerate") }, {
                                menuFor = -1
                                Store.messages.removeAt(index)
                                loading = true
                            })
                        }
                    }
                }
            }
        }
        if (loading) LinearProgressIndicator(Modifier.fillMaxWidth())
        if (pending && !loading) TextButton({ loading = true }) { Text("Jawab nahi aaya. Retry") }
        Row(Modifier.padding(8.dp), verticalAlignment = Alignment.CenterVertically) {
            TextField(
                input,
                { input = it },
                Modifier.weight(1f),
                placeholder = { Text("Message likho") },
                maxLines = 4,
                shape = RoundedCornerShape(28.dp),
                colors = TextFieldDefaults.colors(
                    focusedContainerColor = Charcoal,
                    unfocusedContainerColor = Charcoal,
                    focusedIndicatorColor = Color.Transparent,
                    unfocusedIndicatorColor = Color.Transparent
                )
            )
            Spacer(Modifier.width(8.dp))
            Button(
                {
                    Store.messages.add(Message(true, listOf(Segment(null, input.trim()))))
                    input = ""
                    loading = true
                },
                Modifier.size(52.dp),
                enabled = input.isNotBlank() && !loading && !pending,
                shape = CircleShape,
                contentPadding = PaddingValues(0.dp)
            ) { Text("➤", fontSize = 20.sp) }
        }
    }
}
