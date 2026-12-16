#!/bin/bash
EX="--exclude-dir=.git --exclude-dir=third_party --exclude-dir=build --exclude-dir=dist --exclude-dir=_archive --exclude-dir=node_modules --exclude-dir=i18n --exclude=*.tar.gz --exclude=*.bundle --exclude=report*.txt --exclude=LICENSE --exclude=*LICENSE*"
{
echo "=== اسم المطور / روابطه ==="
grep -rnIiE $EX "Fh4h7|github\.com/|gitlab\.com/|ko-fi|patreon|paypal|buymeacoffee|donate|sponsor" . | cut -c1-200 | head -60
echo; echo "=== بطاقة الدعم: من يستدعيها ==="
grep -rnI $EX "supportcard\|supcard\|support_card\|supcard_" src | cut -c1-200 | head -30
echo; echo "=== التحديثات ==="
grep -rnIiE $EX "releases|api\.github|update_open|update_check|update_avail" src | cut -c1-200 | head -30
echo; echo "=== رفع السجلات للمطور ==="
grep -rnIiE $EX "relay|X-SB-|logs\.|sending your logs" src | cut -c1-200 | head -20
echo; echo "=== welcome.c حول الأسطر 110-118 ==="
sed -n '108,120p' src/screens/welcome.c | cut -c1-250
echo; echo "=== أسماء في appinfo / pkg ==="
grep -rnIiE "id|vendor|author|maintainer|publisher" pkg/*.json 2>/dev/null | cut -c1-200 | head -20
echo; echo "=== حزمة الأندرويد ==="
grep -rn "applicationId\|namespace\|package=" androidtv/app/build.gradle androidtv/app/src/main/AndroidManifest.xml | cut -c1-200
} > report2.txt 2>&1
echo "تم: $(wc -l < report2.txt) سطر"
