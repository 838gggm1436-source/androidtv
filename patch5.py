S = "src/screens/settings.c"
B = "src/core/store.c"
s = open(S, encoding="utf-8").read()
b = open(B, encoding="utf-8").read()

if "lic_read" in s:
    print("معدّل مسبقاً")
    raise SystemExit

K1 = "+ 14 + 16 + text_line_height(26); return b > AB_ICO"
K2 = "+ 14 + sh, hd = about_hd()"
K3 = "int n = update_note_count(); if (!n) return;"
K4 = "static void preview_about(float x, float y, float w) {"
K5 = "void store_init(const char *dataDir) {"

for k, t in ((K1, s), (K2, s), (K3, s), (K4, s), (K5, b)):
    if t.count(k) != 1:
        print("خطأ في:", k, t.count(k))
        raise SystemExit

EXTRA = "+ 14 + 2 * text_line_height(24) + 8"

s = s.replace(K1, "+ 14 + 16 + text_line_height(26) " + EXTRA + "; return b > AB_ICO")
s = s.replace(K2, "+ 14 + sh " + EXTRA + ", hd = about_hd()")
s = s.replace(K3, """{ char la[96], lb[96]; lic_read(la, lb, sizeof la); ty += sh + 14;
    text_draw(la, tx, ty, 24, 500, WHITE_A(200), 0, 0, al); ty += text_line_height(24) + 8;
    text_draw(lb, tx, ty, 24, 500, WHITE_A(200), 0, 0, al); }
  """ + K3)

HELPER = """#include <time.h>
#include <stdio.h>
#include <stdlib.h>
extern const char *store_dir(void);
/* license info for About: <data>/license.txt, line 1 = app expiry (ms), line 2 = IPTV expiry (unix s) */
static void lic_line(char *out, size_t n, const char *label, long long sec) {
  long long now = (long long)time(NULL);
  if (sec <= 0) snprintf(out, n, "%s: -", label);
  else if (sec < now) snprintf(out, n, "%s: expired", label);
  else snprintf(out, n, "%s: %lld days left", label, (sec - now) / 86400);
}
static void lic_read(char *a, char *b, size_t n) {
  char p[1200]; snprintf(p, sizeof p, "%s/license.txt", store_dir());
  long long e1 = 0, e2 = 0; FILE *f = fopen(p, "r");
  if (f) { char l1[64] = "", l2[64] = ""; if (fgets(l1, sizeof l1, f)) e1 = atoll(l1) / 1000; if (fgets(l2, sizeof l2, f)) e2 = atoll(l2); fclose(f); }
  lic_line(a, n, "App subscription", e1); lic_line(b, n, "IPTV subscription", e2);
}
"""
s = s.replace(K4, HELPER + K4)
b = b.replace(K5, "const char *store_dir(void) { return dir; }\n" + K5)

open(S, "w", encoding="utf-8").write(s)
open(B, "w", encoding="utf-8").write(b)
print("تم")