#!/bin/bash
cd /workspaces/androidtv
git add -A && git commit -qm "before cleanup" || true
ME="838gggm1436-source"

# 1) روابط التبرع وGitHub الخاصة بالمطور (تختفي صفوف الدعم لأنها مشروطة بوجود الرابط)
sed -i 's|"url": "https://ko-fi.com/simussu"|"url": ""|; s|"github": "https://github.com/stremio-origin/androidtv"|"github": ""|' assets/whatsnew.json

# 2) بطاقة الدعم: لا تظهر أبداً
sed -i 's|^void supportcard_tick(void) {|void supportcard_tick(void) { return;|' src/screens/supportcard.c

# 3) جولة الترحيب: حذف جملة الدعم
sed -i 's|"Enjoying it? Support it, or star it on GitHub"|"Modified by Mustafa"|; s|"Made by one person in free time. No ads and no tracking."|"No ads and no tracking."|' src/screens/welcome.c

# 4) التحديثات: تُفحص من مستودعك أنت وليس مستودع المطور
sed -i "s|#define SB_UPD_OWNER \"Fh4h7\"|#define SB_UPD_OWNER \"$ME\"|" src/core/update.c

# 5) رابط البلاغات يشير لمستودعك
sed -i "s|github.com/stremio-origin/|github.com/$ME/|g" src/screens/logcard.c

# 6) README وملفات الوصف
sed -i '/ko-fi.com/d; /stremio-origin\/androidtv\/issues/d' README.md tools/homebrew/full_description.html
python3 - << 'PY'
p = "README.md"
L = open(p, encoding="utf-8").read().split("\n")
for i, l in enumerate(L):
    if l.startswith("Install with the Downloader app"):
        L[i] = "Open the APK from Releases on your Android TV. Allow installs from unknown sources."
t = "\n".join(L).replace("Stremio Origin", "F1").replace("github.com/stremio-origin/", "github.com/838gggm1436-source/")
open(p, "w", encoding="utf-8").write(t)
PY

echo; echo "=== فحص ما تبقى ==="
grep -rnIE "ko-fi|simussu|Fh4h7|stremio-origin/|discord" src assets/whatsnew.json README.md --exclude-dir=i18n | cut -c1-160
echo "انتهى"
