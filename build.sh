#!/usr/bin/env bash
# Compila i signa ColorClues.apk sense Gradle.
# Funciona amb l'SDK d'Android (Android Studio: $ANDROID_HOME) o amb els paquets d'Ubuntu
# (apt install aapt dalvik-exchange apksigner zipalign android-sdk-platform-23).
# Ús: ./build.sh            -> build/ColorClues.apk (versió final)
#     ./build.sh install    -> versió de depuració, instal·lada al mòbil amb adb
set -euo pipefail
cd "$(dirname "$0")"

SDK="${ANDROID_HOME:-${ANDROID_SDK_ROOT:-/usr/lib/android-sdk}}"
BT="$(ls -d "$SDK"/build-tools/*/ 2>/dev/null | sort -V | tail -1)"
JAR="$(ls "$SDK"/platforms/android-*/android.jar 2>/dev/null | sort -V | tail -1)"
[ -n "$JAR" ] || { echo "No trobo android.jar dins $SDK/platforms"; exit 1; }
tool(){ if [ -x "$BT/$1" ]; then echo "$BT/$1"; else command -v "$1"; fi; }
AAPT="$(tool aapt)"; ZIPALIGN="$(tool zipalign)"; APKSIGNER="$(tool apksigner)"
echo "SDK: $SDK"; echo "android.jar: $JAR"

rm -rf gen obj build && mkdir -p gen obj build
"$AAPT" package -f -m -J gen -M AndroidManifest.xml -S res -I "$JAR"
javac -nowarn -source 8 -target 8 -bootclasspath "$JAR" -d obj \
  src/cat/colorclues/MainActivity.java gen/cat/colorclues/R.java

if [ -x "$BT/d8" ]; then
  "$BT/d8" --release --min-api 23 --lib "$JAR" --output build $(find obj -name '*.class')
elif [ -x "$BT/dx" ]; then
  "$BT/dx" --dex --output=build/classes.dex obj
else
  dalvik-exchange --dex --output=build/classes.dex obj
fi

DEBUG=""; [ "${1:-}" = "install" ] && DEBUG="--debug-mode"
"$AAPT" package -f $DEBUG -M AndroidManifest.xml -S res -A assets -I "$JAR" -0 arsc -F build/unsigned.apk
(cd build && "$AAPT" add unsigned.apk classes.dex >/dev/null)
"$ZIPALIGN" -p -f 4 build/unsigned.apk build/aligned.apk

# Mateixa clau sempre, perquè el mòbil accepti les actualitzacions sense desinstal·lar
[ -f key.jks ] || keytool -genkeypair -keystore key.jks -alias app -keyalg RSA -keysize 2048 \
  -validity 10000 -storepass:file key.pass -keypass:file key.pass -dname "CN=Color Clues"
"$APKSIGNER" sign --ks key.jks --ks-key-alias app --ks-pass file:key.pass \
  --out build/ColorClues.apk build/aligned.apk
"$APKSIGNER" verify build/ColorClues.apk && echo "OK -> build/ColorClues.apk"

if [ "${1:-}" = "install" ]; then
  adb install -r build/ColorClues.apk
  adb shell am start -n cat.colorclues/.MainActivity
fi
