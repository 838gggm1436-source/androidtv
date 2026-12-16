#!/usr/bin/env bash
# كل ملف قائمة يُختار يُحفظ باسمه الخاص بدل commentary.m3u (فلا يمسح الثاني الأول).
# التشغيل من جذر المشروع:  bash apply-files-fix.sh      للتراجع:  bash apply-files-fix.sh undo
J="androidtv/app/src/main/java/app/stremioorigin/tv/Iptv.java"
[ -f "$J" ] || { echo "❌ لم أجد $J — شغّل السكربت من /workspaces/androidtv"; exit 1; }
if [ "$1" = "undo" ]; then cp "$J.bak-files" "$J" && echo "↩️ تم الرجوع"; exit 0; fi
command -v python3 >/dev/null || { echo "❌ python3 غير موجود"; exit 1; }

python3 - "$J" <<'PYEOF'
import sys, shutil
J = sys.argv[1]
s = open(J, encoding="utf-8").read()
if "pickedName" in s:
    print("✅ الإصلاح مطبّق مسبقاً."); sys.exit(0)

old = 'File dst = new File(dir, "commentary.m3u"), tmp = new File(dir, "commentary.m3u.tmp");'
if s.count(old) != 1:
    print("❌ لم أجد سطر نسخ الملف بالشكل المتوقع. لم يتغير شيء.")
    print("   شغّل: grep -n 'commentary.m3u' " + J + "   وأرسل لي الناتج"); sys.exit(1)
new = ('String pn = "commentary_" + System.currentTimeMillis() + "_" + pickedName(a, uri); if (!pn.toLowerCase().endsWith(".m3u") && !pn.toLowerCase().endsWith(".m3u8")) pn += ".m3u"; '
       'File dst = new File(dir, pn), tmp = new File(dir, pn + ".tmp");')
s = s.replace(old, new)

anchor = "static void pickBegin() {"
if s.count(anchor) != 1:
    print("❌ لم أجد pickBegin. لم يتغير شيء."); sys.exit(1)
helper = r'''/* the picked file's own name (cleaned): each file is kept under a name of its own, so a second one never replaces the first */
    private static String pickedName(MainActivity a, Uri uri) {
        String n = "";
        try (android.database.Cursor q = a.getContentResolver().query(uri, new String[] { "_display_name" }, null, null, null)) { if (q != null && q.moveToFirst()) n = q.getString(0); } catch (Exception ignore) { }
        if (n == null || n.isEmpty()) n = String.valueOf(uri.getLastPathSegment());
        n = n.replaceAll("[^\\p{L}\\p{N}._-]", "_"); if (n.length() > 40) n = n.substring(0, 40);
        return n.isEmpty() ? "list" : n;
    }
    '''
s = s.replace(anchor, helper + anchor)
shutil.copy(J, J + ".bak-files")
open(J, "w", encoding="utf-8").write(s)
print("✅ تم التطبيق (نسخة احتياطية: Iptv.java.bak-files)")
print("⚠️ الآن: احذف القوائم الحالية من الإعدادات، ثم أضف الملفين من جديد.")
PYEOF
