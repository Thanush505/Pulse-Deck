#!/bin/bash
# Run from a build directory with android-35/android.jar, android-15 build tools,
# ZXing core 3.5.3 and a local signing key named pulse.jks. Requires JDK 21.
set -eu
src=$(dirname "$(realpath "$0")")
mkdir -p classes
android-15/aapt2 compile --dir "$src/res" -o res.zip
android-15/aapt2 link --java generated -o base.apk -I android-35/android.jar -A "$src/assets" --manifest "$src/AndroidManifest.xml" res.zip
java -m jdk.compiler/com.sun.tools.javac.Main -source 8 -target 8 -bootclasspath android-15/core-lambda-stubs.jar:android-35/android.jar -classpath core-3.5.3.jar -d classes "$src"/*.java generated/app/pulsedeck/control/R.java
android-15/d8 --min-api 28 --lib android-35/android.jar --output . $(find classes -name '*.class') core-3.5.3.jar
python -c 'import zipfile; zipfile.ZipFile("base.apk","a",compression=8).write("classes.dex")'
android-15/zipalign -f 4 base.apk aligned.apk
android-15/apksigner sign --ks pulse.jks --ks-pass file:pass.txt --out PulseDeck.apk aligned.apk
android-15/apksigner verify -v PulseDeck.apk
android-15/aapt dump badging PulseDeck.apk | head
