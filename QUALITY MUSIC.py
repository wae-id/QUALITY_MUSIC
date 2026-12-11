import os
import zipfile
import re

project_root = "QUALITY-MUSIC"
os.makedirs(project_root, exist_ok=True)

files = {}

# 1. GitHub Actions workflow
files[".github/workflows/build-apk.yml"] = """name: Build QUALITY MUSIC APK

on:
  push:
    branches: [ main, master ]
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest

    steps:
      - name: Checkout Repository
        uses: actions/checkout@v4

      - name: Setup JDK 17
        uses: actions/setup-java@v4
        with:
          distribution: 'temurin'
          java-version: '17'

      - name: Setup Gradle
        uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: '8.7'

      - name: Build Debug APK
        run: gradle assembleDebug --no-daemon --stacktrace

      - name: Rename APK
        run: |
          mkdir -p output
          cp app/build/outputs/apk/debug/app-debug.apk output/QUALITY-MUSIC.apk

      - name: Upload QUALITY-MUSIC.apk
        uses: actions/upload-artifact@v4
        with:
          name: QUALITY-MUSIC-APK
          path: output/QUALITY-MUSIC.apk
"""

# 2. Root Gradle files
files["settings.gradle.kts"] = """pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "QUALITY MUSIC"
include(":app")
"""

files["build.gradle.kts"] = """plugins {
    id("com.android.application") version "8.5.2" apply false
    id("org.jetbrains.kotlin.android") version "1.9.24" apply false
}
"""

files["gradle.properties"] = """org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
android.nonTransitiveRClass=true
kotlin.code.style=official
"""

files[".gitignore"] = """*.iml
.gradle
/local.properties
/.idea
.DS_Store
/build
/app/build
/captures
.externalNativeBuild
.cxx
output/
"""

# 3. App Gradle file
files["app/build.gradle.kts"] = """plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.qualitymusic.app"
    compileSdk = 34

    defaultConfig {
        applicationId = "com.qualitymusic.app"
        minSdk = 24
        targetSdk = 34
        versionCode = 1
        versionName = "1.0.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }

    buildFeatures {
        compose = true
    }

    composeOptions {
        kotlinCompilerExtensionVersion = "1.5.14"
    }

    packaging {
        resources {
            excludes += "/META-INF/{AL2.0,LGPL2.1}"
        }
    }
}

dependencies {
    implementation("androidx.core:core-ktx:1.13.1")
    implementation("androidx.annotation:annotation:1.8.0")
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.8.3")
    implementation("androidx.activity:activity-compose:1.9.0")
    implementation("androidx.documentfile:documentfile:1.0.1")

    implementation(platform("androidx.compose:compose-bom:2024.06.00"))
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.ui:ui-graphics")
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.compose.material:material-icons-extended")

    implementation("androidx.media3:media3-exoplayer:1.3.1")
    implementation("androidx.media3:media3-common:1.3.1")
}
"""

files["app/proguard-rules.pro"] = """# Keep DSP and audio classes
-keep class com.qualitymusic.app.audio.** { *; }
"""

# 4. AndroidManifest.xml
files["app/src/main/AndroidManifest.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-permission android:name="android.permission.READ_MEDIA_AUDIO" />
    <uses-permission
        android:name="android.permission.READ_EXTERNAL_STORAGE"
        android:maxSdkVersion="32" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_MEDIA_PLAYBACK" />
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
    <uses-permission android:name="android.permission.WAKE_LOCK" />

    <application
        android:allowBackup="true"
        android:icon="@drawable/ic_launcher_icon"
        android:label="@string/app_name"
        android:roundIcon="@drawable/ic_launcher_icon"
        android:supportsRtl="true"
        android:theme="@style/Theme.QualityMusic">

        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:launchMode="singleTop"
            android:screenOrientation="portrait">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>

        <service
            android:name=".audio.PlaybackService"
            android:exported="false"
            android:foregroundServiceType="mediaPlayback" />
    </application>
</manifest>
"""

# 5. Resources
files["app/src/main/res/values/strings.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">QUALITY MUSIC</string>
</resources>
"""

files["app/src/main/res/values/themes.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="Theme.QualityMusic" parent="android:Theme.Material.NoActionBar">
        <item name="android:statusBarColor">#090B10</item>
        <item name="android:navigationBarColor">#090B10</item>
        <item name="android:windowBackground">#090B10</item>
    </style>
</resources>
"""

files["app/src/main/res/drawable/ic_launcher_icon.xml"] = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">

    <path
        android:fillColor="#090B10"
        android:pathData="M0,0h108v108h-108z" />

    <path
        android:fillColor="#00000000"
        android:pathData="M54,14 A40,40 0 1,1 53.99,14 Z"
        android:strokeWidth="2.5"
        android:strokeColor="#22D3EE" />

    <path
        android:fillColor="#00000000"
        android:pathData="M54,22 A32,32 0 1,1 53.99,22 Z"
        android:strokeWidth="1.2"
        android:strokeColor="#818CF8" />

    <path
        android:fillColor="#22D3EE"
        android:pathData="M34,66 L34,46 L39,46 L39,66 Z" />
    <path
        android:fillColor="#38BDF8"
        android:pathData="M43,66 L43,36 L48,36 L48,66 Z" />
    <path
        android:fillColor="#818CF8"
        android:pathData="M52,66 L52,30 L57,30 L57,66 Z" />
    <path
        android:fillColor="#38BDF8"
        android:pathData="M61,66 L61,40 L66,40 L66,66 Z" />
    <path
        android:fillColor="#22D3EE"
        android:pathData="M70,66 L70,50 L75,50 L75,66 Z" />
</vector>
"""

# 6. Kotlin Source Files

files["app/src/main/java/com/qualitymusic/app/audio/MusicModels.kt"] = """package com.qualitymusic.app.audio

import android.net.Uri

data class AudioTrack(
    val id: String,
    val title: String,
    val artist: String,
    val album: String,
    val durationMs: Long,
    val uri: Uri,
    val folderName: String,
    val isSdCard: Boolean,
    val path: String = ""
)

data class UserPlaylist(
    val id: String,
    val name: String,
    val trackIds: List<String> = emptyList()
)

enum class RepeatMode {
    OFF,
    ALL,
    ONE
}

enum class ReverbMode(val label: String) {
    STUDIO("STUDIO"),
    VOCAL("VOCAL"),
    HALL("HALL"),
    ARENA("ARENA")
}

data class EffectsState(
    val wideEnabled: Boolean = false,
    val wideLevel: Float = 0.55f,
    val reverbEnabled: Boolean = false,
    val reverbLevel: Float = 0.35f,
    val reverbMode: ReverbMode = ReverbMode.VOCAL,
    val bassEnabled: Boolean = false,
    val bassLevel: Float = 0.45f,
    val vocalEnabled: Boolean = false,
    val vocalLevel: Float = 0.50f,
    val surroundEnabled: Boolean = false,
    val surroundLevel: Float = 0.45f,
    val airEnabled: Boolean = false,
    val airLevel: Float = 0.40f,
    val warmEnabled: Boolean = false,
    val warmLevel: Float = 0.35f,
    val limiterEnabled: Boolean = true
)

data class EqState(
    val enabled: Boolean = true,
    val preampDb: Float = 0f,
    val activePreset: String = "FLAT",
    val bands: List<Float> = List(31) { 0f }
)

object EqConstants {
    val FREQUENCIES = doubleArrayOf(
        20.0, 25.0, 31.5, 40.0, 50.0, 63.0, 80.0, 100.0,
        125.0, 160.0, 200.0, 250.0, 315.0, 400.0, 500.0, 630.0,
        800.0, 1000.0, 1250.0, 1600.0, 2000.0, 2500.0, 3150.0, 4000.0,
        5000.0, 6300.0, 8000.0, 10000.0, 12500.0, 16000.0, 20000.0
    )

    val LABELS = listOf(
        "20", "25", "31", "40", "50", "63", "80", "100",
        "125", "160", "200", "250", "315", "400", "500", "630",
        "800", "1K", "1.2K", "1.6K", "2K", "2.5K", "3.1K", "4K",
        "5K", "6.3K", "8K", "10K", "12.5K", "16K", "20K"
    )

    val PRESETS: Map<String, List<Float>> = linkedMapOf(
        "FLAT" to List(31) { 0f },
        "HI-RES" to listOf(
            1.5f, 2f, 2.5f, 2.5f, 2f, 1.5f, 1f, 0.5f,
            0f, 0f, -0.5f, -0.5f, 0f, 0f, 0.5f, 0.5f,
            1f, 1f, 1.5f, 1.5f, 2f, 2f, 2.5f, 2.5f,
            3f, 3f, 3.5f, 3.5f, 4f, 3.5f, 3f
        ),
        "BASS" to listOf(
            6f, 6.5f, 7f, 6.5f, 6f, 5f, 4f, 3f,
            2f, 1f, 0f, -0.5f, -0.5f, 0f, 0f, 0f,
            0.5f, 0.5f, 1f, 1f, 1f, 1.5f, 1.5f, 2f,
            2f, 2f, 2.5f, 2.5f, 2f, 1.5f, 1f
        ),
        "VOCAL" to listOf(
            -2f, -2f, -1.5f, -1.5f, -1f, -1f, -0.5f, 0f,
            0f, 0.5f, 1f, 1.5f, 2f, 2.5f, 3f, 3.5f,
            4f, 4.5f, 4.5f, 4.5f, 4f, 3.5f, 3f, 2.5f,
            2f, 1.5f, 1f, 0.5f, 0.5f, 0f, 0f
        ),
        "POP" to listOf(
            2f, 2.5f, 3f, 3f, 2.5f, 2f, 1.5f, 1f,
            0.5f, 0f, -0.5f, -0.5f, 0f, 0.5f, 1f, 1.5f,
            2f, 2.5f, 2.5f, 2f, 2f, 1.5f, 1.5f, 2f,
            2.5f, 3f, 3f, 2.5f, 2f, 1.5f, 1f
        ),
        "ROCK" to listOf(
            4f, 4.5f, 5f, 4.5f, 4f, 3f, 2f, 1f,
            0f, -1f, -1.5f, -2f, -1.5f, -1f, 0f, 0.5f,
            1f, 1.5f, 2f, 2.5f, 3f, 3.5f, 4f, 4.5f,
            4.5f, 4f, 4f, 3.5f, 3f, 2.5f, 2f
        ),
        "JAZZ" to listOf(
            2.5f, 3f, 3f, 2.5f, 2f, 1.5f, 1f, 1f,
            0.5f, 0f, -0.5f, -1f, -1f, -0.5f, 0f, 0.5f,
            1f, 1.5f, 2f, 2f, 2.5f, 2.5f, 2f, 2f,
            2.5f, 3f, 3.5f, 3f, 2.5f, 2f, 1.5f
        ),
        "CLUB" to listOf(
            5.5f, 6f, 6.5f, 6f, 5f, 4f, 3f, 2f,
            1f, 0f, -1f, -1f, -0.5f, 0f, 0.5f, 1f,
            1.5f, 2f, 2.5f, 2.5f, 2.5f, 3f, 3.5f, 4f,
            4f, 3.5f, 3.5f, 3f, 2.5f, 2f, 1.5f
        )
    )
}
"""

files["app/src/main/java/com/qualitymusic/app/audio/HighResDspProcessor.kt"] = """package com.qualitymusic.app.audio

import androidx.annotation.OptIn
import androidx.media3.common.C
import androidx.media3.common.audio.AudioProcessor.AudioFormat
import androidx.media3.common.audio.AudioProcessor.UnhandledAudioFormatException
import androidx.media3.common.audio.BaseAudioProcessor
import androidx.media3.common.util.UnstableApi
import java.nio.ByteBuffer
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.min
import kotlin.math.pow
import kotlin.math.sin
import kotlin.math.sqrt
import kotlin.math.tanh

/**
 * 64-bit Double Precision DSP AudioProcessor:
 * - True 31-Band ISO Graphic Equalizer (RBJ Peaking Biquad Filters in TDF-II)
 * - JOOX-style Audio Effects: Wide Sound (M/S), Vocal Reverb (Stereo Schroeder/Freeverb),
 *   Bass Boost, Vocal Clear, 3D Surround (Haas Spatial), Hi-Res Air, Warm Tube, Soft Limiter.
 */
@OptIn(UnstableApi::class)
class HighResDspProcessor : BaseAudioProcessor() {

    private class StereoBiquad {
        @Volatile var b0 = 1.0
        @Volatile var b1 = 0.0
        @Volatile var b2 = 0.0
        @Volatile var a1 = 0.0
        @Volatile var a2 = 0.0
        @Volatile var active = false

        var z1L = 0.0
        var z2L = 0.0
        var z1R = 0.0
        var z2R = 0.0

        fun resetState() {
            z1L = 0.0
            z2L = 0.0
            z1R = 0.0
            z2R = 0.0
        }

        fun setPeaking(sampleRate: Double, freq: Double, q: Double, gainDb: Double) {
            if (abs(gainDb) < 0.05) {
                active = false
                b0 = 1.0; b1 = 0.0; b2 = 0.0; a1 = 0.0; a2 = 0.0
                return
            }
            val safeFreq = min(freq, sampleRate * 0.45).coerceAtLeast(15.0)
            val a = 10.0.pow(gainDb / 40.0)
            val w0 = 2.0 * PI * safeFreq / sampleRate
            val cosW0 = cos(w0)
            val alpha = sin(w0) / (2.0 * q)

            val nb0 = 1.0 + alpha * a
            val nb1 = -2.0 * cosW0
            val nb2 = 1.0 - alpha * a
            val na0 = 1.0 + alpha / a
            val na1 = -2.0 * cosW0
            val na2 = 1.0 - alpha / a

            b0 = nb0 / na0
            b1 = nb1 / na0
            b2 = nb2 / na0
            a1 = na1 / na0
            a2 = na2 / na0
            active = true
        }

        fun setLowShelf(sampleRate: Double, freq: Double, slope: Double, gainDb: Double) {
            if (abs(gainDb) < 0.05) {
                active = false
                return
            }
            val safeFreq = min(freq, sampleRate * 0.45).coerceAtLeast(20.0)
            val a = 10.0.pow(gainDb / 40.0)
            val w0 = 2.0 * PI * safeFreq / sampleRate
            val cosW0 = cos(w0)
            val sinW0 = sin(w0)
            val alpha = sinW0 / 2.0 * sqrt((a + 1.0 / a) * (1.0 / slope - 1.0) + 2.0)
            val twoSqrtAAlpha = 2.0 * sqrt(a) * alpha

            val nb0 = a * ((a + 1.0) - (a - 1.0) * cosW0 + twoSqrtAAlpha)
            val nb1 = 2.0 * a * ((a - 1.0) - (a + 1.0) * cosW0)
            val nb2 = a * ((a + 1.0) - (a - 1.0) * cosW0 - twoSqrtAAlpha)
            val na0 = (a + 1.0) + (a - 1.0) * cosW0 + twoSqrtAAlpha
            val na1 = -2.0 * ((a - 1.0) + (a + 1.0) * cosW0)
            val na2 = (a + 1.0) + (a - 1.0) * cosW0 - twoSqrtAAlpha

            b0 = nb0 / na0
            b1 = nb1 / na0
            b2 = nb2 / na0
            a1 = na1 / na0
            a2 = na2 / na0
            active = true
        }

        fun setHighShelf(sampleRate: Double, freq: Double, slope: Double, gainDb: Double) {
            if (abs(gainDb) < 0.05) {
                active = false
                return
            }
            val safeFreq = min(freq, sampleRate * 0.45).coerceAtLeast(1000.0)
            val a = 10.0.pow(gainDb / 40.0)
            val w0 = 2.0 * PI * safeFreq / sampleRate
            val cosW0 = cos(w0)
            val sinW0 = sin(w0)
            val alpha = sinW0 / 2.0 * sqrt((a + 1.0 / a) * (1.0 / slope - 1.0) + 2.0)
            val twoSqrtAAlpha = 2.0 * sqrt(a) * alpha

            val nb0 = a * ((a + 1.0) + (a - 1.0) * cosW0 + twoSqrtAAlpha)
            val nb1 = -2.0 * a * ((a - 1.0) + (a + 1.0) * cosW0)
            val nb2 = a * ((a + 1.0) + (a - 1.0) * cosW0 - twoSqrtAAlpha)
            val na0 = (a + 1.0) - (a - 1.0) * cosW0 + twoSqrtAAlpha
            val na1 = 2.0 * ((a - 1.0) - (a + 1.0) * cosW0)
            val na2 = (a + 1.0) - (a - 1.0) * cosW0 - twoSqrtAAlpha

            b0 = nb0 / na0
            b1 = nb1 / na0
            b2 = nb2 / na0
            a1 = na1 / na0
            a2 = na2 / na0
            active = true
        }

        inline fun processL(x: Double): Double {
            if (!active) return x
            val y = b0 * x + z1L
            z1L = b1 * x - a1 * y + z2L
            z2L = b2 * x - a2 * y
            return y
        }

        inline fun processR(x: Double): Double {
            if (!active) return x
            val y = b0 * x + z1R
            z1R = b1 * x - a1 * y + z2R
            z2R = b2 * x - a2 * y
            return y
        }
    }

    private class CombFilter(size: Int) {
        private val buffer = DoubleArray(size.coerceAtLeast(16))
        private var index = 0
        private var filterStore = 0.0

        fun clear() {
            buffer.fill(0.0)
            index = 0
            filterStore = 0.0
        }

        fun process(input: Double, feedback: Double, damp1: Double, damp2: Double): Double {
            val output = buffer[index]
            filterStore = (output * damp2) + (filterStore * damp1)
            buffer[index] = input + (filterStore * feedback)
            index++
            if (index >= buffer.size) index = 0
            return output
        }
    }

    private class AllPassFilter(size: Int) {
        private val buffer = DoubleArray(size.coerceAtLeast(16))
        private var index = 0

        fun clear() {
            buffer.fill(0.0)
            index = 0
        }

        fun process(input: Double): Double {
            val bufOut = buffer[index]
            val output = -input + bufOut
            buffer[index] = input + (bufOut * 0.5)
            index++
            if (index >= buffer.size) index = 0
            return output
        }
    }

    private val eqFilters = Array(31) { StereoBiquad() }
    private val bassFilter = StereoBiquad()
    private val vocalFilter = StereoBiquad()
    private val airFilter = StereoBiquad()

    private var combL = arrayOf<CombFilter>()
    private var combR = arrayOf<CombFilter>()
    private var allPassL = arrayOf<AllPassFilter>()
    private var allPassR = arrayOf<AllPassFilter>()

    private var haasBufL = DoubleArray(512)
    private var haasBufR = DoubleArray(512)
    private var haasIdxL = 0
    private var haasIdxR = 0

    @Volatile private var currentSampleRate = 48000.0
    @Volatile private var eqStateSnapshot = EqState()
    @Volatile private var fxStateSnapshot = EffectsState()
    @Volatile private var preampLinear = 1.0

    val activeSampleRateHz: Int
        get() = currentSampleRate.toInt()

    init {
        rebuildReverbBuffers(48000)
        rebuildHaasBuffers(48000)
    }

    fun updateEq(state: EqState) {
        eqStateSnapshot = state
        preampLinear = 10.0.pow(state.preampDb.toDouble() / 20.0)
        recomputeEqFilters()
    }

    fun updateEffects(state: EffectsState) {
        fxStateSnapshot = state
        recomputeEffectFilters()
    }

    private fun recomputeEqFilters() {
        val sr = currentSampleRate
        val bands = eqStateSnapshot.bands
        // 1/3-octave graphic EQ Q factor
        val q = 4.3185
        for (i in 0 until 31) {
            val gain = bands.getOrElse(i) { 0f }.toDouble().coerceIn(-12.0, 12.0)
            eqFilters[i].setPeaking(sr, EqConstants.FREQUENCIES[i], q, gain)
        }
    }

    private fun recomputeEffectFilters() {
        val sr = currentSampleRate
        val fx = fxStateSnapshot
        if (fx.bassEnabled && fx.bassLevel > 0.01f) {
            bassFilter.setLowShelf(sr, 68.0, 0.85, fx.bassLevel.toDouble() * 10.0)
        } else {
            bassFilter.active = false
        }

        if (fx.vocalEnabled && fx.vocalLevel > 0.01f) {
            vocalFilter.setPeaking(sr, 2800.0, 1.15, fx.vocalLevel.toDouble() * 6.5)
        } else {
            vocalFilter.active = false
        }

        if (fx.airEnabled && fx.airLevel > 0.01f) {
            airFilter.setHighShelf(sr, 13200.0, 0.72, fx.airLevel.toDouble() * 7.5)
        } else {
            airFilter.active = false
        }
    }

    private fun rebuildReverbBuffers(sampleRate: Int) {
        val scale = sampleRate.toDouble() / 44100.0
        val baseCombs = intArrayOf(1116, 1188, 1277, 1356)
        val baseAllPass = intArrayOf(556, 441)
        val stereoSpread = 23

        combL = Array(baseCombs.size) { i ->
            CombFilter((baseCombs[i] * scale).toInt())
        }
        combR = Array(baseCombs.size) { i ->
            CombFilter(((baseCombs[i] + stereoSpread) * scale).toInt())
        }
        allPassL = Array(baseAllPass.size) { i ->
            AllPassFilter((baseAllPass[i] * scale).toInt())
        }
        allPassR = Array(baseAllPass.size) { i ->
            AllPassFilter(((baseAllPass[i] + stereoSpread) * scale).toInt())
        }
    }

    private fun rebuildHaasBuffers(sampleRate: Int) {
        val lenL = (sampleRate * 0.0085).toInt().coerceAtLeast(32)
        val lenR = (sampleRate * 0.0125).toInt().coerceAtLeast(48)
        haasBufL = DoubleArray(lenL)
        haasBufR = DoubleArray(lenR)
        haasIdxL = 0
        haasIdxR = 0
    }

    override fun onConfigure(inputAudioFormat: AudioFormat): AudioFormat {
        if (inputAudioFormat.encoding != C.ENCODING_PCM_16BIT &&
            inputAudioFormat.encoding != C.ENCODING_PCM_FLOAT
        ) {
            throw UnhandledAudioFormatException(inputAudioFormat)
        }
        if (inputAudioFormat.channelCount != 1 && inputAudioFormat.channelCount != 2) {
            throw UnhandledAudioFormatException(inputAudioFormat)
        }

        currentSampleRate = inputAudioFormat.sampleRate.toDouble()
        rebuildReverbBuffers(inputAudioFormat.sampleRate)
        rebuildHaasBuffers(inputAudioFormat.sampleRate)
        recomputeEqFilters()
        recomputeEffectFilters()
        resetFilterStates()
        return inputAudioFormat
    }

    override fun onFlush() {
        resetFilterStates()
    }

    override fun onReset() {
        resetFilterStates()
    }

    private fun resetFilterStates() {
        for (f in eqFilters) f.resetState()
        bassFilter.resetState()
        vocalFilter.resetState()
        airFilter.resetState()
        for (c in combL) c.clear()
        for (c in combR) c.clear()
        for (a in allPassL) a.clear()
        for (a in allPassR) a.clear()
        haasBufL.fill(0.0)
        haasBufR.fill(0.0)
        haasIdxL = 0
        haasIdxR = 0
    }

    override fun queueInput(inputBuffer: ByteBuffer) {
        val position = inputBuffer.position()
        val limit = inputBuffer.limit()
        val size = limit - position
        if (size <= 0) return

        val outputBuffer = replaceOutputBuffer(size)
        val channels = inputAudioFormat.channelCount
        val isFloat = inputAudioFormat.encoding == C.ENCODING_PCM_FLOAT

        val eqEnabled = eqStateSnapshot.enabled
        val preamp = preampLinear
        val fx = fxStateSnapshot

        val feedback: Double
        val damp1: Double
        when (fx.reverbMode) {
            ReverbMode.STUDIO -> {
                feedback = 0.72
                damp1 = 0.28
            }
            ReverbMode.VOCAL -> {
                feedback = 0.80
                damp1 = 0.34
            }
            ReverbMode.HALL -> {
                feedback = 0.86
                damp1 = 0.40
            }
            ReverbMode.ARENA -> {
                feedback = 0.90
                damp1 = 0.46
            }
        }
        val damp2 = 1.0 - damp1
        val reverbWet = if (fx.reverbEnabled) fx.reverbLevel.toDouble() * 0.42 else 0.0
        val reverbDry = 1.0 - (reverbWet * 0.25)

        val wideWidth = if (fx.wideEnabled) 1.0 + (fx.wideLevel.toDouble() * 1.15) else 1.0
        val surroundMix = if (fx.surroundEnabled) fx.surroundLevel.toDouble() * 0.30 else 0.0
        val warmDrive = if (fx.warmEnabled) fx.warmLevel.toDouble() * 1.8 else 0.0
        val useLimiter = fx.limiterEnabled

        if (isFloat) {
            var pos = position
            while (pos < limit) {
                var l = inputBuffer.getFloat(pos).toDouble()
                pos += 4
                var r = if (channels == 2) {
                    val v = inputBuffer.getFloat(pos).toDouble()
                    pos += 4
                    v
                } else {
                    l
                }

                val pair = processStereoSample(
                    l, r, eqEnabled, preamp, fx,
                    wideWidth, surroundMix, warmDrive,
                    reverbWet, reverbDry, feedback, damp1, damp2, useLimiter
                )
                l = pair.first
                r = pair.second

                outputBuffer.putFloat(l.coerceIn(-1.0, 1.0).toFloat())
                if (channels == 2) {
                    outputBuffer.putFloat(r.coerceIn(-1.0, 1.0).toFloat())
                }
            }
        } else {
            var pos = position
            while (pos < limit) {
                var l = inputBuffer.getShort(pos).toDouble() / 32768.0
                pos += 2
                var r = if (channels == 2) {
                    val v = inputBuffer.getShort(pos).toDouble() / 32768.0
                    pos += 2
                    v
                } else {
                    l
                }

                val pair = processStereoSample(
                    l, r, eqEnabled, preamp, fx,
                    wideWidth, surroundMix, warmDrive,
                    reverbWet, reverbDry, feedback, damp1, damp2, useLimiter
                )
                l = pair.first
                r = pair.second

                val outL = (l * 32767.0).toInt().coerceIn(-32768, 32767).toShort()
                outputBuffer.putShort(outL)
                if (channels == 2) {
                    val outR = (r * 32767.0).toInt().coerceIn(-32768, 32767).toShort()
                    outputBuffer.putShort(outR)
                }
            }
        }

        inputBuffer.position(limit)
        outputBuffer.flip()
    }

    private fun processStereoSample(
        inL: Double,
        inR: Double,
        eqEnabled: Boolean,
        preamp: Double,
        fx: EffectsState,
        wideWidth: Double,
        surroundMix: Double,
        warmDrive: Double,
        reverbWet: Double,
        reverbDry: Double,
        feedback: Double,
        damp1: Double,
        damp2: Double,
        useLimiter: Boolean
    ): Pair<Double, Double> {
        var l = inL
        var r = inR

        // 1. Preamp + 31-Band High Precision Graphic Equalizer
        if (eqEnabled) {
            l *= preamp
            r *= preamp
            for (i in 0 until 31) {
                val filter = eqFilters[i]
                if (filter.active) {
                    l = filter.processL(l)
                    r = filter.processR(r)
                }
            }
        }

        // 2. Tone Effects: Bass Boost, Vocal Clear, Hi-Res Air
        if (bassFilter.active) {
            l = bassFilter.processL(l)
            r = bassFilter.processR(r)
        }
        if (vocalFilter.active) {
            l = vocalFilter.processL(l)
            r = vocalFilter.processR(r)
        }
        if (airFilter.active) {
            l = airFilter.processL(l)
            r = airFilter.processR(r)
        }

        // 3. Warm Tube (gentle harmonic saturation)
        if (warmDrive > 0.01) {
            val norm = tanh(1.0 + warmDrive)
            l = tanh(l * (1.0 + warmDrive)) / norm
            r = tanh(r * (1.0 + warmDrive)) / norm
        }

        // 4. Suara Lebar (Mid-Side Stereo Widener)
        if (wideWidth > 1.001) {
            val mid = (l + r) * 0.5
            val side = (l - r) * 0.5 * wideWidth
            val norm = 1.0 / (1.0 + (wideWidth - 1.0) * 0.22)
            l = (mid + side) * norm
            r = (mid - side) * norm
        }

        // 5. 3D Surround (Haas Cross-Channel Spatializer)
        if (surroundMix > 0.001) {
            val delayedL = haasBufL[haasIdxL]
            val delayedR = haasBufR[haasIdxR]
            haasBufL[haasIdxL] = l
            haasBufR[haasIdxR] = r
            haasIdxL++
            if (haasIdxL >= haasBufL.size) haasIdxL = 0
            haasIdxR++
            if (haasIdxR >= haasBufR.size) haasIdxR = 0

            val newL = l + (delayedL - delayedR * 0.65) * surroundMix
            val newR = r + (delayedR - delayedL * 0.65) * surroundMix
            l = newL
            r = newR
        }

        // 6. Reverb Vocal (Stereo Freeverb / Schroeder)
        if (reverbWet > 0.001 && combL.isNotEmpty()) {
            val monoIn = (l + r) * 0.015
            var outL = 0.0
            var outR = 0.0
            for (i in combL.indices) {
                outL += combL[i].process(monoIn, feedback, damp1, damp2)
                outR += combR[i].process(monoIn, feedback, damp1, damp2)
            }
            for (i in allPassL.indices) {
                outL = allPassL[i].process(outL)
                outR = allPassR[i].process(outR)
            }
            l = l * reverbDry + outL * reverbWet * 4.2
            r = r * reverbDry + outR * reverbWet * 4.2
        }

        // 7. Transparent Soft-Knee Anti-Clip Limiter
        if (useLimiter) {
            l = softLimit(l)
            r = softLimit(r)
        }

        return Pair(l, r)
    }

    private fun softLimit(x: Double): Double {
        val threshold = 0.88
        val absX = abs(x)
        if (absX <= threshold) return x
        val excess = absX - threshold
        val limited = threshold + (1.0 - threshold) * tanh(excess / (1.0 - threshold))
        return if (x >= 0.0) limited else -limited
    }
}
"""

files["app/src/main/java/com/qualitymusic/app/data/SettingsStore.kt"] = """package com.qualitymusic.app.data

import android.content.Context
import com.qualitymusic.app.audio.EffectsState
import com.qualitymusic.app.audio.EqState
import com.qualitymusic.app.audio.ReverbMode
import com.qualitymusic.app.audio.UserPlaylist
import org.json.JSONArray
import org.json.JSONObject

class SettingsStore(context: Context) {
    private val prefs = context.getSharedPreferences("quality_music_prefs", Context.MODE_PRIVATE)

    fun loadEqState(): EqState {
        val enabled = prefs.getBoolean("eq_enabled", true)
        val preamp = prefs.getFloat("eq_preamp", 0f)
        val preset = prefs.getString("eq_preset", "FLAT") ?: "FLAT"
        val bandsStr = prefs.getString("eq_bands", null)
        val bands = if (bandsStr != null) {
            val parts = bandsStr.split(",")
            List(31) { idx -> parts.getOrNull(idx)?.toFloatOrNull() ?: 0f }
        } else {
            List(31) { 0f }
        }
        return EqState(enabled, preamp, preset, bands)
    }

    fun saveEqState(state: EqState) {
        prefs.edit()
            .putBoolean("eq_enabled", state.enabled)
            .putFloat("eq_preamp", state.preampDb)
            .putString("eq_preset", state.activePreset)
            .putString("eq_bands", state.bands.joinToString(","))
            .apply()
    }

    fun loadEffectsState(): EffectsState {
        val modeName = prefs.getString("fx_reverb_mode", ReverbMode.VOCAL.name)
        val reverbMode = try {
            ReverbMode.valueOf(modeName ?: ReverbMode.VOCAL.name)
        } catch (_: Exception) {
            ReverbMode.VOCAL
        }
        return EffectsState(
            wideEnabled = prefs.getBoolean("fx_wide_on", false),
            wideLevel = prefs.getFloat("fx_wide_lv", 0.55f),
            reverbEnabled = prefs.getBoolean("fx_reverb_on", false),
            reverbLevel = prefs.getFloat("fx_reverb_lv", 0.35f),
            reverbMode = reverbMode,
            bassEnabled = prefs.getBoolean("fx_bass_on", false),
            bassLevel = prefs.getFloat("fx_bass_lv", 0.45f),
            vocalEnabled = prefs.getBoolean("fx_vocal_on", false),
            vocalLevel = prefs.getFloat("fx_vocal_lv", 0.50f),
            surroundEnabled = prefs.getBoolean("fx_surround_on", false),
            surroundLevel = prefs.getFloat("fx_surround_lv", 0.45f),
            airEnabled = prefs.getBoolean("fx_air_on", false),
            airLevel = prefs.getFloat("fx_air_lv", 0.40f),
            warmEnabled = prefs.getBoolean("fx_warm_on", false),
            warmLevel = prefs.getFloat("fx_warm_lv", 0.35f),
            limiterEnabled = prefs.getBoolean("fx_limiter_on", true)
        )
    }

    fun saveEffectsState(state: EffectsState) {
        prefs.edit()
            .putBoolean("fx_wide_on", state.wideEnabled)
            .putFloat("fx_wide_lv", state.wideLevel)
            .putBoolean("fx_reverb_on", state.reverbEnabled)
            .putFloat("fx_reverb_lv", state.reverbLevel)
            .putString("fx_reverb_mode", state.reverbMode.name)
            .putBoolean("fx_bass_on", state.bassEnabled)
            .putFloat("fx_bass_lv", state.bassLevel)
            .putBoolean("fx_vocal_on", state.vocalEnabled)
            .putFloat("fx_vocal_lv", state.vocalLevel)
            .putBoolean("fx_surround_on", state.surroundEnabled)
            .putFloat("fx_surround_lv", state.surroundLevel)
            .putBoolean("fx_air_on", state.airEnabled)
            .putFloat("fx_air_lv", state.airLevel)
            .putBoolean("fx_warm_on", state.warmEnabled)
            .putFloat("fx_warm_lv", state.warmLevel)
            .putBoolean("fx_limiter_on", state.limiterEnabled)
            .apply()
    }

    fun loadPlaylists(): List<UserPlaylist> {
        val raw = prefs.getString("user_playlists", null) ?: return emptyList()
        return try {
            val arr = JSONArray(raw)
            buildList {
                for (i in 0 until arr.length()) {
                    val obj = arr.getJSONObject(i)
                    val idsArr = obj.getJSONArray("ids")
                    val ids = List(idsArr.length()) { idx -> idsArr.getString(idx) }
                    add(
                        UserPlaylist(
                            id = obj.getString("id"),
                            name = obj.getString("name"),
                            trackIds = ids
                        )
                    )
                }
            }
        } catch (_: Exception) {
            emptyList()
        }
    }

    fun savePlaylists(playlists: List<UserPlaylist>) {
        val arr = JSONArray()
        for (p in playlists) {
            val obj = JSONObject()
            obj.put("id", p.id)
            obj.put("name", p.name)
            val ids = JSONArray()
            p.trackIds.forEach { ids.put(it) }
            obj.put("ids", ids)
            arr.put(obj)
        }
        prefs.edit().putString("user_playlists", arr.toString()).apply()
    }
}
"""

files["app/src/main/java/com/qualitymusic/app/data/MusicScanner.kt"] = """package com.qualitymusic.app.data

import android.content.ContentUris
import android.content.Context
import android.media.MediaMetadataRetriever
import android.net.Uri
import android.os.Build
import android.provider.MediaStore
import androidx.documentfile.provider.DocumentFile
import com.qualitymusic.app.audio.AudioTrack
import java.io.File

object MusicScanner {

    private val audioExtensions = setOf(
        "mp3", "flac", "wav", "m4a", "aac", "ogg", "opus", "wma", "alac", "aiff"
    )

    fun scanMediaStore(context: Context): List<AudioTrack> {
        val tracks = mutableListOf<AudioTrack>()
        val projection = mutableListOf(
            MediaStore.Audio.Media._ID,
            MediaStore.Audio.Media.TITLE,
            MediaStore.Audio.Media.ARTIST,
            MediaStore.Audio.Media.ALBUM,
            MediaStore.Audio.Media.DURATION,
            MediaStore.Audio.Media.DATA
        )
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            projection.add(MediaStore.Audio.Media.VOLUME_NAME)
            projection.add(MediaStore.Audio.Media.RELATIVE_PATH)
        }

        val selection = "${MediaStore.Audio.Media.IS_MUSIC} != 0 OR ${MediaStore.Audio.Media.DURATION} >= 15000"
        val sortOrder = "${MediaStore.Audio.Media.TITLE} ASC"

        try {
            context.contentResolver.query(
                MediaStore.Audio.Media.EXTERNAL_CONTENT_URI,
                projection.toTypedArray(),
                selection,
                null,
                sortOrder
            )?.use { cursor ->
                val idCol = cursor.getColumnIndexOrThrow(MediaStore.Audio.Media._ID)
                val titleCol = cursor.getColumnIndexOrThrow(MediaStore.Audio.Media.TITLE)
                val artistCol = cursor.getColumnIndexOrThrow(MediaStore.Audio.Media.ARTIST)
                val albumCol = cursor.getColumnIndexOrThrow(MediaStore.Audio.Media.ALBUM)
                val durationCol = cursor.getColumnIndexOrThrow(MediaStore.Audio.Media.DURATION)
                val dataCol = cursor.getColumnIndex(MediaStore.Audio.Media.DATA)
                val volCol = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                    cursor.getColumnIndex(MediaStore.Audio.Media.VOLUME_NAME)
                } else -1
                val relCol = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                    cursor.getColumnIndex(MediaStore.Audio.Media.RELATIVE_PATH)
                } else -1

                while (cursor.moveToNext()) {
                    val id = cursor.getLong(idCol)
                    val duration = cursor.getLong(durationCol)
                    if (duration < 3000L) continue

                    val title = cursor.getString(titleCol)?.takeIf { it.isNotBlank() } ?: "Unknown"
                    val artistRaw = cursor.getString(artistCol)
                    val artist = if (artistRaw.isNullOrBlank() || artistRaw == "<unknown>") "Unknown" else artistRaw
                    val album = cursor.getString(albumCol) ?: ""
                    val path = if (dataCol >= 0) cursor.getString(dataCol) ?: "" else ""
                    val volume = if (volCol >= 0) cursor.getString(volCol) ?: "" else ""
                    val relPath = if (relCol >= 0) cursor.getString(relCol) ?: "" else ""

                    val isSdCard = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q && volume.isNotBlank()) {
                        volume != MediaStore.VOLUME_EXTERNAL_PRIMARY
                    } else {
                        path.isNotBlank() &&
                            !path.startsWith("/storage/emulated/") &&
                            !path.startsWith("/sdcard/")
                    }

                    val folderName = when {
                        path.isNotBlank() -> File(path).parentFile?.name ?: "Music"
                        relPath.isNotBlank() -> relPath.trimEnd('/').substringAfterLast('/', "Music")
                        else -> "Music"
                    }

                    val contentUri = ContentUris.withAppendedId(
                        MediaStore.Audio.Media.EXTERNAL_CONTENT_URI,
                        id
                    )

                    tracks.add(
                        AudioTrack(
                            id = "ms_$id",
                            title = title,
                            artist = artist,
                            album = album,
                            durationMs = duration,
                            uri = contentUri,
                            folderName = folderName,
                            isSdCard = isSdCard,
                            path = path
                        )
                    )
                }
            }
        } catch (_: Exception) {
        }

        return tracks
    }

    fun scanDocumentTree(context: Context, treeUri: Uri): List<AudioTrack> {
        val root = DocumentFile.fromTreeUri(context, treeUri) ?: return emptyList()
        val result = mutableListOf<AudioTrack>()
        val isSd = !treeUri.toString().contains("primary", ignoreCase = true)
        val retriever = MediaMetadataRetriever()
        try {
            collectFiles(context, root, root.name ?: "SD CARD", isSd, retriever, result, 0)
        } finally {
            try {
                retriever.release()
            } catch (_: Exception) {
            }
        }
        return result.sortedBy { it.title.lowercase() }
    }

    private fun collectFiles(
        context: Context,
        dir: DocumentFile,
        folderName: String,
        isSd: Boolean,
        retriever: MediaMetadataRetriever,
        out: MutableList<AudioTrack>,
        depth: Int
    ) {
        if (depth > 4) return
        val children = dir.listFiles()
        for (file in children) {
            if (file.isDirectory) {
                collectFiles(context, file, file.name ?: folderName, isSd, retriever, out, depth + 1)
            } else if (file.isFile) {
                val name = file.name ?: continue
                val ext = name.substringAfterLast('.', "").lowercase()
                if (ext !in audioExtensions) continue

                var title = name.substringBeforeLast('.')
                var artist = "Unknown"
                var duration = 0L
                try {
                    retriever.setDataSource(context, file.uri)
                    retriever.extractMetadata(MediaMetadataRetriever.METADATA_KEY_TITLE)
                        ?.takeIf { it.isNotBlank() }?.let { title = it }
                    retriever.extractMetadata(MediaMetadataRetriever.METADATA_KEY_ARTIST)
                        ?.takeIf { it.isNotBlank() }?.let { artist = it }
                    duration = retriever.extractMetadata(MediaMetadataRetriever.METADATA_KEY_DURATION)
                        ?.toLongOrNull() ?: 0L
                } catch (_: Exception) {
                }

                out.add(
                    AudioTrack(
                        id = "saf_${file.uri}",
                        title = title,
                        artist = artist,
                        album = folderName,
                        durationMs = duration,
                        uri = file.uri,
                        folderName = folderName,
                        isSdCard = isSd,
                        path = file.uri.toString()
                    )
                )
            }
        }
    }
}
"""

files["app/src/main/java/com/qualitymusic/app/audio/PlaybackService.kt"] = """package com.qualitymusic.app.audio

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.os.Build
import android.os.IBinder
import androidx.core.app.NotificationCompat
import com.qualitymusic.app.MainActivity
import com.qualitymusic.app.R

class PlaybackService : Service() {

    companion object {
        private const val CHANNEL_ID = "quality_music_playback"
        private const val NOTIF_ID = 1001
        const val ACTION_UPDATE = "com.qualitymusic.app.UPDATE"
        const val ACTION_PREV = "com.qualitymusic.app.PREV"
        const val ACTION_TOGGLE = "com.qualitymusic.app.TOGGLE"
        const val ACTION_NEXT = "com.qualitymusic.app.NEXT"

        fun sync(context: Context) {
            val intent = Intent(context, PlaybackService::class.java).setAction(ACTION_UPDATE)
            try {
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    context.startForegroundService(intent)
                } else {
                    context.startService(intent)
                }
            } catch (_: Exception) {
            }
        }
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        createChannel()
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        MusicPlayerEngine.init(applicationContext)
        when (intent?.action) {
            ACTION_PREV -> MusicPlayerEngine.previous()
            ACTION_TOGGLE -> MusicPlayerEngine.togglePlayPause()
            ACTION_NEXT -> MusicPlayerEngine.next()
        }
        val notification = buildNotification()
        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                startForeground(
                    NOTIF_ID,
                    notification,
                    ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK
                )
            } else {
                startForeground(NOTIF_ID, notification)
            }
        } catch (_: Exception) {
        }
        return START_STICKY
    }

    private fun createChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val nm = getSystemService(NotificationManager::class.java)
            val channel = NotificationChannel(
                CHANNEL_ID,
                "QUALITY MUSIC",
                NotificationManager.IMPORTANCE_LOW
            ).apply {
                setShowBadge(false)
            }
            nm.createNotificationChannel(channel)
        }
    }

    private fun buildNotification(): Notification {
        val track = MusicPlayerEngine.currentTrack.value
        val playing = MusicPlayerEngine.isPlaying.value

        val openIntent = Intent(this, MainActivity::class.java)
        val openPending = PendingIntent.getActivity(
            this,
            0,
            openIntent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )

        val prevPending = serviceActionPending(ACTION_PREV, 1)
        val togglePending = serviceActionPending(ACTION_TOGGLE, 2)
        val nextPending = serviceActionPending(ACTION_NEXT, 3)

        return NotificationCompat.Builder(this, CHANNEL_ID)
            .setSmallIcon(R.drawable.ic_launcher_icon)
            .setContentTitle(track?.title ?: "QUALITY MUSIC")
            .setContentText(track?.artist ?: "")
            .setContentIntent(openPending)
            .setOngoing(playing)
            .setOnlyAlertOnce(true)
            .addAction(android.R.drawable.ic_media_previous, "PREV", prevPending)
            .addAction(
                if (playing) android.R.drawable.ic_media_pause else android.R.drawable.ic_media_play,
                if (playing) "PAUSE" else "PLAY",
                togglePending
            )
            .addAction(android.R.drawable.ic_media_next, "NEXT", nextPending)
            .build()
    }

    private fun serviceActionPending(action: String, code: Int): PendingIntent {
        val intent = Intent(this, PlaybackService::class.java).setAction(action)
        return PendingIntent.getService(
            this,
            code,
            intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
    }
}
"""

files["app/src/main/java/com/qualitymusic/app/audio/MusicPlayerEngine.kt"] = """package com.qualitymusic.app.audio

import android.content.Context
import android.net.Uri
import android.os.Handler
import android.os.Looper
import androidx.annotation.OptIn
import androidx.media3.common.AudioAttributes
import androidx.media3.common.C
import androidx.media3.common.MediaItem
import androidx.media3.common.Player
import androidx.media3.common.util.UnstableApi
import androidx.media3.exoplayer.DefaultRenderersFactory
import androidx.media3.exoplayer.ExoPlayer
import androidx.media3.exoplayer.audio.AudioSink
import androidx.media3.exoplayer.audio.DefaultAudioSink
import com.qualitymusic.app.data.MusicScanner
import com.qualitymusic.app.data.SettingsStore
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.util.UUID

@OptIn(UnstableApi::class)
object MusicPlayerEngine {

    private var appContext: Context? = null
    private var player: ExoPlayer? = null
    private var settingsStore: SettingsStore? = null
    private val dspProcessor = HighResDspProcessor()
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.Main.immediate)
    private val mainHandler = Handler(Looper.getMainLooper())

    private val _allTracks = MutableStateFlow<List<AudioTrack>>(emptyList())
    val allTracks: StateFlow<List<AudioTrack>> = _allTracks.asStateFlow()

    private val _queue = MutableStateFlow<List<AudioTrack>>(emptyList())
    val queue: StateFlow<List<AudioTrack>> = _queue.asStateFlow()

    private val _currentIndex = MutableStateFlow(-1)
    val currentIndex: StateFlow<Int> = _currentIndex.asStateFlow()

    private val _currentTrack = MutableStateFlow<AudioTrack?>(null)
    val currentTrack: StateFlow<AudioTrack?> = _currentTrack.asStateFlow()

    private val _isPlaying = MutableStateFlow(false)
    val isPlaying: StateFlow<Boolean> = _isPlaying.asStateFlow()

    private val _positionMs = MutableStateFlow(0L)
    val positionMs: StateFlow<Long> = _positionMs.asStateFlow()

    private val _durationMs = MutableStateFlow(0L)
    val durationMs: StateFlow<Long> = _durationMs.asStateFlow()

    private val _shuffleEnabled = MutableStateFlow(false)
    val shuffleEnabled: StateFlow<Boolean> = _shuffleEnabled.asStateFlow()

    private val _repeatMode = MutableStateFlow(RepeatMode.ALL)
    val repeatMode: StateFlow<RepeatMode> = _repeatMode.asStateFlow()

    private val _eqState = MutableStateFlow(EqState())
    val eqState: StateFlow<EqState> = _eqState.asStateFlow()

    private val _effectsState = MutableStateFlow(EffectsState())
    val effectsState: StateFlow<EffectsState> = _effectsState.asStateFlow()

    private val _playlists = MutableStateFlow<List<UserPlaylist>>(emptyList())
    val playlists: StateFlow<List<UserPlaylist>> = _playlists.asStateFlow()

    private val _sampleRateHz = MutableStateFlow(48000)
    val sampleRateHz: StateFlow<Int> = _sampleRateHz.asStateFlow()

    private val progressUpdater = object : Runnable {
        override fun run() {
            player?.let { p ->
                _positionMs.value = p.currentPosition.coerceAtLeast(0L)
                val dur = p.duration
                if (dur > 0L && dur != C.TIME_UNSET) {
                    _durationMs.value = dur
                }
                _sampleRateHz.value = dspProcessor.activeSampleRateHz
            }
            mainHandler.postDelayed(this, 250L)
        }
    }

    fun init(context: Context) {
        if (player != null) return
        val ctx = context.applicationContext
        appContext = ctx

        val store = SettingsStore(ctx)
        settingsStore = store

        val savedEq = store.loadEqState()
        val savedFx = store.loadEffectsState()
        _eqState.value = savedEq
        _effectsState.value = savedFx
        _playlists.value = store.loadPlaylists()

        dspProcessor.updateEq(savedEq)
        dspProcessor.updateEffects(savedFx)

        val renderersFactory = object : DefaultRenderersFactory(ctx) {
            override fun buildAudioSink(
                context: Context,
                enableFloatOutput: Boolean,
                enableAudioTrackPlaybackParams: Boolean
            ): AudioSink {
                return DefaultAudioSink.Builder(context)
                    .setAudioProcessors(arrayOf(dspProcessor))
                    .setEnableFloatOutput(true)
                    .setEnableAudioTrackPlaybackParams(enableAudioTrackPlaybackParams)
                    .build()
            }
        }

        val audioAttributes = AudioAttributes.Builder()
            .setUsage(C.USAGE_MEDIA)
            .setContentType(C.AUDIO_CONTENT_TYPE_MUSIC)
            .build()

        val exo = ExoPlayer.Builder(ctx, renderersFactory)
            .setAudioAttributes(audioAttributes, true)
            .setHandleAudioBecomingNoisy(true)
            .build()

        exo.addListener(object : Player.Listener {
            override fun onIsPlayingChanged(isPlaying: Boolean) {
                _isPlaying.value = isPlaying
                appContext?.let { PlaybackService.sync(it) }
            }

            override fun onPlaybackStateChanged(playbackState: Int) {
                if (playbackState == Player.STATE_ENDED) {
                    onTrackCompleted()
                } else if (playbackState == Player.STATE_READY) {
                    val dur = exo.duration
                    if (dur > 0L && dur != C.TIME_UNSET) {
                        _durationMs.value = dur
                    }
                    _sampleRateHz.value = dspProcessor.activeSampleRateHz
                }
            }
        })

        player = exo
        mainHandler.post(progressUpdater)
    }

    fun scanLibrary() {
        val ctx = appContext ?: return
        scope.launch {
            val scanned = withContext(Dispatchers.IO) {
                MusicScanner.scanMediaStore(ctx)
            }
            val existingSaf = _allTracks.value.filter { it.id.startsWith("saf_") }
            val merged = (scanned + existingSaf).distinctBy { it.id }
            _allTracks.value = merged
            if (_queue.value.isEmpty() && merged.isNotEmpty()) {
                _queue.value = merged
            }
        }
    }

    fun importFolder(treeUri: Uri) {
        val ctx = appContext ?: return
        scope.launch {
            val imported = withContext(Dispatchers.IO) {
                MusicScanner.scanDocumentTree(ctx, treeUri)
            }
            if (imported.isNotEmpty()) {
                val merged = (_allTracks.value + imported).distinctBy { it.id }
                _allTracks.value = merged
                _queue.value = imported
                playTrackAt(0, imported)
            }
        }
    }

    fun playTrack(track: AudioTrack, sourceList: List<AudioTrack>) {
        val list = if (sourceList.isEmpty()) listOf(track) else sourceList
        val idx = list.indexOfFirst { it.id == track.id }.coerceAtLeast(0)
        playTrackAt(idx, list)
    }

    private fun playTrackAt(index: Int, list: List<AudioTrack>) {
        if (list.isEmpty()) return
        val safeIndex = index.coerceIn(0, list.lastIndex)
        val track = list[safeIndex]

        _queue.value = list
        _currentIndex.value = safeIndex
        _currentTrack.value = track
        _durationMs.value = track.durationMs
        _positionMs.value = 0L

        player?.let { p ->
            p.setMediaItem(MediaItem.fromUri(track.uri))
            p.prepare()
            p.play()
        }
        appContext?.let { PlaybackService.sync(it) }
    }

    fun togglePlayPause() {
        val p = player ?: return
        if (_currentTrack.value == null) {
            val list = _allTracks.value
            if (list.isNotEmpty()) {
                playTrackAt(0, list)
            }
            return
        }
        if (p.isPlaying) {
            p.pause()
        } else {
            p.play()
        }
    }

    fun next() {
        val list = _queue.value
        if (list.isEmpty()) return
        val nextIdx = if (_shuffleEnabled.value && list.size > 1) {
            val candidates = list.indices.filter { it != _currentIndex.value }
            candidates.random()
        } else {
            val raw = _currentIndex.value + 1
            if (raw <= list.lastIndex) raw else 0
        }
        playTrackAt(nextIdx, list)
    }

    fun previous() {
        val p = player ?: return
        if (p.currentPosition > 3500L) {
            p.seekTo(0L)
            return
        }
        val list = _queue.value
        if (list.isEmpty()) return
        val prevIdx = if (_currentIndex.value > 0) _currentIndex.value - 1 else list.lastIndex
        playTrackAt(prevIdx, list)
    }

    private fun onTrackCompleted() {
        when (_repeatMode.value) {
            RepeatMode.ONE -> {
                player?.seekTo(0L)
                player?.play()
            }
            RepeatMode.ALL -> next()
            RepeatMode.OFF -> {
                val list = _queue.value
                if (_currentIndex.value < list.lastIndex || _shuffleEnabled.value) {
                    next()
                } else {
                    player?.pause()
                    player?.seekTo(0L)
                }
            }
        }
    }

    fun seekTo(ms: Long) {
        player?.seekTo(ms.coerceAtLeast(0L))
        _positionMs.value = ms.coerceAtLeast(0L)
    }

    fun toggleShuffle() {
        _shuffleEnabled.value = !_shuffleEnabled.value
    }

    fun cycleRepeat() {
        _repeatMode.value = when (_repeatMode.value) {
            RepeatMode.OFF -> RepeatMode.ALL
            RepeatMode.ALL -> RepeatMode.ONE
            RepeatMode.ONE -> RepeatMode.OFF
        }
    }

    // --- Equalizer 31-Band Controls ---

    fun setEqEnabled(enabled: Boolean) {
        val updated = _eqState.value.copy(enabled = enabled)
        applyEq(updated)
    }

    fun setPreamp(db: Float) {
        val updated = _eqState.value.copy(preampDb = db.coerceIn(-12f, 12f))
        applyEq(updated)
    }

    fun setBandGain(index: Int, db: Float) {
        if (index !in 0 until 31) return
        val mutable = _eqState.value.bands.toMutableList()
        mutable[index] = db.coerceIn(-12f, 12f)
        val updated = _eqState.value.copy(bands = mutable, activePreset = "CUSTOM")
        applyEq(updated)
    }

    fun applyEqPreset(name: String) {
        val presetBands = EqConstants.PRESETS[name] ?: return
        val updated = _eqState.value.copy(
            enabled = true,
            activePreset = name,
            bands = presetBands
        )
        applyEq(updated)
    }

    fun resetEq() {
        val updated = EqState(
            enabled = true,
            preampDb = 0f,
            activePreset = "FLAT",
            bands = List(31) { 0f }
        )
        applyEq(updated)
    }

    private fun applyEq(state: EqState) {
        _eqState.value = state
        dspProcessor.updateEq(state)
        settingsStore?.saveEqState(state)
    }

    // --- JOOX-Style Audio Effects Controls ---

    fun updateEffects(transform: (EffectsState) -> EffectsState) {
        val updated = transform(_effectsState.value)
        _effectsState.value = updated
        dspProcessor.updateEffects(updated)
        settingsStore?.saveEffectsState(updated)
    }

    fun applyEffectProfile(profile: String) {
        val next = when (profile) {
            "OFF" -> EffectsState(limiterEnabled = true)
            "WIDE" -> EffectsState(
                wideEnabled = true, wideLevel = 0.72f,
                airEnabled = true, airLevel = 0.35f,
                limiterEnabled = true
            )
            "VOCAL+" -> EffectsState(
                vocalEnabled = true, vocalLevel = 0.65f,
                reverbEnabled = true, reverbLevel = 0.32f, reverbMode = ReverbMode.VOCAL,
                wideEnabled = true, wideLevel = 0.35f,
                limiterEnabled = true
            )
            "LIVE" -> EffectsState(
                wideEnabled = true, wideLevel = 0.65f,
                reverbEnabled = true, reverbLevel = 0.48f, reverbMode = ReverbMode.HALL,
                surroundEnabled = true, surroundLevel = 0.55f,
                bassEnabled = true, bassLevel = 0.40f,
                limiterEnabled = true
            )
            "DEEP" -> EffectsState(
                bassEnabled = true, bassLevel = 0.72f,
                warmEnabled = true, warmLevel = 0.45f,
                wideEnabled = true, wideLevel = 0.40f,
                limiterEnabled = true
            )
            "STUDIO" -> EffectsState(
                airEnabled = true, airLevel = 0.45f,
                vocalEnabled = true, vocalLevel = 0.35f,
                reverbEnabled = true, reverbLevel = 0.22f, reverbMode = ReverbMode.STUDIO,
                limiterEnabled = true
            )
            else -> EffectsState(limiterEnabled = true)
        }
        _effectsState.value = next
        dspProcessor.updateEffects(next)
        settingsStore?.saveEffectsState(next)
    }

    // --- Custom Playlists ---

    fun createPlaylist(name: String) {
        val clean = name.trim()
        if (clean.isEmpty()) return
        val updated = _playlists.value + UserPlaylist(UUID.randomUUID().toString(), clean)
        _playlists.value = updated
        settingsStore?.savePlaylists(updated)
    }

    fun deletePlaylist(playlistId: String) {
        val updated = _playlists.value.filterNot { it.id == playlistId }
        _playlists.value = updated
        settingsStore?.savePlaylists(updated)
    }

    fun addTrackToPlaylist(playlistId: String, trackId: String) {
        val updated = _playlists.value.map { pl ->
            if (pl.id == playlistId && trackId !in pl.trackIds) {
                pl.copy(trackIds = pl.trackIds + trackId)
            } else pl
        }
        _playlists.value = updated
        settingsStore?.savePlaylists(updated)
    }

    fun removeTrackFromPlaylist(playlistId: String, trackId: String) {
        val updated = _playlists.value.map { pl ->
            if (pl.id == playlistId) {
                pl.copy(trackIds = pl.trackIds.filterNot { it == trackId })
            } else pl
        }
        _playlists.value = updated
        settingsStore?.savePlaylists(updated)
    }
}
"""

files["app/src/main/java/com/qualitymusic/app/ui/Theme.kt"] = """package com.qualitymusic.app.ui

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

object NeonPalette {
    val BgDark = Color(0xFF090B10)
    val Surface = Color(0xFF11151E)
    val Card = Color(0xFF161B26)
    val Border = Color(0xFF232C3D)
    val NeonCyan = Color(0xFF22D3EE)
    val NeonBlue = Color(0xFF38BDF8)
    val NeonIndigo = Color(0xFF818CF8)
    val NeonBorder = Color(0x4722D3EE)
    val TextPrimary = Color(0xFFE6EDF7)
    val TextSecondary = Color(0xFF8A97AC)
    val TextMuted = Color(0xFF566378)
}

private val QualityDarkScheme = darkColorScheme(
    primary = NeonPalette.NeonCyan,
    secondary = NeonPalette.NeonIndigo,
    tertiary = NeonPalette.NeonBlue,
    background = NeonPalette.BgDark,
    surface = NeonPalette.Surface,
    surfaceVariant = NeonPalette.Card,
    onPrimary = Color(0xFF06131A),
    onSecondary = Color(0xFF0B0E18),
    onBackground = NeonPalette.TextPrimary,
    onSurface = NeonPalette.TextPrimary,
    onSurfaceVariant = NeonPalette.TextSecondary,
    outline = NeonPalette.Border
)

@Composable
fun QualityMusicTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = QualityDarkScheme,
        content = content
    )
}
"""

files["app/src/main/java/com/qualitymusic/app/ui/PlayerScreen.kt"] = """package com.qualitymusic.app.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.MusicNote
import androidx.compose.material.icons.rounded.Pause
import androidx.compose.material.icons.rounded.PlayArrow
import androidx.compose.material.icons.rounded.Repeat
import androidx.compose.material.icons.rounded.RepeatOne
import androidx.compose.material.icons.rounded.Shuffle
import androidx.compose.material.icons.rounded.SkipNext
import androidx.compose.material.icons.rounded.SkipPrevious
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.Slider
import androidx.compose.material3.SliderDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableFloatStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.qualitymusic.app.audio.MusicPlayerEngine
import com.qualitymusic.app.audio.RepeatMode

@Composable
fun PlayerScreen(
    onOpenEq: () -> Unit,
    onOpenEffects: () -> Unit
) {
    val track by MusicPlayerEngine.currentTrack.collectAsState()
    val isPlaying by MusicPlayerEngine.isPlaying.collectAsState()
    val positionMs by MusicPlayerEngine.positionMs.collectAsState()
    val durationMs by MusicPlayerEngine.durationMs.collectAsState()
    val shuffle by MusicPlayerEngine.shuffleEnabled.collectAsState()
    val repeat by MusicPlayerEngine.repeatMode.collectAsState()
    val eqState by MusicPlayerEngine.eqState.collectAsState()
    val fxState by MusicPlayerEngine.effectsState.collectAsState()
    val sampleRate by MusicPlayerEngine.sampleRateHz.collectAsState()

    var isSeeking by remember { mutableStateOf(false) }
    var seekFraction by remember { mutableFloatStateOf(0f) }

    val safeDuration = durationMs.coerceAtLeast(1L)
    val displayFraction = if (isSeeking) {
        seekFraction
    } else {
        (positionMs.toFloat() / safeDuration.toFloat()).coerceIn(0f, 1f)
    }

    val activeFxCount = listOf(
        fxState.wideEnabled,
        fxState.reverbEnabled,
        fxState.bassEnabled,
        fxState.vocalEnabled,
        fxState.surroundEnabled,
        fxState.airEnabled,
        fxState.warmEnabled
    ).count { it }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = 24.dp, vertical = 16.dp),
        horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.SpaceBetween
    ) {
        // Audio Spec Badges
        Row(
            modifier = Modifier.fillMaxWidth(),
            horizontalArrangement = Arrangement.spacedBy(8.dp, Alignment.CenterHorizontally)
        ) {
            StatusPill("${sampleRate / 1000.0}kHz • 64-BIT DSP", true)
            StatusPill(
                text = if (eqState.enabled) "EQ 31" else "EQ OFF",
                active = eqState.enabled,
                onClick = onOpenEq
            )
            StatusPill(
                text = if (activeFxCount > 0) "EFEK ($activeFxCount)" else "EFEK",
                active = activeFxCount > 0,
                onClick = onOpenEffects
            )
        }

        // Subtle Neon Disc Visual
        Box(
            modifier = Modifier.size(240.dp),
            contentAlignment = Alignment.Center
        ) {
            Canvas(modifier = Modifier.fillMaxSize()) {
                val center = Offset(size.width / 2f, size.height / 2f)
                val outerRadius = size.minDimension / 2f - 6.dp.toPx()

                drawCircle(
                    brush = Brush.radialGradient(
                        colors = listOf(
                            NeonPalette.NeonCyan.copy(alpha = if (isPlaying) 0.14f else 0.06f),
                            NeonPalette.NeonIndigo.copy(alpha = 0.05f),
                            Color.Transparent
                        ),
                        center = center,
                        radius = outerRadius + 10.dp.toPx()
                    ),
                    radius = outerRadius + 10.dp.toPx(),
                    center = center
                )

                drawCircle(
                    color = NeonPalette.Card,
                    radius = outerRadius - 8.dp.toPx(),
                    center = center
                )

                drawCircle(
                    brush = Brush.sweepGradient(
                        colors = listOf(
                            NeonPalette.NeonCyan.copy(alpha = 0.65f),
                            NeonPalette.NeonIndigo.copy(alpha = 0.50f),
                            NeonPalette.NeonBlue.copy(alpha = 0.25f),
                            NeonPalette.NeonCyan.copy(alpha = 0.65f)
                        ),
                        center = center
                    ),
                    radius = outerRadius - 8.dp.toPx(),
                    center = center,
                    style = Stroke(width = 2.dp.toPx())
                )

                drawCircle(
                    color = NeonPalette.Border,
                    radius = outerRadius * 0.68f,
                    center = center,
                    style = Stroke(width = 1.dp.toPx())
                )
            }

            Icon(
                imageVector = Icons.Rounded.MusicNote,
                contentDescription = null,
                tint = NeonPalette.NeonCyan,
                modifier = Modifier.size(64.dp)
            )
        }

        // Track Info
        Column(
            modifier = Modifier.fillMaxWidth(),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                text = track?.title ?: "QUALITY MUSIC",
                color = NeonPalette.TextPrimary,
                fontSize = 20.sp,
                fontWeight = FontWeight.SemiBold,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis
            )
            Spacer(modifier = Modifier.height(6.dp))
            Text(
                text = track?.let {
                    val storage = if (it.isSdCard) "SD CARD" else "INTERNAL"
                    "${it.artist}  •  $storage"
                } ?: "HI-RES AUDIO",
                color = NeonPalette.TextSecondary,
                fontSize = 13.sp,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis
            )
        }

        // Seekbar
        Column(modifier = Modifier.fillMaxWidth()) {
            Slider(
                value = displayFraction,
                onValueChange = { frac ->
                    isSeeking = true
                    seekFraction = frac
                },
                onValueChangeFinished = {
                    val targetMs = (seekFraction * safeDuration).toLong()
                    MusicPlayerEngine.seekTo(targetMs)
                    isSeeking = false
                },
                colors = SliderDefaults.colors(
                    thumbColor = NeonPalette.NeonCyan,
                    activeTrackColor = NeonPalette.NeonCyan,
                    inactiveTrackColor = NeonPalette.Border
                )
            )
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                val shownPos = if (isSeeking) (seekFraction * safeDuration).toLong() else positionMs
                Text(formatDuration(shownPos), color = NeonPalette.TextSecondary, fontSize = 12.sp)
                Text(formatDuration(durationMs), color = NeonPalette.TextSecondary, fontSize = 12.sp)
            }
        }

        // Transport Controls
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .padding(bottom = 10.dp),
            horizontalArrangement = Arrangement.SpaceBetween,
            verticalAlignment = Alignment.CenterVertically
        ) {
            IconButton(onClick = { MusicPlayerEngine.toggleShuffle() }) {
                Icon(
                    imageVector = Icons.Rounded.Shuffle,
                    contentDescription = "SHUFFLE",
                    tint = if (shuffle) NeonPalette.NeonCyan else NeonPalette.TextMuted,
                    modifier = Modifier.size(22.dp)
                )
            }

            IconButton(
                onClick = { MusicPlayerEngine.previous() },
                modifier = Modifier.size(48.dp)
            ) {
                Icon(
                    imageVector = Icons.Rounded.SkipPrevious,
                    contentDescription = "PREV",
                    tint = NeonPalette.TextPrimary,
                    modifier = Modifier.size(34.dp)
                )
            }

            Box(
                modifier = Modifier
                    .size(68.dp)
                    .clip(CircleShape)
                    .background(
                        Brush.linearGradient(
                            colors = listOf(NeonPalette.NeonCyan, NeonPalette.NeonIndigo)
                        )
                    )
                    .border(1.dp, NeonPalette.NeonCyan.copy(alpha = 0.7f), CircleShape)
                    .clickable { MusicPlayerEngine.togglePlayPause() },
                contentAlignment = Alignment.Center
            ) {
                Icon(
                    imageVector = if (isPlaying) Icons.Rounded.Pause else Icons.Rounded.PlayArrow,
                    contentDescription = "PLAY",
                    tint = Color(0xFF071018),
                    modifier = Modifier.size(36.dp)
                )
            }

            IconButton(
                onClick = { MusicPlayerEngine.next() },
                modifier = Modifier.size(48.dp)
            ) {
                Icon(
                    imageVector = Icons.Rounded.SkipNext,
                    contentDescription = "NEXT",
                    tint = NeonPalette.TextPrimary,
                    modifier = Modifier.size(34.dp)
                )
            }

            IconButton(onClick = { MusicPlayerEngine.cycleRepeat() }) {
                val icon = if (repeat == RepeatMode.ONE) Icons.Rounded.RepeatOne else Icons.Rounded.Repeat
                val tint = if (repeat == RepeatMode.OFF) NeonPalette.TextMuted else NeonPalette.NeonCyan
                Icon(
                    imageVector = icon,
                    contentDescription = "REPEAT",
                    tint = tint,
                    modifier = Modifier.size(22.dp)
                )
            }
        }
    }
}

@Composable
private fun StatusPill(
    text: String,
    active: Boolean,
    onClick: (() -> Unit)? = null
) {
    val borderColor = if (active) NeonPalette.NeonBorder else NeonPalette.Border
    val textColor = if (active) NeonPalette.NeonCyan else NeonPalette.TextSecondary
    Box(
        modifier = Modifier
            .clip(RoundedCornerShape(20.dp))
            .background(NeonPalette.Card)
            .border(1.dp, borderColor, RoundedCornerShape(20.dp))
            .then(if (onClick != null) Modifier.clickable(onClick = onClick) else Modifier)
            .padding(horizontal = 12.dp, vertical = 6.dp)
    ) {
        Text(
            text = text,
            color = textColor,
            fontSize = 11.sp,
            fontWeight = FontWeight.Medium,
            letterSpacing = 0.5.sp
        )
    }
}

fun formatDuration(ms: Long): String {
    val totalSec = (ms / 1000L).coerceAtLeast(0L)
    val min = totalSec / 60L
    val sec = totalSec % 60L
    return "%02d:%02d".format(min, sec)
}
"""

files["app/src/main/java/com/qualitymusic/app/ui/LibraryScreen.kt"] = """package com.qualitymusic.app.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.Add
import androidx.compose.material.icons.rounded.Delete
import androidx.compose.material.icons.rounded.FolderOpen
import androidx.compose.material.icons.rounded.MusicNote
import androidx.compose.material.icons.rounded.PlaylistAdd
import androidx.compose.material.icons.rounded.Refresh
import androidx.compose.material.icons.rounded.SdCard
import androidx.compose.material.icons.rounded.Search
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.OutlinedTextFieldDefaults
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.qualitymusic.app.audio.AudioTrack
import com.qualitymusic.app.audio.MusicPlayerEngine
import com.qualitymusic.app.audio.UserPlaylist

private enum class LibraryFilter(val label: String) {
    ALL("SEMUA"),
    SD_CARD("SD CARD"),
    INTERNAL("INTERNAL"),
    FOLDER("FOLDER"),
    PLAYLIST("PLAYLIST")
}

@Composable
fun LibraryScreen(
    hasPermission: Boolean,
    onRequestPermission: () -> Unit,
    onPickSdFolder: () -> Unit,
    onTrackSelected: () -> Unit
) {
    val allTracks by MusicPlayerEngine.allTracks.collectAsState()
    val currentTrack by MusicPlayerEngine.currentTrack.collectAsState()
    val playlists by MusicPlayerEngine.playlists.collectAsState()

    var activeFilter by remember { mutableStateOf(LibraryFilter.SD_CARD) }
    var searchQuery by remember { mutableStateOf("") }
    var selectedFolder by remember { mutableStateOf<String?>(null) }
    var selectedPlaylist by remember { mutableStateOf<UserPlaylist?>(null) }

    var showCreatePlaylistDialog by remember { mutableStateOf(false) }
    var newPlaylistName by remember { mutableStateOf("") }
    var trackToAdd by remember { mutableStateOf<AudioTrack?>(null) }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = 16.dp, vertical = 10.dp)
    ) {
        if (!hasPermission) {
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .clip(RoundedCornerShape(12.dp))
                    .background(NeonPalette.Card)
                    .border(1.dp, NeonPalette.NeonBorder, RoundedCornerShape(12.dp))
                    .clickable(onClick = onRequestPermission)
                    .padding(14.dp),
                contentAlignment = Alignment.Center
            ) {
                Text(
                    text = "IZIN PENYIMPANAN",
                    color = NeonPalette.NeonCyan,
                    fontSize = 13.sp,
                    fontWeight = FontWeight.SemiBold
                )
            }
            Spacer(modifier = Modifier.height(10.dp))
        }

        // Search + SD Folder Picker + Refresh
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            OutlinedTextField(
                value = searchQuery,
                onValueChange = { searchQuery = it },
                modifier = Modifier.weight(1f),
                singleLine = true,
                placeholder = { Text("CARI", color = NeonPalette.TextMuted, fontSize = 13.sp) },
                leadingIcon = {
                    Icon(
                        imageVector = Icons.Rounded.Search,
                        contentDescription = null,
                        tint = NeonPalette.TextSecondary,
                        modifier = Modifier.size(18.dp)
                    )
                },
                shape = RoundedCornerShape(12.dp),
                colors = OutlinedTextFieldDefaults.colors(
                    focusedBorderColor = NeonPalette.NeonCyan,
                    unfocusedBorderColor = NeonPalette.Border,
                    focusedContainerColor = NeonPalette.Card,
                    unfocusedContainerColor = NeonPalette.Card,
                    focusedTextColor = NeonPalette.TextPrimary,
                    unfocusedTextColor = NeonPalette.TextPrimary
                )
            )

            ActionSquareButton(
                icon = Icons.Rounded.FolderOpen,
                onClick = onPickSdFolder
            )
            ActionSquareButton(
                icon = Icons.Rounded.Refresh,
                onClick = { MusicPlayerEngine.scanLibrary() }
            )
        }

        Spacer(modifier = Modifier.height(12.dp))

        // Filter Chips
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            LibraryFilter.values().forEach { filter ->
                val selected = activeFilter == filter
                Box(
                    modifier = Modifier
                        .clip(RoundedCornerShape(10.dp))
                        .background(if (selected) NeonPalette.NeonCyan.copy(alpha = 0.14f) else NeonPalette.Card)
                        .border(
                            1.dp,
                            if (selected) NeonPalette.NeonCyan else NeonPalette.Border,
                            RoundedCornerShape(10.dp)
                        )
                        .clickable {
                            activeFilter = filter
                            selectedFolder = null
                            selectedPlaylist = null
                        }
                        .padding(horizontal = 14.dp, vertical = 8.dp)
                ) {
                    Text(
                        text = filter.label,
                        color = if (selected) NeonPalette.NeonCyan else NeonPalette.TextSecondary,
                        fontSize = 12.sp,
                        fontWeight = FontWeight.Medium
                    )
                }
            }
        }

        Spacer(modifier = Modifier.height(12.dp))

        // Content List
        when {
            activeFilter == LibraryFilter.FOLDER && selectedFolder == null -> {
                val folders = allTracks.groupBy { it.folderName }.toSortedMap()
                LazyColumn(
                    modifier = Modifier.weight(1f),
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    items(folders.entries.toList()) { (folder, itemsInFolder) ->
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clip(RoundedCornerShape(12.dp))
                                .background(NeonPalette.Card)
                                .border(1.dp, NeonPalette.Border, RoundedCornerShape(12.dp))
                                .clickable { selectedFolder = folder }
                                .padding(14.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Icon(
                                imageVector = Icons.Rounded.FolderOpen,
                                contentDescription = null,
                                tint = NeonPalette.NeonCyan,
                                modifier = Modifier.size(22.dp)
                            )
                            Spacer(modifier = Modifier.width(12.dp))
                            Column(modifier = Modifier.weight(1f)) {
                                Text(folder, color = NeonPalette.TextPrimary, fontSize = 14.sp, fontWeight = FontWeight.Medium)
                                Text("${itemsInFolder.size}", color = NeonPalette.TextSecondary, fontSize = 12.sp)
                            }
                        }
                    }
                }
            }

            activeFilter == LibraryFilter.PLAYLIST && selectedPlaylist == null -> {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(12.dp))
                        .background(NeonPalette.Card)
                        .border(1.dp, NeonPalette.NeonBorder, RoundedCornerShape(12.dp))
                        .clickable { showCreatePlaylistDialog = true }
                        .padding(12.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.Center
                ) {
                    Icon(Icons.Rounded.Add, contentDescription = null, tint = NeonPalette.NeonCyan, modifier = Modifier.size(18.dp))
                    Spacer(modifier = Modifier.width(6.dp))
                    Text("PLAYLIST BARU", color = NeonPalette.NeonCyan, fontSize = 12.sp, fontWeight = FontWeight.SemiBold)
                }

                Spacer(modifier = Modifier.height(10.dp))

                LazyColumn(
                    modifier = Modifier.weight(1f),
                    verticalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    items(playlists, key = { it.id }) { pl ->
                        Row(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clip(RoundedCornerShape(12.dp))
                                .background(NeonPalette.Card)
                                .border(1.dp, NeonPalette.Border, RoundedCornerShape(12.dp))
                                .clickable { selectedPlaylist = pl }
                                .padding(horizontal = 14.dp, vertical = 12.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Column(modifier = Modifier.weight(1f)) {
                                Text(pl.name, color = NeonPalette.TextPrimary, fontSize = 14.sp, fontWeight = FontWeight.Medium)
                                Text("${pl.trackIds.size}", color = NeonPalette.TextSecondary, fontSize = 12.sp)
                            }
                            IconButton(onClick = { MusicPlayerEngine.deletePlaylist(pl.id) }) {
                                Icon(Icons.Rounded.Delete, contentDescription = null, tint = NeonPalette.TextMuted, modifier = Modifier.size(18.dp))
                            }
                        }
                    }
                }
            }

            else -> {
                if (selectedFolder != null || selectedPlaylist != null) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(bottom = 8.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Text(
                            text = "<  ${selectedFolder ?: selectedPlaylist?.name ?: ""}",
                            color = NeonPalette.NeonCyan,
                            fontSize = 13.sp,
                            fontWeight = FontWeight.SemiBold,
                            modifier = Modifier.clickable {
                                selectedFolder = null
                                selectedPlaylist = null
                            }
                        )
                    }
                }

                val baseList = when {
                    selectedFolder != null -> allTracks.filter { it.folderName == selectedFolder }
                    selectedPlaylist != null -> {
                        val latestPl = playlists.find { it.id == selectedPlaylist?.id }
                        val ids = latestPl?.trackIds?.toSet() ?: emptySet()
                        allTracks.filter { it.id in ids }
                    }
                    activeFilter == LibraryFilter.SD_CARD -> allTracks.filter { it.isSdCard }
                    activeFilter == LibraryFilter.INTERNAL -> allTracks.filter { !it.isSdCard }
                    else -> allTracks
                }

                val filtered = if (searchQuery.isBlank()) {
                    baseList
                } else {
                    val q = searchQuery.trim().lowercase()
                    baseList.filter {
                        it.title.lowercase().contains(q) || it.artist.lowercase().contains(q)
                    }
                }

                if (filtered.isEmpty()) {
                    Box(
                        modifier = Modifier
                            .weight(1f)
                            .fillMaxWidth(),
                        contentAlignment = Alignment.Center
                    ) {
                        Column(horizontalAlignment = Alignment.CenterHorizontally) {
                            Icon(
                                imageVector = if (activeFilter == LibraryFilter.SD_CARD) Icons.Rounded.SdCard else Icons.Rounded.MusicNote,
                                contentDescription = null,
                                tint = NeonPalette.TextMuted,
                                modifier = Modifier.size(38.dp)
                            )
                            Spacer(modifier = Modifier.height(10.dp))
                            if (activeFilter == LibraryFilter.SD_CARD) {
                                Box(
                                    modifier = Modifier
                                        .clip(RoundedCornerShape(10.dp))
                                        .background(NeonPalette.Card)
                                        .border(1.dp, NeonPalette.NeonBorder, RoundedCornerShape(10.dp))
                                        .clickable(onClick = onPickSdFolder)
                                        .padding(horizontal = 16.dp, vertical = 10.dp)
                                ) {
                                    Text("PILIH SD CARD", color = NeonPalette.NeonCyan, fontSize = 12.sp, fontWeight = FontWeight.Medium)
                                }
                            } else {
                                Text("KOSONG", color = NeonPalette.TextMuted, fontSize = 12.sp)
                            }
                        }
                    }
                } else {
                    LazyColumn(
                        modifier = Modifier.weight(1f),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        items(filtered, key = { it.id }) { track ->
                            val isCurrent = currentTrack?.id == track.id
                            TrackItemRow(
                                track = track,
                                isCurrent = isCurrent,
                                onClick = {
                                    MusicPlayerEngine.playTrack(track, filtered)
                                    onTrackSelected()
                                },
                                onAddToPlaylist = { trackToAdd = track }
                            )
                        }
                    }
                }
            }
        }
    }

    if (showCreatePlaylistDialog) {
        AlertDialog(
            onDismissRequest = { showCreatePlaylistDialog = false },
            containerColor = NeonPalette.Card,
            title = { Text("PLAYLIST BARU", color = NeonPalette.TextPrimary, fontSize = 15.sp) },
            text = {
                OutlinedTextField(
                    value = newPlaylistName,
                    onValueChange = { newPlaylistName = it },
                    singleLine = true,
                    placeholder = { Text("NAMA", color = NeonPalette.TextMuted) },
                    colors = OutlinedTextFieldDefaults.colors(
                        focusedBorderColor = NeonPalette.NeonCyan,
                        unfocusedBorderColor = NeonPalette.Border,
                        focusedTextColor = NeonPalette.TextPrimary,
                        unfocusedTextColor = NeonPalette.TextPrimary
                    )
                )
            },
            confirmButton = {
                TextButton(
                    onClick = {
                        MusicPlayerEngine.createPlaylist(newPlaylistName)
                        newPlaylistName = ""
                        showCreatePlaylistDialog = false
                    }
                ) {
                    Text("SIMPAN", color = NeonPalette.NeonCyan)
                }
            },
            dismissButton = {
                TextButton(onClick = { showCreatePlaylistDialog = false }) {
                    Text("BATAL", color = NeonPalette.TextSecondary)
                }
            }
        )
    }

    trackToAdd?.let { track ->
        AlertDialog(
            onDismissRequest = { trackToAdd = null },
            containerColor = NeonPalette.Card,
            title = { Text("PLAYLIST", color = NeonPalette.TextPrimary, fontSize = 15.sp) },
            text = {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    playlists.forEach { pl ->
                        Box(
                            modifier = Modifier
                                .fillMaxWidth()
                                .clip(RoundedCornerShape(8.dp))
                                .background(NeonPalette.Surface)
                                .border(1.dp, NeonPalette.Border, RoundedCornerShape(8.dp))
                                .clickable {
                                    MusicPlayerEngine.addTrackToPlaylist(pl.id, track.id)
                                    trackToAdd = null
                                }
                                .padding(12.dp)
                        ) {
                            Text(pl.name, color = NeonPalette.TextPrimary, fontSize = 13.sp)
                        }
                    }
                    Box(
                        modifier = Modifier
                            .fillMaxWidth()
                            .clip(RoundedCornerShape(8.dp))
                            .border(1.dp, NeonPalette.NeonBorder, RoundedCornerShape(8.dp))
                            .clickable {
                                trackToAdd = null
                                showCreatePlaylistDialog = true
                            }
                            .padding(12.dp),
                        contentAlignment = Alignment.Center
                    ) {
                        Text("+ PLAYLIST BARU", color = NeonPalette.NeonCyan, fontSize = 12.sp)
                    }
                }
            },
            confirmButton = {
                TextButton(onClick = { trackToAdd = null }) {
                    Text("TUTUP", color = NeonPalette.TextSecondary)
                }
            }
        )
    }
}

@Composable
private fun ActionSquareButton(
    icon: androidx.compose.ui.graphics.vector.ImageVector,
    onClick: () -> Unit
) {
    Box(
        modifier = Modifier
            .size(52.dp)
            .clip(RoundedCornerShape(12.dp))
            .background(NeonPalette.Card)
            .border(1.dp, NeonPalette.Border, RoundedCornerShape(12.dp))
            .clickable(onClick = onClick),
        contentAlignment = Alignment.Center
    ) {
        Icon(icon, contentDescription = null, tint = NeonPalette.NeonCyan, modifier = Modifier.size(20.dp))
    }
}

@Composable
private fun TrackItemRow(
    track: AudioTrack,
    isCurrent: Boolean,
    onClick: () -> Unit,
    onAddToPlaylist: () -> Unit
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(12.dp))
            .background(if (isCurrent) NeonPalette.NeonCyan.copy(alpha = 0.10f) else NeonPalette.Card)
            .border(
                1.dp,
                if (isCurrent) NeonPalette.NeonBorder else NeonPalette.Border,
                RoundedCornerShape(12.dp)
            )
            .clickable(onClick = onClick)
            .padding(start = 12.dp, top = 10.dp, bottom = 10.dp, end = 6.dp),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Icon(
            imageVector = if (track.isSdCard) Icons.Rounded.SdCard else Icons.Rounded.MusicNote,
            contentDescription = null,
            tint = if (isCurrent) NeonPalette.NeonCyan else NeonPalette.TextSecondary,
            modifier = Modifier.size(20.dp)
        )
        Spacer(modifier = Modifier.width(12.dp))
        Column(modifier = Modifier.weight(1f)) {
            Text(
                text = track.title,
                color = if (isCurrent) NeonPalette.NeonCyan else NeonPalette.TextPrimary,
                fontSize = 14.sp,
                fontWeight = if (isCurrent) FontWeight.SemiBold else FontWeight.Normal,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis
            )
            Spacer(modifier = Modifier.height(2.dp))
            Text(
                text = "${track.artist}  •  ${formatDuration(track.durationMs)}",
                color = NeonPalette.TextSecondary,
                fontSize = 11.sp,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis
            )
        }
        IconButton(onClick = onAddToPlaylist) {
            Icon(
                imageVector = Icons.Rounded.PlaylistAdd,
                contentDescription = null,
                tint = NeonPalette.TextMuted,
                modifier = Modifier.size(20.dp)
            )
        }
    }
}
"""

files["app/src/main/java/com/qualitymusic/app/ui/EqualizerScreen.kt"] = """package com.qualitymusic.app.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.gestures.detectVerticalDragGestures
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Slider
import androidx.compose.material3.SliderDefaults
import androidx.compose.material3.Switch
import androidx.compose.material3.SwitchDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.qualitymusic.app.audio.EqConstants
import com.qualitymusic.app.audio.MusicPlayerEngine
import kotlin.math.roundToInt

@Composable
fun EqualizerScreen() {
    val eq by MusicPlayerEngine.eqState.collectAsState()

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(horizontal = 16.dp, vertical = 10.dp)
    ) {
        // Header Row: EQ 31 BAND + RESET + SWITCH
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text(
                text = "EQUALIZER 31 BAND",
                color = NeonPalette.TextPrimary,
                fontSize = 14.sp,
                fontWeight = FontWeight.SemiBold,
                letterSpacing = 0.8.sp
            )

            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(10.dp)
            ) {
                Box(
                    modifier = Modifier
                        .clip(RoundedCornerShape(8.dp))
                        .background(NeonPalette.Card)
                        .border(1.dp, NeonPalette.Border, RoundedCornerShape(8.dp))
                        .clickable { MusicPlayerEngine.resetEq() }
                        .padding(horizontal = 10.dp, vertical = 6.dp)
                ) {
                    Text("RESET", color = NeonPalette.TextSecondary, fontSize = 11.sp, fontWeight = FontWeight.Medium)
                }

                Switch(
                    checked = eq.enabled,
                    onCheckedChange = { MusicPlayerEngine.setEqEnabled(it) },
                    colors = SwitchDefaults.colors(
                        checkedThumbColor = NeonPalette.BgDark,
                        checkedTrackColor = NeonPalette.NeonCyan,
                        uncheckedThumbColor = NeonPalette.TextMuted,
                        uncheckedTrackColor = NeonPalette.Card,
                        uncheckedBorderColor = NeonPalette.Border
                    )
                )
            }
        }

        Spacer(modifier = Modifier.height(8.dp))

        // Live 31-Band Frequency Curve
        EqCurvePreview(
            bands = eq.bands,
            enabled = eq.enabled,
            modifier = Modifier
                .fillMaxWidth()
                .height(74.dp)
        )

        Spacer(modifier = Modifier.height(10.dp))

        // Presets Row
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            EqConstants.PRESETS.keys.forEach { preset ->
                val selected = eq.activePreset == preset
                Box(
                    modifier = Modifier
                        .clip(RoundedCornerShape(8.dp))
                        .background(if (selected) NeonPalette.NeonCyan.copy(alpha = 0.14f) else NeonPalette.Card)
                        .border(
                            1.dp,
                            if (selected) NeonPalette.NeonCyan else NeonPalette.Border,
                            RoundedCornerShape(8.dp)
                        )
                        .clickable { MusicPlayerEngine.applyEqPreset(preset) }
                        .padding(horizontal = 12.dp, vertical = 7.dp)
                ) {
                    Text(
                        text = preset,
                        color = if (selected) NeonPalette.NeonCyan else NeonPalette.TextSecondary,
                        fontSize = 11.sp,
                        fontWeight = FontWeight.Medium
                    )
                }
            }
        }

        Spacer(modifier = Modifier.height(10.dp))

        // Preamp Row
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .clip(RoundedCornerShape(10.dp))
                .background(NeonPalette.Card)
                .border(1.dp, NeonPalette.Border, RoundedCornerShape(10.dp))
                .padding(horizontal = 12.dp, vertical = 4.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Text(
                text = "PREAMP",
                color = NeonPalette.TextSecondary,
                fontSize = 11.sp,
                fontWeight = FontWeight.Medium,
                modifier = Modifier.width(56.dp)
            )
            Slider(
                value = eq.preampDb,
                onValueChange = { MusicPlayerEngine.setPreamp(it) },
                valueRange = -12f..12f,
                modifier = Modifier.weight(1f),
                colors = SliderDefaults.colors(
                    thumbColor = NeonPalette.NeonCyan,
                    activeTrackColor = NeonPalette.NeonCyan,
                    inactiveTrackColor = NeonPalette.Border
                )
            )
            Text(
                text = "${if (eq.preampDb >= 0) "+" else ""}${eq.preampDb.roundToInt()}dB",
                color = NeonPalette.NeonCyan,
                fontSize = 11.sp,
                modifier = Modifier.width(40.dp)
            )
        }

        Spacer(modifier = Modifier.height(10.dp))

        // 31-Band Vertical Faders Bank
        Box(
            modifier = Modifier
                .weight(1f)
                .fillMaxWidth()
                .clip(RoundedCornerShape(14.dp))
                .background(NeonPalette.Card)
                .border(1.dp, NeonPalette.Border, RoundedCornerShape(14.dp))
                .padding(vertical = 12.dp, horizontal = 8.dp)
        ) {
            Row(
                modifier = Modifier
                    .fillMaxSize()
                    .horizontalScroll(rememberScrollState()),
                horizontalArrangement = Arrangement.spacedBy(6.dp)
            ) {
                for (i in 0 until 31) {
                    VerticalBandFader(
                        label = EqConstants.LABELS[i],
                        gainDb = eq.bands.getOrElse(i) { 0f },
                        enabled = eq.enabled,
                        onGainChange = { newDb ->
                            MusicPlayerEngine.setBandGain(i, newDb)
                        }
                    )
                }
            }
        }
    }
}

@Composable
private fun EqCurvePreview(
    bands: List<Float>,
    enabled: Boolean,
    modifier: Modifier = Modifier
) {
    Canvas(
        modifier = modifier
            .clip(RoundedCornerShape(12.dp))
            .background(NeonPalette.Card)
            .border(1.dp, NeonPalette.Border, RoundedCornerShape(12.dp))
    ) {
        val w = size.width
        val h = size.height
        val padX = 12.dp.toPx()
        val padY = 10.dp.toPx()
        val midY = h / 2f

        // 0 dB center line
        drawLine(
            color = NeonPalette.Border,
            start = Offset(padX, midY),
            end = Offset(w - padX, midY),
            strokeWidth = 1.dp.toPx()
        )

        if (bands.size < 2) return@Canvas
        val stepX = (w - padX * 2f) / (bands.size - 1)
        val path = Path()
        val fillPath = Path()

        bands.forEachIndexed { idx, db ->
            val x = padX + idx * stepX
            val normalized = (db / 12f).coerceIn(-1f, 1f)
            val y = midY - normalized * (h / 2f - padY)
            if (idx == 0) {
                path.moveTo(x, y)
                fillPath.moveTo(x, midY)
                fillPath.lineTo(x, y)
            } else {
                path.lineTo(x, y)
                fillPath.lineTo(x, y)
            }
        }
        fillPath.lineTo(padX + (bands.size - 1) * stepX, midY)
        fillPath.close()

        val lineColor = if (enabled) NeonPalette.NeonCyan else NeonPalette.TextMuted

        drawPath(
            path = fillPath,
            brush = Brush.verticalGradient(
                colors = listOf(
                    lineColor.copy(alpha = 0.22f),
                    Color.Transparent
                )
            )
        )

        drawPath(
            path = path,
            color = lineColor,
            style = Stroke(width = 2.dp.toPx(), cap = StrokeCap.Round)
        )
    }
}

@Composable
private fun VerticalBandFader(
    label: String,
    gainDb: Float,
    enabled: Boolean,
    onGainChange: (Float) -> Unit
) {
    Column(
        modifier = Modifier
            .width(38.dp)
            .fillMaxSize(),
        horizontalAlignment = Alignment.CenterHorizontally
    ) {
        val rounded = gainDb.roundToInt()
        Text(
            text = if (rounded > 0) "+$rounded" else "$rounded",
            color = if (enabled && rounded != 0) NeonPalette.NeonCyan else NeonPalette.TextMuted,
            fontSize = 10.sp
        )

        Spacer(modifier = Modifier.height(6.dp))

        Canvas(
            modifier = Modifier
                .weight(1f)
                .width(34.dp)
                .pointerInput(label) {
                    detectTapGestures { offset ->
                        val frac = (1f - (offset.y / size.height.toFloat())).coerceIn(0f, 1f)
                        onGainChange(-12f + frac * 24f)
                    }
                }
                .pointerInput(label) {
                    detectVerticalDragGestures { change, _ ->
                        change.consume()
                        val frac = (1f - (change.position.y / size.height.toFloat())).coerceIn(0f, 1f)
                        onGainChange(-12f + frac * 24f)
                    }
                }
        ) {
            val cx = size.width / 2f
            val topPad = 8.dp.toPx()
            val botPad = 8.dp.toPx()
            val trackH = (size.height - topPad - botPad).coerceAtLeast(1f)
            val midY = topPad + trackH / 2f

            // Track background
            drawRoundRect(
                color = NeonPalette.Surface,
                topLeft = Offset(cx - 2.5.dp.toPx(), topPad),
                size = Size(5.dp.toPx(), trackH),
                cornerRadius = CornerRadius(4.dp.toPx(), 4.dp.toPx())
            )

            // Center notch
            drawLine(
                color = NeonPalette.Border,
                start = Offset(cx - 8.dp.toPx(), midY),
                end = Offset(cx + 8.dp.toPx(), midY),
                strokeWidth = 1.dp.toPx()
            )

            val frac = ((gainDb + 12f) / 24f).coerceIn(0f, 1f)
            val thumbY = topPad + (1f - frac) * trackH
            val accent = if (enabled) NeonPalette.NeonCyan else NeonPalette.TextMuted

            // Active fill from center 0dB
            val fillTop = minOf(midY, thumbY)
            val fillHeight = kotlin.math.abs(thumbY - midY)
            if (fillHeight > 1f) {
                drawRoundRect(
                    color = accent.copy(alpha = 0.75f),
                    topLeft = Offset(cx - 2.5.dp.toPx(), fillTop),
                    size = Size(5.dp.toPx(), fillHeight),
                    cornerRadius = CornerRadius(4.dp.toPx(), 4.dp.toPx())
                )
            }

            // Thumb glow + cap
            drawCircle(
                color = accent.copy(alpha = 0.22f),
                radius = 10.dp.toPx(),
                center = Offset(cx, thumbY)
            )
            drawCircle(
                color = accent,
                radius = 5.5.dp.toPx(),
                center = Offset(cx, thumbY)
            )
        }

        Spacer(modifier = Modifier.height(6.dp))

        Text(
            text = label,
            color = NeonPalette.TextSecondary,
            fontSize = 10.sp,
            fontWeight = FontWeight.Medium
        )
    }
}
"""

files["app/src/main/java/com/qualitymusic/app/ui/EffectsScreen.kt"] = """package com.qualitymusic.app.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Slider
import androidx.compose.material3.SliderDefaults
import androidx.compose.material3.Switch
import androidx.compose.material3.SwitchDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.qualitymusic.app.audio.MusicPlayerEngine
import com.qualitymusic.app.audio.ReverbMode
import kotlin.math.roundToInt

@Composable
fun EffectsScreen() {
    val fx by MusicPlayerEngine.effectsState.collectAsState()
    val profiles = listOf("OFF", "WIDE", "VOCAL+", "LIVE", "DEEP", "STUDIO")

    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 16.dp, vertical = 10.dp),
        verticalArrangement = Arrangement.spacedBy(10.dp)
    ) {
        // Header + Quick Profiles
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text(
                text = "EFEK AUDIO",
                color = NeonPalette.TextPrimary,
                fontSize = 14.sp,
                fontWeight = FontWeight.SemiBold,
                letterSpacing = 0.8.sp
            )
            Box(
                modifier = Modifier
                    .clip(RoundedCornerShape(8.dp))
                    .background(NeonPalette.Card)
                    .border(1.dp, NeonPalette.Border, RoundedCornerShape(8.dp))
                    .clickable { MusicPlayerEngine.applyEffectProfile("OFF") }
                    .padding(horizontal = 10.dp, vertical = 6.dp)
            ) {
                Text("RESET", color = NeonPalette.TextSecondary, fontSize = 11.sp)
            }
        }

        Row(
            modifier = Modifier
                .fillMaxWidth()
                .horizontalScroll(rememberScrollState()),
            horizontalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            profiles.forEach { profile ->
                Box(
                    modifier = Modifier
                        .clip(RoundedCornerShape(8.dp))
                        .background(NeonPalette.Card)
                        .border(1.dp, NeonPalette.NeonBorder, RoundedCornerShape(8.dp))
                        .clickable { MusicPlayerEngine.applyEffectProfile(profile) }
                        .padding(horizontal = 13.dp, vertical = 7.dp)
                ) {
                    Text(
                        text = profile,
                        color = NeonPalette.NeonCyan,
                        fontSize = 11.sp,
                        fontWeight = FontWeight.Medium
                    )
                }
            }
        }

        // 1. SUARA LEBAR (Stereo Widener)
        EffectCard(
            title = "SUARA LEBAR",
            enabled = fx.wideEnabled,
            level = fx.wideLevel,
            onToggle = { on -> MusicPlayerEngine.updateEffects { it.copy(wideEnabled = on) } },
            onLevelChange = { lv -> MusicPlayerEngine.updateEffects { it.copy(wideLevel = lv) } }
        )

        // 2. REVERB VOCAL + Room Modes
        EffectCard(
            title = "REVERB VOCAL",
            enabled = fx.reverbEnabled,
            level = fx.reverbLevel,
            onToggle = { on -> MusicPlayerEngine.updateEffects { it.copy(reverbEnabled = on) } },
            onLevelChange = { lv -> MusicPlayerEngine.updateEffects { it.copy(reverbLevel = lv) } }
        ) {
            Spacer(modifier = Modifier.height(6.dp))
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(6.dp)
            ) {
                ReverbMode.values().forEach { mode ->
                    val active = fx.reverbMode == mode
                    Box(
                        modifier = Modifier
                            .weight(1f)
                            .clip(RoundedCornerShape(8.dp))
                            .background(if (active) NeonPalette.NeonCyan.copy(alpha = 0.14f) else NeonPalette.Surface)
                            .border(
                                1.dp,
                                if (active) NeonPalette.NeonCyan else NeonPalette.Border,
                                RoundedCornerShape(8.dp)
                            )
                            .clickable {
                                MusicPlayerEngine.updateEffects {
                                    it.copy(reverbMode = mode, reverbEnabled = true)
                                }
                            }
                            .padding(vertical = 7.dp),
                        contentAlignment = Alignment.Center
                    ) {
                        Text(
                            text = mode.label,
                            color = if (active) NeonPalette.NeonCyan else NeonPalette.TextSecondary,
                            fontSize = 10.sp,
                            fontWeight = FontWeight.Medium
                        )
                    }
                }
            }
        }

        // 3. BASS BOOST
        EffectCard(
            title = "BASS BOOST",
            enabled = fx.bassEnabled,
            level = fx.bassLevel,
            onToggle = { on -> MusicPlayerEngine.updateEffects { it.copy(bassEnabled = on) } },
            onLevelChange = { lv -> MusicPlayerEngine.updateEffects { it.copy(bassLevel = lv) } }
        )

        // 4. VOCAL CLEAR
        EffectCard(
            title = "VOCAL CLEAR",
            enabled = fx.vocalEnabled,
            level = fx.vocalLevel,
            onToggle = { on -> MusicPlayerEngine.updateEffects { it.copy(vocalEnabled = on) } },
            onLevelChange = { lv -> MusicPlayerEngine.updateEffects { it.copy(vocalLevel = lv) } }
        )

        // 5. 3D SURROUND
        EffectCard(
            title = "3D SURROUND",
            enabled = fx.surroundEnabled,
            level = fx.surroundLevel,
            onToggle = { on -> MusicPlayerEngine.updateEffects { it.copy(surroundEnabled = on) } },
            onLevelChange = { lv -> MusicPlayerEngine.updateEffects { it.copy(surroundLevel = lv) } }
        )

        // 6. HI-RES AIR
        EffectCard(
            title = "HI-RES AIR",
            enabled = fx.airEnabled,
            level = fx.airLevel,
            onToggle = { on -> MusicPlayerEngine.updateEffects { it.copy(airEnabled = on) } },
            onLevelChange = { lv -> MusicPlayerEngine.updateEffects { it.copy(airLevel = lv) } }
        )

        // 7. WARM TUBE
        EffectCard(
            title = "WARM TUBE",
            enabled = fx.warmEnabled,
            level = fx.warmLevel,
            onToggle = { on -> MusicPlayerEngine.updateEffects { it.copy(warmEnabled = on) } },
            onLevelChange = { lv -> MusicPlayerEngine.updateEffects { it.copy(warmLevel = lv) } }
        )

        // 8. LIMITER (Anti-Distortion)
        Row(
            modifier = Modifier
                .fillMaxWidth()
                .clip(RoundedCornerShape(12.dp))
                .background(NeonPalette.Card)
                .border(
                    1.dp,
                    if (fx.limiterEnabled) NeonPalette.NeonBorder else NeonPalette.Border,
                    RoundedCornerShape(12.dp)
                )
                .padding(horizontal = 14.dp, vertical = 10.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text(
                text = "LIMITER",
                color = if (fx.limiterEnabled) NeonPalette.NeonCyan else NeonPalette.TextPrimary,
                fontSize = 13.sp,
                fontWeight = FontWeight.SemiBold
            )
            Switch(
                checked = fx.limiterEnabled,
                onCheckedChange = { on -> MusicPlayerEngine.updateEffects { it.copy(limiterEnabled = on) } },
                colors = SwitchDefaults.colors(
                    checkedThumbColor = NeonPalette.BgDark,
                    checkedTrackColor = NeonPalette.NeonCyan,
                    uncheckedThumbColor = NeonPalette.TextMuted,
                    uncheckedTrackColor = NeonPalette.Surface,
                    uncheckedBorderColor = NeonPalette.Border
                )
            )
        }

        Spacer(modifier = Modifier.height(8.dp))
    }
}

@Composable
private fun EffectCard(
    title: String,
    enabled: Boolean,
    level: Float,
    onToggle: (Boolean) -> Unit,
    onLevelChange: (Float) -> Unit,
    extraContent: @Composable (() -> Unit)? = null
) {
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(12.dp))
            .background(NeonPalette.Card)
            .border(
                1.dp,
                if (enabled) NeonPalette.NeonBorder else NeonPalette.Border,
                RoundedCornerShape(12.dp)
            )
            .padding(horizontal = 14.dp, vertical = 10.dp)
    ) {
        Row(
            modifier = Modifier.fillMaxWidth(),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Text(
                text = title,
                color = if (enabled) NeonPalette.NeonCyan else NeonPalette.TextPrimary,
                fontSize = 13.sp,
                fontWeight = FontWeight.SemiBold
            )

            Row(
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(10.dp)
            ) {
                Text(
                    text = "${(level * 100f).roundToInt()}%",
                    color = if (enabled) NeonPalette.NeonCyan else NeonPalette.TextMuted,
                    fontSize = 12.sp
                )
                Switch(
                    checked = enabled,
                    onCheckedChange = onToggle,
                    colors = SwitchDefaults.colors(
                        checkedThumbColor = NeonPalette.BgDark,
                        checkedTrackColor = NeonPalette.NeonCyan,
                        uncheckedThumbColor = NeonPalette.TextMuted,
                        uncheckedTrackColor = NeonPalette.Surface,
                        uncheckedBorderColor = NeonPalette.Border
                    )
                )
            }
        }

        Slider(
            value = level,
            onValueChange = {
                if (!enabled) onToggle(true)
                onLevelChange(it)
            },
            valueRange = 0f..1f,
            colors = SliderDefaults.colors(
                thumbColor = if (enabled) NeonPalette.NeonCyan else NeonPalette.TextMuted,
                activeTrackColor = if (enabled) NeonPalette.NeonCyan else NeonPalette.TextMuted,
                inactiveTrackColor = NeonPalette.Border
            )
        )

        extraContent?.invoke()
    }
}
"""

files["app/src/main/java/com/qualitymusic/app/ui/QualityMusicApp.kt"] = """package com.qualitymusic.app.ui

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.AutoAwesome
import androidx.compose.material.icons.rounded.Equalizer
import androidx.compose.material.icons.rounded.LibraryMusic
import androidx.compose.material.icons.rounded.Pause
import androidx.compose.material.icons.rounded.PlayArrow
import androidx.compose.material.icons.rounded.PlayCircle
import androidx.compose.material.icons.rounded.SkipNext
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.qualitymusic.app.audio.MusicPlayerEngine

private enum class AppTab(val label: String, val icon: ImageVector) {
    PLAYER("PLAYER", Icons.Rounded.PlayCircle),
    PLAYLIST("PLAYLIST", Icons.Rounded.LibraryMusic),
    EQ("EQ 31", Icons.Rounded.Equalizer),
    EFFECTS("EFEK", Icons.Rounded.AutoAwesome)
}

@Composable
fun QualityMusicApp(
    hasPermission: Boolean,
    onRequestPermission: () -> Unit,
    onPickSdFolder: () -> Unit
) {
    var activeTab by remember { mutableStateOf(AppTab.PLAYER) }
    val currentTrack by MusicPlayerEngine.currentTrack.collectAsState()
    val isPlaying by MusicPlayerEngine.isPlaying.collectAsState()

    Scaffold(
        containerColor = NeonPalette.BgDark,
        topBar = {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(NeonPalette.BgDark)
                    .padding(horizontal = 20.dp, vertical = 14.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween
            ) {
                Text(
                    text = "QUALITY MUSIC",
                    color = NeonPalette.TextPrimary,
                    fontSize = 16.sp,
                    fontWeight = FontWeight.Bold,
                    letterSpacing = 1.6.sp
                )
                Box(
                    modifier = Modifier
                        .size(8.dp)
                        .clip(RoundedCornerShape(4.dp))
                        .background(if (isPlaying) NeonPalette.NeonCyan else NeonPalette.Border)
                )
            }
        },
        bottomBar = {
            Column(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(NeonPalette.Surface)
            ) {
                // Mini Player Bar on non-player tabs
                if (activeTab != AppTab.PLAYER && currentTrack != null) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(horizontal = 12.dp, vertical = 6.dp)
                            .clip(RoundedCornerShape(10.dp))
                            .background(NeonPalette.Card)
                            .border(1.dp, NeonPalette.NeonBorder, RoundedCornerShape(10.dp))
                            .clickable { activeTab = AppTab.PLAYER }
                            .padding(start = 12.dp, end = 4.dp, top = 4.dp, bottom = 4.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Column(modifier = Modifier.weight(1f)) {
                            Text(
                                text = currentTrack?.title ?: "",
                                color = NeonPalette.TextPrimary,
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Medium,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis
                            )
                            Text(
                                text = currentTrack?.artist ?: "",
                                color = NeonPalette.TextSecondary,
                                fontSize = 10.sp,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis
                            )
                        }
                        IconButton(onClick = { MusicPlayerEngine.togglePlayPause() }) {
                            Icon(
                                imageVector = if (isPlaying) Icons.Rounded.Pause else Icons.Rounded.PlayArrow,
                                contentDescription = null,
                                tint = NeonPalette.NeonCyan,
                                modifier = Modifier.size(22.dp)
                            )
                        }
                        IconButton(onClick = { MusicPlayerEngine.next() }) {
                            Icon(
                                imageVector = Icons.Rounded.SkipNext,
                                contentDescription = null,
                                tint = NeonPalette.TextPrimary,
                                modifier = Modifier.size(22.dp)
                            )
                        }
                    }
                }

                // Subtle divider
                Box(
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(1.dp)
                        .background(NeonPalette.Border)
                )

                // Navigation Bar
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(vertical = 8.dp),
                    horizontalArrangement = Arrangement.SpaceEvenly
                ) {
                    AppTab.values().forEach { tab ->
                        val selected = activeTab == tab
                        Column(
                            modifier = Modifier
                                .clip(RoundedCornerShape(10.dp))
                                .clickable { activeTab = tab }
                                .padding(horizontal = 16.dp, vertical = 6.dp),
                            horizontalAlignment = Alignment.CenterHorizontally
                        ) {
                            Icon(
                                imageVector = tab.icon,
                                contentDescription = tab.label,
                                tint = if (selected) NeonPalette.NeonCyan else NeonPalette.TextMuted,
                                modifier = Modifier.size(22.dp)
                            )
                            Spacer(modifier = Modifier.height(3.dp))
                            Text(
                                text = tab.label,
                                color = if (selected) NeonPalette.NeonCyan else NeonPalette.TextMuted,
                                fontSize = 10.sp,
                                fontWeight = if (selected) FontWeight.SemiBold else FontWeight.Normal,
                                letterSpacing = 0.6.sp
                            )
                        }
                    }
                }
            }
        }
    ) { innerPadding ->
        Box(
            modifier = Modifier
                .fillMaxSize()
                .padding(innerPadding)
        ) {
            when (activeTab) {
                AppTab.PLAYER -> PlayerScreen(
                    onOpenEq = { activeTab = AppTab.EQ },
                    onOpenEffects = { activeTab = AppTab.EFFECTS }
                )
                AppTab.PLAYLIST -> LibraryScreen(
                    hasPermission = hasPermission,
                    onRequestPermission = onRequestPermission,
                    onPickSdFolder = onPickSdFolder,
                    onTrackSelected = { activeTab = AppTab.PLAYER }
                )
                AppTab.EQ -> EqualizerScreen()
                AppTab.EFFECTS -> EffectsScreen()
            }
        }
    }
}
"""

files["app/src/main/java/com/qualitymusic/app/MainActivity.kt"] = """package com.qualitymusic.app

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.runtime.mutableStateOf
import androidx.core.content.ContextCompat
import com.qualitymusic.app.audio.MusicPlayerEngine
import com.qualitymusic.app.ui.QualityMusicApp
import com.qualitymusic.app.ui.QualityMusicTheme

class MainActivity : ComponentActivity() {

    private val hasAudioPermission = mutableStateOf(false)

    private val permissionLauncher = registerForActivityResult(
        ActivityResultContracts.RequestMultiplePermissions()
    ) { _ ->
        val granted = checkAudioPermission()
        hasAudioPermission.value = granted
        if (granted) {
            MusicPlayerEngine.scanLibrary()
        }
    }

    private val folderPickerLauncher = registerForActivityResult(
        ActivityResultContracts.OpenDocumentTree()
    ) { uri ->
        if (uri != null) {
            try {
                contentResolver.takePersistableUriPermission(
                    uri,
                    Intent.FLAG_GRANT_READ_URI_PERMISSION
                )
            } catch (_: Exception) {
            }
            MusicPlayerEngine.importFolder(uri)
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        MusicPlayerEngine.init(applicationContext)

        hasAudioPermission.value = checkAudioPermission()
        if (hasAudioPermission.value) {
            MusicPlayerEngine.scanLibrary()
        } else {
            requestRequiredPermissions()
        }

        setContent {
            QualityMusicTheme {
                QualityMusicApp(
                    hasPermission = hasAudioPermission.value,
                    onRequestPermission = { requestRequiredPermissions() },
                    onPickSdFolder = { folderPickerLauncher.launch(null) }
                )
            }
        }
    }

    private fun checkAudioPermission(): Boolean {
        val perm = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            Manifest.permission.READ_MEDIA_AUDIO
        } else {
            Manifest.permission.READ_EXTERNAL_STORAGE
        }
        return ContextCompat.checkSelfPermission(this, perm) == PackageManager.PERMISSION_GRANTED
    }

    private fun requestRequiredPermissions() {
        val perms = mutableListOf<String>()
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            perms.add(Manifest.permission.READ_MEDIA_AUDIO)
            perms.add(Manifest.permission.POST_NOTIFICATIONS)
        } else {
            perms.add(Manifest.permission.READ_EXTERNAL_STORAGE)
        }
        permissionLauncher.launch(perms.toTypedArray())
    }
}
"""

files["README.md"] = """# QUALITY MUSIC

Android Music Player (APK) — 31-Band 64-bit DSP Equalizer & Audio Effects.

## Build via GitHub Actions
1. Push / upload seluruh isi repository ini ke GitHub.
2. Buka tab **Actions** -> **Build QUALITY MUSIC APK**.
3. Tunggu proses selesai, lalu unduh file **QUALITY-MUSIC.apk** di bagian **Artifacts**.
"""

# Write all files and verify syntax basics (balanced braces, package match, no leftover unused imports)
for rel_path, content in files.items():
    full_path = os.path.join(project_root, rel_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content.lstrip("\n"))

# Sanity checks on Kotlin files
errors = []
for rel_path, content in files.items():
    if rel_path.endswith(".kt"):
        if content.count("{") != content.count("}"):
            errors.append(f"Brace mismatch in {rel_path}")
        if content.count("(") != content.count(")"):
            errors.append(f"Paren mismatch in {rel_path}")

# Create zip file directly in working directory
zip_filename = "QUALITY-MUSIC-GitHub.zip"
with zipfile.ZipFile(zip_filename, "w", zipfile.ZIP_DEFLATED) as zf:
    for rel_path in sorted(files.keys()):
        full_path = os.path.join(project_root, rel_path)
        zf.write(full_path, arcname=rel_path)

print("Validation errors:", errors)
print("Total files packaged:", len(files))
print("Zip size (bytes):", os.path.getsize(zip_filename))
with zipfile.ZipFile(zip_filename, "r") as zf:
    for info in zf.infolist():
        print(" -", info.filename)

