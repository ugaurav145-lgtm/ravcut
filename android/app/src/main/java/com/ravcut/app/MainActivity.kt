package com.ravcut.apppackage com.ravcut.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.*
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.sp
import androidx.navigation.compose.*
import kotlinx.coroutines.delay

val Red = Color(0xFFA52F42)
val Charcoal = Color(0xFF252529)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge(
            statusBarStyle = SystemBarStyle.dark(android.graphics.Color.TRANSPARENT),
            navigationBarStyle = SystemBarStyle.dark(android.graphics.Color.BLACK)
        )
        setContent {
            MaterialTheme(colorScheme = darkColorScheme(
                primary = Red,
                onPrimary = Color.White,
                background = Color.Black,
                surface = Charcoal
            )) {
                Surface(Modifier.fillMaxSize(), color = Color.Black) {
                    Box(Modifier.safeDrawingPadding()) { App() }
                }
            }
        }
    }
}

@Composable
fun App() {
    val nav = rememberNavController()
    val go: (String) -> Unit = { nav.navigate(it) }
    NavHost(nav, startDestination = "splash") {
        composable("splash") {
            LaunchedEffect(Unit) {
                delay(1200)
                nav.navigate("home") { popUpTo("splash") { inclusive = true } }
            }
            Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                Text("RAVCUT", color = Red, fontSize = 40.sp)
            }
        }
        composable("home") { Home(go) }
        composable("story") { Story(go) }
        composable("chat") { Chat(go) }
        composable("characters") { Characters() }
        composable("memory") { Memory() }
        composable("settings") { Settings(go) }
        composable("account") { Account() }
    }
}

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.*
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.sp
import androidx.navigation.compose.*
import kotlinx.coroutines.delay

val Red = Color(0xFFA52F42)
val Charcoal = Color(0xFF252529)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            MaterialTheme(colorScheme = darkColorScheme(
                primary = Red,
                onPrimary = Color.White,
                background = Color.Black,
                surface = Charcoal
            )) {
                Surface(Modifier.fillMaxSize(), color = Color.Black) {
                    Box(Modifier.safeDrawingPadding()) { App() }
                }
            }
        }
    }
}

@Composable
fun App() {
    val nav = rememberNavController()
    val go: (String) -> Unit = { nav.navigate(it) }
    NavHost(nav, startDestination = "splash") {
        composable("splash") {
            LaunchedEffect(Unit) {
                delay(1200)
                nav.navigate("home") { popUpTo("splash") { inclusive = true } }
            }
            Box(Modifier.fillMaxSize(), contentAlignment = Alignment.Center) {
                Text("RAVCUT", color = Red, fontSize = 40.sp)
            }
        }
        composable("home") { Home(go) }
        composable("story") { Story(go) }
        composable("chat") { Chat(go) }
        composable("characters") { Characters() }
        composable("memory") { Memory() }
        composable("settings") { Settings(go) }
        composable("account") { Account() }
    }
}
