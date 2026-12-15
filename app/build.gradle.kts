plugins {
    id("com.android.application")
    kotlin("android")
}

android {
    namespace = "org.leitoropds.app"
    compileSdk = 35
    buildToolsVersion = "35.0.0"

    defaultConfig {
        applicationId = "org.leitoropds.app"
        minSdk = 23
        targetSdk = 35
        versionCode = 1000000
        versionName = "1.0.0"
        val repository =
            providers.environmentVariable("GITHUB_REPOSITORY")
                .orElse("ksocontato-tech/leitor-opds").get()
        require(repository.matches(Regex("[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")))
        buildConfigField("String", "REPOSITORY", "\"$repository\"")
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    buildFeatures {
        buildConfig = true
    }

    val signingFile = providers.environmentVariable("APK_KEYSTORE_PATH").orNull
    if (signingFile != null) {
        signingConfigs.create("distribution") {
            storeFile = file(signingFile)
            storePassword = providers.environmentVariable("APK_STORE_PASSWORD").get()
            keyAlias = providers.environmentVariable("APK_KEY_ALIAS").get()
            keyPassword = providers.environmentVariable("APK_KEY_PASSWORD").get()
        }
        buildTypes.getByName("release").signingConfig = signingConfigs.getByName("distribution")
    }
}

kotlin {
    jvmToolchain(17)
}

dependencies {
    implementation(project(":core"))
}
