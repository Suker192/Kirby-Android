#!/data/data/com.termux/files/usr/bin/bash
set -e

echo "===== CRIANDO KIRBY ANDROID ====="

mkdir -p app/src/main/java/com/suker/kirbyandroid
mkdir -p app/src/main/cpp
mkdir -p app/src/main/res/values
mkdir -p .github/workflows

cat > settings.gradle <<'EOF'
pluginManagement {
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
rootProject.name = "KirbyAndroid"
include ':app'
EOF

cat > build.gradle <<'EOF'
plugins {
    id 'com.android.application' version '8.7.3' apply false
}
EOF

cat > gradle.properties <<'EOF'
org.gradle.jvmargs=-Xmx3g -Dfile.encoding=UTF-8
android.useAndroidX=true
EOF

cat > app/build.gradle <<'EOF'
plugins {
    id 'com.android.application'
}

android {
    namespace 'com.suker.kirbyandroid'
    compileSdk 35

    defaultConfig {
        applicationId 'com.suker.kirbyandroid'
        minSdk 23
        targetSdk 35
        versionCode 1
        versionName '0.1.0'

        ndk {
            abiFilters 'arm64-v8a'
        }

        externalNativeBuild {
            cmake {
                cppFlags '-std=c++17'
            }
        }
    }

    ndkVersion '28.2.13676358'

    externalNativeBuild {
        cmake {
            path file('src/main/cpp/CMakeLists.txt')
            version '3.22.1'
        }
    }
}
EOF

cat > app/src/main/AndroidManifest.xml <<'EOF'
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <application
        android:allowBackup="false"
        android:label="Kirby Android"
        android:theme="@style/AppTheme"
        android:hasCode="true">

        <activity
            android:name=".MainActivity"
            android:screenOrientation="landscape"
            android:configChanges="orientation|screenSize|keyboardHidden"
            android:exported="true">

            <intent-filter>
                <action android:name="android.intent.action.MAIN"/>
                <category android:name="android.intent.category.LAUNCHER"/>
            </intent-filter>

        </activity>
    </application>
</manifest>
EOF

cat > app/src/main/res/values/styles.xml <<'EOF'
<resources>
    <style name="AppTheme" parent="@android:style/Theme.Material.Light.NoActionBar">
        <item name="android:fontFamily">sans</item>
        <item name="android:colorAccent">#F58AB5</item>
        <item name="android:windowLightStatusBar">false</item>
        <item name="android:navigationBarColor">#171321</item>
        <item name="android:statusBarColor">#171321</item>
    </style>
</resources>
EOF

cat > app/src/main/java/com/suker/kirbyandroid/MainActivity.java <<'EOF'
package com.suker.kirbyandroid;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Color;
import android.view.View;
import android.view.MotionEvent;

public class MainActivity extends Activity {

    static {
        System.loadLibrary("kirby");
    }

    public native String nativeGetStatus();

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_FULLSCREEN |
            View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY |
            View.SYSTEM_UI_FLAG_LAYOUT_STABLE |
            View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION |
            View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
        );
        setContentView(new KirbyView());
    }

    class KirbyView extends View {
        Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
        String touchMessage = "Toque na tela para testar";

        KirbyView() {
            super(MainActivity.this);
            setFocusable(true);
        }

        @Override
        protected void onDraw(Canvas canvas) {
            super.onDraw(canvas);

            canvas.drawColor(Color.rgb(23, 19, 33));

            paint.setColor(Color.rgb(245, 138, 181));
            canvas.drawCircle(getWidth() / 2f, getHeight() / 2f - 35, 55, paint);

            paint.setColor(Color.WHITE);
            paint.setTextAlign(Paint.Align.CENTER);
            paint.setTextSize(30);
            canvas.drawText("KIRBY ANDROID", getWidth() / 2f,
                getHeight() / 2f + 65, paint);

            paint.setTextSize(17);
            canvas.drawText(nativeGetStatus(), getWidth() / 2f,
                getHeight() / 2f + 100, paint);

            paint.setTextSize(15);
            canvas.drawText(touchMessage, getWidth() / 2f,
                getHeight() - 35, paint);
        }

        @Override
        public boolean onTouchEvent(MotionEvent event) {
            if (event.getAction() == MotionEvent.ACTION_DOWN) {
                touchMessage = "Toque detectado!";
                invalidate();
                return true;
            }
            return true;
        }
    }
}
EOF

cat > app/src/main/cpp/CMakeLists.txt <<'EOF'
cmake_minimum_required(VERSION 3.22.1)
project(kirby)

add_library(kirby SHARED native-lib.cpp)

find_library(log-lib log)

target_link_libraries(kirby ${log-lib})
EOF

cat > app/src/main/cpp/native-lib.cpp <<'EOF'
#include <jni.h>

extern "C"
JNIEXPORT jstring JNICALL
Java_com_suker_kirbyandroid_MainActivity_nativeGetStatus(
    JNIEnv* env,
    jobject /* this */) {

    return env->NewStringUTF(
        "C++ NDK ativo | Android nativo"
    );
}
EOF

cat > .github/workflows/android.yml <<'EOF'
name: Build Kirby Android APK

on:
  workflow_dispatch:
  push:
    branches: [ "master", "main" ]

jobs:
  build:
    runs-on: ubuntu-latest

    steps:
      - name: Baixar projeto
        uses: actions/checkout@v4

      - name: Configurar Java
        uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: '17'

      - name: Configurar Gradle
        uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: '8.9'

      - name: Configurar Android SDK
        uses: android-actions/setup-android@v3

      - name: Instalar componentes Android
        run: |
          sdkmanager "platforms;android-35"
          sdkmanager "build-tools;35.0.0"
          sdkmanager "ndk;28.2.13676358"
          sdkmanager "cmake;3.22.1"

      - name: Compilar APK
        run: gradle assembleDebug

      - name: Salvar APK
        uses: actions/upload-artifact@v4
        with:
          name: Kirby-Android-debug
          path: app/build/outputs/apk/debug/app-debug.apk
EOF

cat > .gitignore <<'EOF'
.gradle/
build/
app/build/
local.properties
*.iml
.idea/
.externalNativeBuild/
.cxx/
EOF

echo
echo "===== PROJETO CRIADO ====="
find . -maxdepth 5 -type f | sort
echo
echo "Estrutura inicial criada com sucesso."
