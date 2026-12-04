package com.shreediamond.jarvis

import android.Manifest
import android.app.Activity
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Bundle
import android.provider.MediaStore
import android.provider.Settings
import android.speech.RecognizerIntent
import android.speech.SpeechRecognizer
import android.speech.tts.TextToSpeech
import java.util.Locale
import android.speech.RecognitionListener
import android.widget.*
import androidx.core.app.ActivityCompat
import java.net.HttpURLConnection
import java.net.URL
import kotlin.concurrent.thread

class MainActivity : Activity() {
    private lateinit var host: EditText
    private lateinit var secret: EditText
    private lateinit var command: EditText
    private lateinit var status: TextView
    private lateinit var approval: CheckBox
    private var tts: TextToSpeech? = null
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (ActivityCompat.checkSelfPermission(this, Manifest.permission.RECORD_AUDIO) != PackageManager.PERMISSION_GRANTED)
            ActivityCompat.requestPermissions(this, arrayOf(Manifest.permission.RECORD_AUDIO), 1)
        tts = TextToSpeech(this) { result ->
            if (result == TextToSpeech.SUCCESS) tts?.language = Locale("hi", "IN")
        }
        val root = LinearLayout(this).apply { orientation=LinearLayout.VERTICAL; setPadding(24,32,24,24) }
        root.addView(TextView(this).apply { text="JARVIS AI ADVANCED"; textSize=25f })
        root.addView(TextView(this).apply { text="Phone ↔ Windows PC • Same trusted Wi-Fi" })
        host=EditText(this).apply { hint="PC IP (e.g. 192.168.1.10)" }
        secret=EditText(this).apply { hint="Private pairing token"; inputType=0x00000081 }
        command=EditText(this).apply { hint="Command likhein ya Speak dabayein" }
        status=TextView(this).apply { text="PC agent start karke IP aur token enter karein." }
        approval=CheckBox(this).apply { text="Sensitive action ko approve karta/karti hoon" }
        root.addView(host); root.addView(secret); root.addView(command); root.addView(approval)
        root.addView(Button(this).apply { text="Test connection"; setOnClickListener { request("/health", "", false, true) } })
        root.addView(Button(this).apply { text="Show PC installed apps"; setOnClickListener { fetchPcApps() } })
        root.addView(Button(this).apply { text="Send command"; setOnClickListener { sendCommand(false) } })
        root.addView(Button(this).apply { text="Speak Hindi"; setOnClickListener { listen() } })
        root.addView(status)
        setContentView(ScrollView(this).apply { addView(root) })
    }
    private fun listen() {
        if (!SpeechRecognizer.isRecognitionAvailable(this)) { status.text="Speech recognition service unavailable"; return }
        val sr=SpeechRecognizer.createSpeechRecognizer(this)
        sr.setRecognitionListener(object: RecognitionListener {
            override fun onResults(b:Bundle?) {
                val words=b?.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION)?.firstOrNull().orEmpty()
                command.setText(words)
                // Risky actions are never auto-approved by voice.
                sendCommand(false); sr.destroy()
            }
            override fun onError(e:Int) { status.text="Voice error: $e"; sr.destroy() }
            override fun onReadyForSpeech(p:Bundle?) {}
            override fun onBeginningOfSpeech() {}
            override fun onRmsChanged(v:Float) {}
            override fun onBufferReceived(b:ByteArray?) {}
            override fun onEndOfSpeech() {}
            override fun onPartialResults(b:Bundle?) {}
            override fun onEvent(t:Int,b:Bundle?) {}
        })
        sr.startListening(Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE,"hi-IN")
        })
        status.text="Sun raha hoon..."
    }
    private fun fetchPcApps() {
        val ip=host.text.toString().trim(); val key=secret.text.toString()
        if (ip.isBlank() || key.isBlank()) { status.text="PC IP aur pairing token enter karein"; return }
        status.text="PC apps list load ho rahi hai..."
        thread {
            try {
                val c=URL("http://$ip:8765/apps").openConnection() as HttpURLConnection
                c.connectTimeout=5000; c.readTimeout=7000
                c.setRequestProperty("Authorization","Bearer $key")
                val stream=if(c.responseCode<400)c.inputStream else c.errorStream
                val body=stream.bufferedReader().use{it.readText()}
                runOnUiThread { status.text=body }
                c.disconnect()
            } catch(e:Exception) { runOnUiThread { status.text="App list failed: ${e.message}" } }
        }
    }

    private fun sendCommand(approved:Boolean) {
        val text = command.text.toString()
        val approveThisAction = approved || approval.isChecked
        approval.isChecked = false // approval is one-shot; never silently carries to the next command
        if (runPhoneAction(text)) return
        request("/assistant",text,approveThisAction,false)
    }

    // Phone-local actions are deliberately limited to launching common apps/settings.
    // Commands must explicitly say "phone" or "mobile" so they are not confused with PC actions.
    private fun runPhoneAction(raw:String): Boolean {
        val q = raw.lowercase().trim()
        if (!q.startsWith("phone ") && !q.startsWith("mobile ") && !q.startsWith("phone par ") && !q.startsWith("mobile par ")) return false
        try {
            when {
                q.contains("whatsapp") -> launchPhoneApp("com.whatsapp", "WhatsApp")
                q.contains("chrome") -> launchPhoneApp("com.android.chrome", "Chrome")
                q.contains("youtube") -> launchPhoneApp("com.google.android.youtube", "YouTube")
                q.contains("maps") || q.contains("map") -> launchPhoneApp("com.google.android.apps.maps", "Google Maps")
                q.contains("settings") -> { startActivity(Intent(Settings.ACTION_SETTINGS)); status.text="Phone Settings opened" }
                q.contains("camera") -> { startActivity(Intent(MediaStore.ACTION_IMAGE_CAPTURE)); status.text="Phone Camera opened" }
                q.contains("dialer") || q.contains("phone app") -> { startActivity(Intent(Intent.ACTION_DIAL)); status.text="Phone dialer opened" }
                else -> { status.text="Phone command supported nahi hai. WhatsApp, Chrome, YouTube, Maps, Settings, Camera ya Dialer try karein." }
            }
        } catch (e: Exception) { status.text="Phone app open nahi hua: ${e.message}" }
        return true
    }

    private fun launchPhoneApp(packageName:String, label:String) {
        val launch = packageManager.getLaunchIntentForPackage(packageName)
        if (launch == null) { status.text="$label installed nahi hai"; return }
        startActivity(launch)
        status.text="$label opened on phone"
    }
    override fun onDestroy() {
        tts?.stop()
        tts?.shutdown()
        super.onDestroy()
    }

    private fun request(path:String,cmd:String,approved:Boolean,isHealth:Boolean) {
        val ip=host.text.toString().trim(); val key=secret.text.toString()
        if(ip.isBlank()) { status.text="PC IP enter karein"; return }
        if(!isHealth && key.isBlank()) { status.text="Pairing token enter karein"; return }
        status.text="Connecting..."
        thread {
            try {
                val c=URL("http://$ip:8765$path").openConnection() as HttpURLConnection
                c.connectTimeout=5000; c.readTimeout=5000
                if(!isHealth) {
                    c.requestMethod="POST"; c.doOutput=true
                    c.setRequestProperty("Content-Type","application/json")
                    c.setRequestProperty("Authorization","Bearer $key")
                    val escaped=cmd.replace("\\","\\\\").replace("\"","\\\"")
                    c.outputStream.use { it.write("{\"command\":\"$escaped\",\"approved\":$approved}".toByteArray()) }
                }
                val stream=if(c.responseCode<400)c.inputStream else c.errorStream
                val body=stream.bufferedReader().use{it.readText()}
                runOnUiThread {
                    status.text=body
                    val spoken = body.replace("{", " ").replace("}", " ").replace("\"", " ").replace("[", " ").replace("]", " ").take(350)
                    tts?.speak(spoken, TextToSpeech.QUEUE_FLUSH, null, "jarvis-response")
                }
                c.disconnect()
            } catch(e:Exception) { runOnUiThread { status.text="Connection failed: ${e.message}" } }
        }
    }
}
