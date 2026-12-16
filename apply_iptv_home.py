#!/usr/bin/env python3
# Run from the project root:  python3 apply_iptv_home.py
# Adds "Home catalogs": choose up to 16 IPTV movie/series catalogs to show on Home (Settings > IPTV > Home catalogs).
import os, sys

def rd(p):
    with open(p, encoding="utf-8") as f: return f.read()
def wr(p, s):
    with open(p, "w", encoding="utf-8") as f: f.write(s)

def patch(path, steps):
    s = rd(path)
    for old, new, kind in steps:
        if kind == "once" and new in s: continue
        if old not in s:
            print("FAILED in %s: anchor not found:\n  %s" % (path, old[:90])); sys.exit(1)
        s = s.replace(old, new, 1)
    wr(path, s); print("ok  " + path)

for need in ["src/core/iptv.c", "src/core/iptv.h", "src/core/stremio.c", "src/core/app.h", "src/main.c", "src/screens/iptv.c"]:
    if not os.path.isfile(need):
        print("Run this from the project root (missing %s)" % need); sys.exit(1)

# 1) iptv.h
h = rd("src/core/iptv.h")
if "iptv_home_toggle" not in h:
    add = ("\n/* ---- Home catalogs: the films/series catalogs chosen to show on Home ---- */\n"
           "#define IPTV_HOME_MAX 16\n"
           "int iptv_home_has(const char *type, const char *id);\n"
           "int iptv_home_n(void);\n"
           "int iptv_home_toggle(const char *type, const char *id); /* 1 done, 0 the limit is reached */\n")
    i = h.rfind("#endif"); wr("src/core/iptv.h", h[:i] + add + h[i:]); print("ok  src/core/iptv.h")

# 2) iptv.c
c = rd("src/core/iptv.c")
if "iptv_home_toggle" not in c:
    c += r'''
/* ---- Home catalogs: the films/series catalogs the person chose to show on Home ("type|id" per line) ---- */
int iptv_home_has(const char *t, const char *id) {
  char k[200]; snprintf(k, sizeof k, "%s|%s", t, id); size_t l = strlen(k);
  for (const char *p = store_get("iptvHome", ""); *p; ) { size_t n = strcspn(p, "\n"); if (n == l && !strncmp(p, k, l)) return 1; p += n; if (*p == '\n') p++; }
  return 0; }
int iptv_home_n(void) { int n = 0; for (const char *p = store_get("iptvHome", ""); *p; ) { size_t l = strcspn(p, "\n"); if (l) n++; p += l; if (*p == '\n') p++; } return n; }
int iptv_home_toggle(const char *t, const char *id) {
  char k[200], out[IPTV_HOME_MAX * 200 + 1]; snprintf(k, sizeof k, "%s|%s", t, id); size_t l = strlen(k), o = 0; int n = 0, found = 0; out[0] = 0;
  for (const char *p = store_get("iptvHome", ""); *p; ) { size_t m = strcspn(p, "\n");
    if (m == l && !strncmp(p, k, l)) found = 1; else if (m && o + m + 2 < sizeof out) { o += (size_t)snprintf(out + o, sizeof out - o, "%s%.*s", n ? "\n" : "", (int)m, p); n++; }
    p += m; if (*p == '\n') p++; }
  if (!found) { if (n >= IPTV_HOME_MAX) return 0; snprintf(out + o, sizeof out - o, "%s%s", n ? "\n" : "", k); }
  store_set("iptvHome", out); store_flush(); return 1; }
'''
    wr("src/core/iptv.c", c); print("ok  src/core/iptv.c")

# 3) stremio.c
patch("src/core/stremio.c", [
    ("static int iptv_tab_only(const cJSON *ad, const char *ctype) { return iptv_addon(ad) && ctype && strcmp(ctype, \"tv\") && strcmp(ctype, \"channel\"); }\n",
     "static int iptv_tab_only(const cJSON *ad, const char *ctype) { return iptv_addon(ad) && ctype && strcmp(ctype, \"tv\") && strcmp(ctype, \"channel\"); }\n"
     "static int iptv_home_ok(const cJSON *ad, const char *ctype, const char *cid) { return !iptv_tab_only(ad, ctype) || iptv_home_has(ctype, cid); } /* (films and series of the IPTV account: on Home only the ones chosen in Settings) */\n",
     "once"),
    ("*cid && !iptv_tab_only(ad, ctype) && addon_cat_default_extra(cat, ex, sizeof ex) == 0 && seen++ >= from",
     "*cid && iptv_home_ok(ad, ctype, cid) && addon_cat_default_extra(cat, ex, sizeof ex) == 0 && seen++ >= from", "once"),
])

# 4) new screen
wr("src/screens/iptvhome.h", '''#ifndef SB_IPTVHOME_H
#define SB_IPTVHOME_H
#include "core/app.h"
extern Screen iptvHomeScreen;
#endif
''')
wr("src/screens/iptvhome.c", r'''/* Home catalogs: every films and series catalog of the IPTV account; OK turns one on or off for Home (up to IPTV_HOME_MAX). */
#include "screens/iptvhome.h"
#include "core/app.h"
#include "core/keys.h"
#include "core/i18n.h"
#include "core/iptv.h"
#include "core/stremio.h"
#include "ui/shared.h"
#include "ui/gfx.h"
#include "ui/text.h"
#include "ui/widgets.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define RH 68.0f
static struct { CatalogDef *d; int n, foc; float scroll; } H;
static const char *cid_of(const CatalogDef *d) { const char *s = strrchr(d->path, '/'); return s ? s + 1 : ""; }
static void enter(const void *p) { (void)p; free(H.d); H.d = malloc(sizeof(CatalogDef) * 1100); H.n = 0; H.foc = 0; H.scroll = 0;
  if (!H.d) return; H.n = sb_iptv_defs("movie", H.d, 550); H.n += sb_iptv_defs("series", H.d + H.n, 550); }
static void leave(void) { extern void board_home_relayout(void); board_home_relayout(); free(H.d); H.d = NULL; H.n = 0; }
static int key(int k) {
  if (k == K_BACK) return 0;
  if (k == K_DOWN && H.foc < H.n - 1) H.foc++; else if (k == K_UP && H.foc > 0) H.foc--;
  else if (k == K_OK && H.n) { if (!iptv_home_toggle(H.d[H.foc].type, cid_of(&H.d[H.foc]))) toast(T("Up to 16 catalogs"), 2000, NULL); }
  return 1; }
static void tick(float dt) { float want = (H.foc - 3) * RH; if (want < 0) want = 0; H.scroll += (want - H.scroll) * (dt > 0.05f ? 0.5f : dt * 10); }
static void draw(void) {
  gfx_rect(0, 0, SB_W, SB_H, RGBA(12, 11, 17, 255)); float W = 1280, X = SB_W / 2 - W / 2;
  char h[96]; snprintf(h, sizeof h, "%s  %d/%d", T("Home catalogs"), iptv_home_n(), IPTV_HOME_MAX); text_draw(h, X, 60, 34, 700, WHITE_A(230), 0, W, ALIGN_LEFT);
  gfx_clip_push(0, 130, SB_W, SB_H - 130);
  for (int i = 0; i < H.n; i++) { float y = 150 + i * RH - H.scroll; if (y < 90 || y > SB_H) continue;
    int f = i == H.foc, on = iptv_home_has(H.d[i].type, cid_of(&H.d[i]));
    gfx_rrect(X, y, W, RH - 8, 18, WHITE_A(f ? 44 : 18)); if (f) gfx_ring(X, y, W, RH - 8, 18, 2.5f, ACC | 0xff000000u);
    char t[160]; snprintf(t, sizeof t, "%s · %s", H.d[i].title, !strcmp(H.d[i].type, "movie") ? T("Movies") : T("Series"));
    text_draw(t, X + 28, y + 13, 28, 500, WHITE_A(255), 0, W - 200, ALIGN_LEFT);
    text_draw(on ? T("On") : T("Off"), X + W - 28, y + 13, 28, 700, on ? ACC | 0xff000000u : WHITE_A(120), 0, 140, ALIGN_RIGHT); }
  gfx_clip_pop(); }
Screen iptvHomeScreen = { enter, leave, key, tick, draw };
''')
print("ok  src/screens/iptvhome.h/.c")

# 5) app.h, 6) main.c
patch("src/core/app.h", [("SCR_FILES, SCR_N }", "SCR_FILES, SCR_IPTVHOME, SCR_N }", "once")])
patch("src/main.c", [
    ('#include "screens/files.h"\n', '#include "screens/files.h"\n#include "screens/iptvhome.h"\n', "once"),
    ("app_register(SCR_FILES, &filesScreen);", "app_register(SCR_FILES, &filesScreen); app_register(SCR_IPTVHOME, &iptvHomeScreen);", "once"),
])

# 7) the settings row
patch("src/screens/iptv.c", [
    ("R_ADULT, R_CONNECT,", "R_ADULT, R_HOME, R_CONNECT,", "once"),
    ("if (r == R_PICK || r == R_SHIFT) return 0;", "if (r == R_HOME) return iptv_configured(); if (r == R_PICK || r == R_SHIFT) return 0;", "once"),
    ('case R_NLIVE: return T("Live channels");', 'case R_HOME: return T("Home catalogs (movies and series)"); case R_NLIVE: return T("Live channels");', "once"),
    ("case R_LOAD: if (S.listBusy)", 'case R_HOME: snprintf(o, cap, "%d", iptv_home_n()); break; case R_LOAD: if (S.listBusy)', "once"),
    ("case R_CONNECT: connect_now(); break;", "case R_HOME: app_go(SCR_IPTVHOME, NULL, 0); break; case R_CONNECT: connect_now(); break;", "once"),
])

# Makefile / CMake check
for mk in ["Makefile", "CMakeLists.txt"]:
    if os.path.isfile(mk) and "iptvhome" not in rd(mk) and "iptvtab" in rd(mk):
        print("NOTE: %s lists source files by name: add src/screens/iptvhome.c next to iptvtab.c" % mk)
print("\nDone. Build the app, then: Settings > IPTV and commentary > Home catalogs.")
