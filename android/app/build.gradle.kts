import java.util.Properties
import org.jetbrains.kotlin.gradle.dsl.JvmTarget

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

// Release signing: the upload key (never in git; see ANDROID.md, "Release build"), from
// android/upload-key.properties or else ~/.multiply-play/upload-key.properties (the owner's copy,
// read in place: nothing to copy before a build). Its storeFile is relative to the properties
// file's folder. Without either, a release build stops (end of this file).
val keyFile: File = listOf(
    rootProject.file("upload-key.properties"),
    File(System.getProperty("user.home"), ".multiply-play/upload-key.properties"),
).firstOrNull { it.exists() } ?: rootProject.file("upload-key.properties")

// -Punsigned: no signing at all, even when the key is there (the F-Droid build signs with its own key).
val unsigned = project.hasProperty("unsigned")
val signWithKey = keyFile.exists() && !unsigned

// -Pamazon: the Amazon Appstore edition (Fire tablets; AMAZON.md). Same app id and pages; the app
// hides the Google Play badge and points Play links to the app's Amazon Appstore page.
val amazon = project.hasProperty("amazon")

android {
    namespace = "by.multiply.app"
    compileSdk = 36

    defaultConfig {
        applicationId = "multiply.by.app"   // never change after publishing (the code's package, namespace, may differ)
        minSdk = 24
        targetSdk = 36
        versionCode = 20        // +1 for every upload to Play
        versionName = "1.0"
        buildConfigField("boolean", "AMAZON", amazon.toString())
    }

    // Release signing with the upload key (keyFile, above), unless -Punsigned (the F-Droid build:
    // unsigned even on a machine that has the key).
    if (signWithKey) {
        val key = Properties().apply { keyFile.inputStream().use { load(it) } }
        signingConfigs {
            create("upload") {
                val store = File(key.getProperty("storeFile"))
                storeFile = if (store.isAbsolute) store else File(keyFile.parentFile, store.path)
                storePassword = key.getProperty("storePassword")
                keyAlias = key.getProperty("keyAlias")
                keyPassword = key.getProperty("keyPassword")
            }
        }
    }

    buildFeatures { buildConfig = true }

    buildTypes {
        release {
            if (signWithKey) signingConfig = signingConfigs.getByName("upload")
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}

kotlin {
    compilerOptions { jvmTarget.set(JvmTarget.JVM_17) }
}

dependencies {
    implementation("androidx.activity:activity-ktx:1.10.1")
    implementation("androidx.webkit:webkit:1.14.0")
}

// The pages come from gather-assets.py (they are not in the repo). Without them, the snapshot in
// the pages submodule (android/pages, a separate repo: the F-Droid build) is copied in; with
// neither, stop with a clear message.
val siteDir = layout.projectDirectory.dir("src/main/assets/site").asFile
val siteFiles = File(siteDir, "files.txt")
val pagesSite = rootProject.file("pages/site")
tasks.named("preBuild") {
    doFirst {
        if (!siteFiles.exists() && File(pagesSite, "files.txt").exists()) {
            pagesSite.copyRecursively(siteDir, overwrite = true)
            logger.lifecycle("Games copied from the pages submodule (android/pages/site).")
        }
        if (!siteFiles.exists()) {
            throw GradleException(
                "The games are missing: run  python3 gather-assets.py  in the android folder first " +
                "(or  git submodule update --init  for the pages snapshot).")
        }
    }
}

// A release build without the upload key would be unsigned, and Play refuses it: stop instead
// (unless -Punsigned, below).
gradle.taskGraph.whenReady {
    val release = allTasks.any {
        it.project == project && it.name.endsWith("Release") &&
            (it.name.startsWith("bundle") || it.name.startsWith("assemble"))
    }
    // -Punsigned (the F-Droid build, which signs with its own key) allows an unsigned release.
    if (release && !keyFile.exists() && !unsigned) {
        throw GradleException(
            "No upload key: put upload-key.properties and upload-key.jks in ~/.multiply-play/ " +
            "(or in the android folder). See ANDROID.md, \"Release build\".")
    }
}
