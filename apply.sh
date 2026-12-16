#!/bin/bash
set -e
cd /workspaces/androidtv
[ -f f1.png ] || { echo "ارفع الشعار باسم f1.png أولاً"; exit 1; }

# 1) اسم التطبيق -> F1
sed -i 's|<string name="app_name">.*</string>|<string name="app_name">F1</string>|' androidtv/app/src/main/res/values/strings.xml
FILES=$(grep -rlI "Stremio Origin" src assets/i18n assets/*.json pkg androidtv/app/src 2>/dev/null || true)
[ -n "$FILES" ] && sed -i 's/Stremio Origin Plus/F1/g; s/Stremio Origin/F1/g' $FILES

# 2) حذف ذكر الديسكورد من رسالة السجلات (ومن كل الترجمات)
OLDK="Thank you. If you contact us on Discord or in GitHub issues, mention this reference."
NEWK="Thank you. Mention this reference if you contact us."
sed -i "s|$OLDK|$NEWK|g" src/screens/logcard.c
python3 - << 'PY'
import json, glob
old = "Thank you. If you contact us on Discord or in GitHub issues, mention this reference."
for f in glob.glob("assets/i18n/*.logs.json"):
    try:
        d = json.load(open(f, encoding="utf-8"))
        if old in d:
            d.pop(old)
            json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    except Exception as e:
        print("تخطي", f, e)
PY

# 3) README: حذف رابط الديسكورد
sed -i '/discord.gg/d' README.md
rm -f docs/discord.svg

# 4) الشعار
pip install pillow --break-system-packages -q 2>/dev/null || pip install pillow -q
python3 - << 'PY'
from PIL import Image
import os
src = Image.open("f1.png").convert("RGB")
targets = ["assets/icon.png","assets/logo.png","assets/splashicon.png","pkg/icon.png","pkg/largeIcon.png"]
res = "androidtv/app/src/main/res"
for root,_,fs in os.walk(res):
    for n in fs:
        if n in ("ic_launcher.png","banner.png","channel_logo.png"):
            targets.append(os.path.join(root,n))
for t in targets:
    if not os.path.exists(t): continue
    w,h = Image.open(t).size
    s = min(w,h)
    logo = src.resize((s,s), Image.LANCZOS)
    canvas = Image.new("RGB",(w,h),(0,0,0))
    canvas.paste(logo,((w-s)//2,(h-s)//2))
    canvas.save(t)
    print("تم:", t, w, h)
PY
echo "انتهى. راجع التغييرات بـ: git status"
