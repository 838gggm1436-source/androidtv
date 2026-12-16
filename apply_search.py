import re, sys
p = "src/screens/search.c"
s = open(p, encoding="utf-8").read()

def rep(old, new, label):
    global s
    if old not in s:
        print("لم يوجد:", label); sys.exit(1)
    s = s.replace(old, new, 1)
    print("تم:", label)

rep("#define SMAX 24", "#define SMAX 60", "SMAX")
rep("#define NCAT 16", "#define NCAT 24", "NCAT")
rep("S.liveAt = app_now() + 0.26;", "S.liveAt = app_now() + 0.08;", "تأخير الكتابة")
rep("S.catAt = app_now() + 0.5;", "S.catAt = app_now() + 0.05;", "تأخير الطلب")
s = s.replace("app_now() - S.firstAt >= 0.9", "app_now() - S.firstAt >= 0.35")
print("تم: مهلة التجميع")
rep("sb_catalog_url(defs[c].url, defs[c].type, 20,", "sb_catalog_url(defs[c].url, defs[c].type, 60,", "عدد نتائج الكتالوج")

old = re.search(r"  \{ int k = 0; for \(int i = 0; i < n; i\+\+\) if \(strstr\(defs\[i\]\.path, \"/xt_search\"\).*?IPTV only: the IPTV account's own searches \*/\n", s, re.S)
if not old:
    print("لم يوجد: فلتر IPTV"); sys.exit(1)
new = '  { int k = 0; for (int i = 0; i < n; i++) { const char *ty = defs[i].type; if (strcmp(ty, "movie") && strcmp(ty, "series")) continue; if (strstr(defs[i].path, "/live") || strstr(defs[i].url, "/live_") || strstr(defs[i].url, "get_live")) continue; if (k != i) defs[k] = defs[i]; k++; } n = k; } /* films and series only, no channels */\n'
s = s[:old.start()] + new + s[old.end():]
print("تم: فلتر أفلام ومسلسلات")

rep("if (0 && !n) { char enc[200]; urlenc(p, enc, sizeof enc); const char *ty[2]", "if (!n) { char enc[200]; urlenc(p, enc, sizeof enc); const char *ty[2]", "سينميتا احتياطي")

rep("if (plat_text_input() && S.zone == 0) kbd_start();", "if (S.zone == 0) kbd_start();", "كيبورد النظام عند الدخول")
rep("  if (S.zone == 0) {\n    if (k == K_LEFT) { if (S.kr == rows)",
    "  if (S.zone == 0) { kbd_start(); return 1; }\n  if (S.zone == 0) {\n    if (k == K_LEFT) { if (S.kr == rows)", "تحويل لوحة التطبيق")

rep("  for (int i = 0; i < NK + 3; i++) { float x, y, w; key_rect(i, &x, &y, &w); hit_add(x, y, w, 66, key_focus, NULL, i, 0); gfx_rrect(x, y, w, 66, 14, WHITE_A(15)); }",
    "  for (int i = 0; i < 0; i++) { float x, y, w; key_rect(i, &x, &y, &w); hit_add(x, y, w, 66, key_focus, NULL, i, 0); gfx_rrect(x, y, w, 66, 14, WHITE_A(15)); }", "إخفاء الأزرار 1")
rep("  for (int i = 0; i < NK + 3; i++) { float x, y, w; key_rect(i, &x, &y, &w); int f = act",
    "  for (int i = 0; i < 0; i++) { float x, y, w; key_rect(i, &x, &y, &w); int f = act", "إخفاء الأزرار 2")

open(p, "w", encoding="utf-8").write(s)
print("انتهى. الآن ابنِ المشروع.")
