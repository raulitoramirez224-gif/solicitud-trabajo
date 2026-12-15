#!/bin/bash
# Compila la APK con las herramientas de Android de Ubuntu:
# apt-get install android-sdk-platform-23 aapt apksigner dalvik-exchange zipalign
set -e
cd "$(dirname "$0")/app"
SDK=/usr/lib/android-sdk/platforms/android-23/android.jar
OUT=../build; rm -rf $OUT; mkdir -p $OUT/gen $OUT/classes
aapt package -f -m -J $OUT/gen -M AndroidManifest.xml -S res -I $SDK
javac --release 8 -nowarn -d $OUT/classes -classpath $SDK $(find src $OUT/gen -name '*.java') 2>&1 | grep -v warning || true
dalvik-exchange --dex --output=$OUT/classes.dex $OUT/classes
aapt package -f -0 arsc -0 html -M AndroidManifest.xml -S res -A assets -I $SDK -F $OUT/unsigned.apk
(cd $OUT && aapt add unsigned.apk classes.dex >/dev/null)
zipalign -f 4 $OUT/unsigned.apk $OUT/aligned.apk
KS=${KEYSTORE:-../gastos.keystore}
[ -f $KS ] || keytool -genkeypair -keystore $KS -storepass gastos123 -keypass gastos123 -alias gastos -keyalg RSA -keysize 2048 -validity 10000 -dname "CN=Mis gastos" >/dev/null 2>&1
apksigner sign --ks $KS --ks-pass pass:gastos123 --out ../MisGastos.apk $OUT/aligned.apk
echo "Listo: android/MisGastos.apk"
