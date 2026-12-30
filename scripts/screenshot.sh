#!/bin/bash
set -e
mkdir -p shots
adb install -r android/app/build/outputs/apk/debug/app-debug.apk
adb shell am start -W -n com.ravcut.app/.MainActivity
sleep 10
adb exec-out screencap -p > shots/1-home.png
adb shell uiautomator dump /sdcard/ui.xml
adb pull /sdcard/ui.xml
B=$(grep -o 'text="Continue story"[^>]*bounds="[^"]*"' ui.xml | grep -o 'bounds="[^"]*"')
read x1 y1 x2 y2 <<< "$(echo "$B" | grep -o '[0-9]\+' | tr '\n' ' ')"
adb shell input tap $(((x1+x2)/2)) $(((y1+y2)/2))
sleep 5
adb exec-out screencap -p > shots/2-chat.png
adb shell uiautomator dump /sdcard/ui.xml
adb pull /sdcard/ui.xml
grep -q 'Message likho' ui.xml
