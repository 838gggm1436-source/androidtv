#!/usr/bin/env bash
# إصلاح قوائم التعليق الصوتي المتعددة + أزرار التنقل بين القوائم في بطاقة التايم شفت.
# التشغيل من جذر المشروع:  bash apply-lists-fix.sh
# للتراجع:                 bash apply-lists-fix.sh undo
set -e

J="androidtv/app/src/main/java/app/stremioorigin/tv/Iptv.java"
FILES="$J src/core/iptv.c src/core/iptv.h src/screens/player.c"

for f in $FILES; do
  [ -f "$f" ] || { echo "❌ لم أجد $f — شغّل السكربت من /workspaces/androidtv"; exit 1; }
done

if [ "$1" = "undo" ]; then
  for f in $FILES; do
    [ -f "$f.bak-lists" ] && cp "$f.bak-lists" "$f" && echo "↩️ $f"
  done
  exit 0
fi

command -v python3 >/dev/null || { echo "❌ python3 غير موجود"; exit 1; }

python3 - "$J" <<'PYEOF'
import re, sys, shutil

J = sys.argv[1]
C, H, P = "src/core/iptv.c", "src/core/iptv.h", "src/screens/player.c"

def rd(p):
    with open(p, encoding="utf-8") as f: return f.read()

src = {p: rd(p) for p in (J, C, H, P)}

if "iptv_list_of" in src[H] and "cm_vis_n" in src[P] and "readSource" in src[J]:
    print("✅ الإصلاح مطبّق مسبقاً، لا شيء لفعله."); sys.exit(0)

def sub(path, old, new):
    n = src[path].count(old)
    if n != 1:
        print(f"❌ لم أجد الجزء المطلوب في {path} (وجدته {n} مرة):\n   {old[:110]}")
        print("   لم يتغير أي ملف. أرسل لي هذه الرسالة.")
        sys.exit(1)
    src[path] = src[path].replace(old, new)

# ---------------------------------------------------------------- Iptv.java
NEW_JAVA = r'''static void loadList(final String srcs) {
        listState = "busy"; listText = "";
        Thread t = new Thread(() -> {
            /* the sources come one per line (the app keeps up to 8 lists): each is read in turn; every entry carries the number of its list as a 4th field */
            StringBuilder sb = new StringBuilder(); int k = 0, li = 0; String firstErr = "";
            for (String part : (srcs == null ? "" : srcs).split("\n")) {
                String s = part.trim(); if (s.isEmpty()) continue;
                int idx = li++;
                try {
                    for (M3u.Entry e : M3u.parse(readSource(s))) { sb.append(e.name.replace('\t', ' ').replace('\n', ' ')).append('\t').append(e.url).append('\t').append(e.group.replace('\t', ' ')).append('\t').append(idx).append('\n'); k++; }
                } catch (SecurityException e) { if (firstErr.isEmpty()) firstErr = "err:The file cannot be read: pick it with Choose a file";
                } catch (IllegalStateException e) { if (firstErr.isEmpty()) firstErr = String.valueOf(e.getMessage());
                } catch (java.io.FileNotFoundException e) { if (firstErr.isEmpty()) firstErr = "err:File not found";
                } catch (Exception e) { if (firstErr.isEmpty()) firstErr = "err:No connection"; }
            }
            if (k == 0) { listState = firstErr.isEmpty() ? "err:No streams found in this list" : firstErr; return; }
            listText = sb.toString(); listState = "ok";
        }, "iptv-list");
        t.setDaemon(true); t.start();
    }
    /* one source's text: a link, a file's path or a content:// address; a refusal is an IllegalStateException whose message is the "err:..." text */
    private static String readSource(String s) throws Exception {
        InputStream in; HttpURLConnection c = null;
        if (s.startsWith("content://")) { MainActivity a = MainActivity.self; if (a == null) throw new IllegalStateException("err:The app is not ready"); in = a.getContentResolver().openInputStream(Uri.parse(s)); }
        else if (s.startsWith("file://") || s.startsWith("/")) { String path = s.startsWith("file://") ? Uri.parse(s).getPath() : s; File f = path == null ? null : new File(path);
            if (f == null || !f.isFile()) throw new IllegalStateException("err:File not found"); if (!f.canRead()) throw new IllegalStateException("err:The file cannot be read: pick it with Choose a file"); in = new FileInputStream(f); }
        else { c = (HttpURLConnection) new URL(s).openConnection(); c.setConnectTimeout(15000); c.setReadTimeout(30000); c.setInstanceFollowRedirects(true);
            c.setRequestProperty("User-Agent", "StremioOrigin/1.1 (Android TV)");
            if (c.getResponseCode() != 200) throw new IllegalStateException("err:HTTP " + c.getResponseCode()); in = c.getInputStream(); }
        if (in == null) throw new IllegalStateException("err:File not found");
        ByteArrayOutputStream o = new ByteArrayOutputStream(); byte[] b = new byte[16384]; int n;
        while ((n = in.read(b)) > 0 && o.size() < 8 * 1024 * 1024) o.write(b, 0, n); in.close(); if (c != null) c.disconnect();
        return o.toString("UTF-8");
    }'''

pat = re.compile(r'static void loadList\(final String src\) \{.*?"iptv-list"\);\s*t\.setDaemon\(true\);\s*t\.start\(\);\s*\}', re.S)
if len(pat.findall(src[J])) != 1:
    print("❌ لم أجد دالة loadList في Iptv.java بالشكل المتوقع. لم يتغير أي ملف."); sys.exit(1)
src[J] = pat.sub(lambda m: NEW_JAVA, src[J], count=1)

# ---------------------------------------------------------------- iptv.c
sub(C, "char **name, **url, **group; int n; } LST;", "char **name, **url, **group; int *lst; int n; } LST;")
sub(C, "free(LST.group); memset", "free(LST.group); free(LST.lst); memset")
sub(C, "LST.group = malloc(sizeof(char *) * (size_t)cap2);", "LST.group = malloc(sizeof(char *) * (size_t)cap2); LST.lst = malloc(sizeof(int) * (size_t)cap2);")
sub(C, "&& LST.url && LST.group; ) {", "&& LST.url && LST.group && LST.lst; ) {")
sub(C, "if (f1 && f2) { *f1 = 0; *f2 = 0;", "if (f1 && f2) { *f1 = 0; *f2 = 0; int li = 0; { char *f3 = strchr(f2 + 1, '\\t'); if (f3) { *f3 = 0; li = atoi(f3 + 1); } }")
sub(C, "LST.name = a; LST.url = b; LST.group = c; }", "LST.name = a; LST.url = b; LST.group = c; { int *d = realloc(LST.lst, sizeof(int) * (size_t)cap2); if (!d) break; LST.lst = d; } }")
sub(C, "LST.group[n] = f2 + 1; n++; }", "LST.group[n] = f2 + 1; LST.lst[n] = li; n++; }")
sub(C, 'const char *iptv_list_group(int i) { return i >= 0 && i < LST.n ? LST.group[i] : ""; }',
       'const char *iptv_list_group(int i) { return i >= 0 && i < LST.n ? LST.group[i] : ""; }\nint iptv_list_of(int i) { return i >= 0 && i < LST.n && LST.lst ? LST.lst[i] : 0; }   /* (which kept list entry i came from) */')

# ---------------------------------------------------------------- iptv.h
sub(H, "const char *iptv_list_name(int i), *iptv_list_url(int i), *iptv_list_group(int i);",
       "const char *iptv_list_name(int i), *iptv_list_url(int i), *iptv_list_group(int i);\nint  iptv_list_of(int i);                       /* the kept list (0, 1, ...) that entry i came from */")

# ---------------------------------------------------------------- player.c
sub(P, "int open, zone, c, row, top, mini; float mk;", "int open, zone, c, row, top, mini, lst; float mk;")
sub(P, "static void cm_draw(void);", r'''static void cm_draw(void);
/* several lists: the card shows the entries of one at a time (CM.lst); zone 4 is the bar that switches between them */
static int cm_lists(void) { int n = iptv_lists_n(); return n < 1 ? 1 : n; }
static int cm_vis_n(void) { int c = 0; for (int i = 0; i < iptv_list_n(); i++) if (iptv_list_of(i) == CM.lst) c++; return c; }
static int cm_vis_at(int k) { for (int i = 0, c = 0; i < iptv_list_n(); i++) if (iptv_list_of(i) == CM.lst) { if (c++ == k) return i; } return -1; }
static int cm_vis_pos(int real) { for (int i = 0, c = 0; i < iptv_list_n(); i++) if (iptv_list_of(i) == CM.lst) { if (i == real) return c; c++; } return -1; }
static void cm_list_step(int d) { int n = cm_lists(); CM.lst = ((CM.lst + d) % n + n) % n; CM.row = 0; CM.top = 0; }''')
sub(P, "int s = iptv_comment_selected(); CM.row = s >= 0 ? s + 1 : 0; CM.top = 0;",
       "int s = iptv_comment_selected(); if (s >= 0) CM.lst = iptv_list_of(s); if (CM.lst >= cm_lists()) CM.lst = 0; CM.row = s >= 0 && cm_vis_pos(s) >= 0 ? cm_vis_pos(s) + 1 : 0; CM.top = 0;")
sub(P, "else iptv_comment_choose(CM.row - 1); }",
       "else if (CM.zone == 4) cm_list_step(1); else iptv_comment_choose(CM.row == 0 ? -1 : cm_vis_at(CM.row - 1)); }")
sub(P, "int n = iptv_list_n() + 1;", "int n = cm_vis_n() + 1;")
sub(P, "if (CM.zone == 2) nudge_start(&P.nudge, k); else if (CM.c + d < 0",
       "if (CM.zone == 4) cm_list_step(d); else if (CM.zone == 2) nudge_start(&P.nudge, k); else if (CM.c + d < 0")
sub(P, "if (CM.row > 0) CM.row--; else { CM.zone = 1; if (CM.c > keyCap) CM.c = keyCap; }",
       "if (CM.row > 0) CM.row--; else if (iptv_lists_n() > 1) CM.zone = 4; else { CM.zone = 1; if (CM.c > keyCap) CM.c = keyCap; }")
sub(P, "else if (CM.zone == 3) { CM.zone = 0; CM.c = CM.mini ? 1 : 2; } else nudge_start(&P.nudge, k); }",
       "else if (CM.zone == 3) { CM.zone = 0; CM.c = CM.mini ? 1 : 2; } else if (CM.zone == 4) { CM.zone = 1; if (CM.c > keyCap) CM.c = keyCap; } else nudge_start(&P.nudge, k); }")
sub(P, "if (CM.mini) nudge_start(&P.nudge, k); else CM.zone = 2; }",
       "if (CM.mini) nudge_start(&P.nudge, k); else CM.zone = iptv_lists_n() > 1 ? 4 : 2; }")
sub(P, "else if (CM.row < n - 1) CM.row++; else nudge_start(&P.nudge, k); }",
       "else if (CM.zone == 4) { CM.zone = 2; CM.row = 0; } else if (CM.row < n - 1) CM.row++; else nudge_start(&P.nudge, k); }")
# drawing: the switch bar above the list, and the list of the chosen one only
sub(P, "{ int n = iptv_list_n() + 1, cur = iptv_comment_on() ? iptv_comment_selected() + 1 : 0;", r'''if (iptv_lists_n() > 1) { /* the lists: one button each way, the list's name between them (Left / Right, or OK for the next) */
    int foc = CM.open && CM.zone == 4, li = CM.lst < iptv_lists_n() ? CM.lst : 0; float bh = 62, aw = 96; char nm[80], lb[140]; iptv_lists_name(li, nm, sizeof nm); snprintf(lb, sizeof lb, "%s  (%d/%d)", nm, li + 1, iptv_lists_n());
    cm_btn(px, y, aw, bh, "\xe2\x80\xb9", foc, 34); cm_btn(px + pw - aw, y, aw, bh, "\xe2\x80\xba", foc, 34);
    text_draw(lb, X + W / 2, y + bh / 2 - text_line_height(26) / 2.0f, 26, 700, foc ? WHITE_A(255) : WHITE_A(210), 0, pw - aw * 2 - 24, ALIGN_CENTER); y += bh + 10; }
  { int n = cm_vis_n() + 1, cur = !iptv_comment_on() ? 0 : (cm_vis_pos(iptv_comment_selected()) >= 0 ? cm_vis_pos(iptv_comment_selected()) + 1 : -1);''')
sub(P, "const char *nm = i == 0 ? T(\"Commentary off\") : iptv_list_name(i - 1);",
       "const char *nm = i == 0 ? T(\"Commentary off\") : iptv_list_name(cm_vis_at(i - 1));")

# ---------------------------------------------------------------- write (all or nothing)
for p in (J, C, H, P):
    shutil.copy(p, p + ".bak-lists")
    with open(p, "w", encoding="utf-8") as f: f.write(src[p])
print("✅ تم التطبيق على 4 ملفات (نسخ احتياطية بامتداد .bak-lists)")
print("↩️ للتراجع: bash apply-lists-fix.sh undo")
PYEOF
