#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
SDK_DIR="${ANDROID_HOME:-/opt/android-sdk}"
BUILD_TOOLS="$SDK_DIR/build-tools/35.0.0"
PLATFORM_JAR="$SDK_DIR/platforms/android-35/android.jar"

OUT_DIR="$ROOT_DIR/build/apk"
FLAT_DIR="$OUT_DIR/flat"
mkdir -p "$FLAT_DIR"

echo "==> 1. Compiling Wear OS resources with aapt2..."
"$BUILD_TOOLS/aapt2" compile \
  --dir "$ROOT_DIR/app/src/main/res" \
  -o "$FLAT_DIR/resources.zip"

echo "==> 2. Linking Watch Face Format APK..."
"$BUILD_TOOLS/aapt2" link \
  -I "$PLATFORM_JAR" \
  --manifest "$ROOT_DIR/app/src/main/AndroidManifest.xml" \
  --min-sdk-version 34 \
  --target-sdk-version 35 \
  --version-code 2 \
  --version-name "1.0.1" \
  -o "$OUT_DIR/chronocraft-holyknight-unsigned.apk" \
  "$FLAT_DIR/resources.zip"

echo "==> 3. Aligning APK with zipalign..."
"$BUILD_TOOLS/zipalign" -f -p 4 \
  "$OUT_DIR/chronocraft-holyknight-unsigned.apk" \
  "$OUT_DIR/chronocraft-holyknight-aligned.apk"

KEYSTORE="$OUT_DIR/debug.keystore"
if [ ! -f "$KEYSTORE" ]; then
  echo "==> 4. Generating debug signing keystore..."
  keytool -genkeypair -v \
    -keystore "$KEYSTORE" \
    -storepass android \
    -alias androiddebugkey \
    -keypass android \
    -keyalg RSA \
    -keysize 2048 \
    -validity 10000 \
    -dname "CN=ChronoCraft Debug,O=ChronoCraft,C=US" >/dev/null 2>&1
fi

echo "==> 5. Signing Wear OS APK with apksigner..."
"$BUILD_TOOLS/apksigner" sign \
  --ks "$KEYSTORE" \
  --ks-pass pass:android \
  --key-pass pass:android \
  --ks-key-alias androiddebugkey \
  --out "$OUT_DIR/chronocraft-holyknight-debug.apk" \
  "$OUT_DIR/chronocraft-holyknight-aligned.apk"

echo "==> 6. Verifying APK signature..."
"$BUILD_TOOLS/apksigner" verify --verbose "$OUT_DIR/chronocraft-holyknight-debug.apk" | head -n 6
ls -lh "$OUT_DIR/chronocraft-holyknight-debug.apk"
