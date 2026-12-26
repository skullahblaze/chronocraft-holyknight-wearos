plugins {
    id("com.android.application")
}

android {
    namespace = "com.chronocraft.holyknight.watchface"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.chronocraft.holyknight.watchface"
        // Watch Face Format v2 requires Wear OS 5+ (API 34+)
        minSdk = 34
        targetSdk = 35
        versionCode = 1
        versionName = "1.0.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            isShrinkResources = false
        }
        debug {
            isMinifyEnabled = false
        }
    }

    // Watch Face Format bundles are pure resource packages with no DEX/Java code
    packaging {
        resources {
            excludes += setOf("META-INF/LICENSE*", "META-INF/NOTICE*")
        }
    }
}
