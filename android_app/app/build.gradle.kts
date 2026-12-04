plugins { id("com.android.application"); id("org.jetbrains.kotlin.android") }
android {
    namespace = "com.shreediamond.jarvis"
    compileSdk = 35
    defaultConfig {
        applicationId = "com.shreediamond.jarvis"
        minSdk = 26
        targetSdk = 35
        versionCode = 3
        versionName = "1.3.0"
    }
}
dependencies { implementation("androidx.core:core-ktx:1.15.0") }
