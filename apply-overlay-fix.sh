#!/usr/bin/env bash
# القناة المباشرة (والتعليق) لا تتوقف عند ظهور لوحة إعدادات Google TV أو أي لوحة فوق التطبيق.
# تتوقف فقط عند مغادرة التطبيق فعلاً (Home). الأفلام تبقى كما هي (تتوقف).
# التشغيل من جذر المشروع:  bash apply-overlay-fix.sh      للتراجع:  bash apply-overlay-fix.sh undo
V="androidtv/app/src/main/java/app/stremioorigin/tv/VideoPlane.java"
P="src/screens/player.c"
for f in "$V" "$P"; do [ -f "$f" ] || { echo "❌ لم أجد $f — شغّل السكربت من /workspaces/androidtv"; exit 1; }; done
if [ "$1" = "undo" ]; then
  for f in "$V" "$P"; do [ -f "$f.bak-overlay" ] && cp "$f.bak-overlay" "$f" && echo "↩️ $f"; done; exit 0
fi
command -v python3 >/dev/null || { echo "❌ python3 غير موجود"; exit 1; }

python3 - "$V" "$P" <<'PYEOF'
import sys, shutil
V, P = sys.argv[1], sys.argv[2]
src = {p: open(p, encoding="utf-8").read() for p in (V, P)}
if "liveMark" in src[V]:
    print("✅ الإصلاح مطبّق مسبقاً."); sys.exit(0)

def sub(path, old, new):
    n = src[path].count(old)
    if n != 1:
        print(f"❌ لم أجد الجزء المطلوب في {path} (وجدته {n} مرة):\n   {old[:100]}\n   لم يتغير أي ملف. أرسل لي هذه الرسالة.")
        sys.exit(1)
    src[path] = src[path].replace(old, new)

# ---- VideoPlane.java: a live channel is marked, and is paused only once the app is no longer seen (onStop), not under a panel (onPause)
sub(V, "private static volatile boolean film;",
       "private static volatile boolean film;\n    private static volatile boolean liveMark;   /* a live channel is loaded (marked at its load, and by video_set_live after it) */")
sub(V, "wantPlay = true; live = isLive;", "wantPlay = true; live = isLive; liveMark = isLive;")
sub(V, "public static void commentLive(int on) { Commentary.onLive(on != 0); }",
       "public static void commentLive(int on) { liveMark = on != 0; Commentary.onLive(on != 0); }")
sub(V, "static void onPause() { Commentary.pause();",
       "static void onPause() { if (liveMark) return; /* (a live channel plays on under a panel: Quick Settings, a notice; it is paused once the app is no longer seen, onStop) */ Commentary.pause();")
sub(V, "static void onStop() { run(() -> {",
       "static void onStop() { if (liveMark) Commentary.pause(); run(() -> { if (liveMark && player != null && player.isPlaying()) player.pause();")

# ---- player.c: behind another app / under a panel, a live channel is not paused (its controls still come back on return)
sub(P, "awayHold = 1; if (!paused() && video_state() == VID_PLAYING) { video_pause();",
       "awayHold = 1; if (!live_title() && !paused() && video_state() == VID_PLAYING) { video_pause();")
sub(P, "if (awayHold && video_state() == VID_PLAYING) {",
       "if (awayHold && !live_title() && video_state() == VID_PLAYING) {")

for p in (V, P):
    shutil.copy(p, p + ".bak-overlay")
    open(p, "w", encoding="utf-8").write(src[p])
print("✅ تم التطبيق على ملفين (نسخ احتياطية .bak-overlay)")
print("الآن ابنِ:  bash b.sh")
PYEOF
