#!/usr/bin/env bash
OUT=theme-context.txt; : > $OUT
sec(){ printf '\n\n===== %s =====\n' "$1" >> $OUT; }
sec "palette.h"; cat src/ui/palette.h 2>/dev/null | head -120 >> $OUT
sec "تعريف ACC / ACC2 / ACC_FG"; grep -rn "define ACC\|ACC_FG\|ACC2\b" src --include=*.h --include=*.c | grep -E "define|^[^:]*:[0-9]+:(uint32_t|static|int|void)" | cut -c1-240 | head -40 >> $OUT
sec "lglass (كل التعريفات)"; grep -rn "lglass_" src --include=*.h --include=*.c | grep -vE "^\S+:[0-9]+:\s+.*lglass_(accent|light)\(" | cut -c1-260 | head -40 >> $OUT
sec "الدالة lglass_accent و lglass_light كاملة"; for f in $(grep -rln "^void lglass_\|^static void lglass_" src); do echo "## $f"; grep -n "lglass_" $f | head -3; done >> $OUT
awk '/lglass_(accent|light)\(/ && /\{/ {p=1} p {print FILENAME":"FNR": "$0} /^}/ {p=0}' $(grep -rl "lglass_accent" src --include=*.c | head -3) | cut -c1-300 | head -90 >> $OUT
sec "إعدادات Appearance في settings.c"; grep -n "lookAcc\|lookB\|lookS\|set_look\|accent\|Accent\|\"acc" src/screens/settings.c | cut -c1-300 | head -60 >> $OUT
sec "أين يُقرأ لون التمييز من store"; grep -rn "store_get(\"acc\|store_get(\"theme\|accent_set\|app_accent\|ACC =" src | cut -c1-260 | head -30 >> $OUT
sec "الألوان الثابتة الأكثر تكراراً"; grep -rhoE "RGBA?\([0-9]+, ?[0-9]+, ?[0-9]+(, ?[0-9]+)?\)" src --include=*.c | sort | uniq -c | sort -rn | head -25 >> $OUT
sec "i18n: ملف الإعدادات العربي"; ls assets/i18n | head -20 >> $OUT
echo "DONE: $(wc -c < $OUT) bytes -> $OUT"
