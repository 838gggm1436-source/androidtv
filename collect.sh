#!/bin/bash
OUT=report.txt
EX="--exclude-dir=.git --exclude-dir=node_modules --exclude-dir=third_party --exclude-dir=dist --exclude-dir=build --exclude-dir=_archive --exclude=*.tar.gz --exclude=*.bundle --exclude=report.txt --exclude=collect.sh"
{
echo "=== GIT ==="; git remote -v; git branch --show-current
echo; echo "=== ROOT ==="; ls -la
echo; echo "=== LICENSE (first 5 lines) ==="; head -5 LICENSE
echo; echo "=== README (first 40 lines) ==="; head -40 README.md
echo; echo "=== DISCORD ==="; grep -rniI $EX "discord" . | cut -c1-220 | head -60
echo; echo "=== STREMIO (files + count) ==="; grep -rliI $EX "stremio" . | head -80
echo; echo "=== STREMIO (lines, first 80) ==="; grep -rniI $EX "stremio" . | cut -c1-200 | head -80
echo; echo "=== COPYRIGHT/AUTHOR ==="; grep -rniIE $EX "copyright|author|developed by|made by|created by" . | cut -c1-200 | head -60
echo; echo "=== APP NAME / TITLE ==="; grep -rniIE $EX "app_name|android:label|productName|applicationName|<title>|APP_NAME|appName" . | cut -c1-200 | head -60
echo; echo "=== LOGO/ICON FILES ==="; find . \( -path ./.git -o -path ./node_modules -o -path ./third_party -o -path ./_archive \) -prune -o -type f \( -iname "*logo*" -o -iname "*icon*" -o -iname "*banner*" -o -iname "*splash*" -o -iname "*launcher*" \) -print | head -80
echo; echo "=== MANIFEST / BUILD FILES ==="; find . \( -path ./.git -o -path ./node_modules -o -path ./third_party -o -path ./_archive \) -prune -o -type f \( -name "AndroidManifest.xml" -o -name "strings.xml" -o -name "package.json" -o -name "CMakeLists.txt" -o -name "build.gradle*" -o -name "*.pro" \) -print | head -40
echo; echo "=== ABOUT / SETTINGS / VERSION TEXT ==="; grep -rniIE $EX "about|version" src assets 2>/dev/null | cut -c1-160 | head -50
echo; echo "=== SRC TREE (depth 2) ==="; find src androidtv assets -maxdepth 2 2>/dev/null | head -80
} > $OUT 2>&1
echo "تم. الملف: $OUT ($(wc -l < $OUT) سطر)"
