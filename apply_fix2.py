#!/usr/bin/env python3
# Run from the project root:  python3 apply_fix2.py
# 1) Search = IPTV only (no IMDb, no TMDB, no Cinemeta/Stremio)
# 2) Home catalogs: the films/series lists are fetched per category (fast) and the whole lists are warmed in the background
import os, sys

def rd(p):
    with open(p, encoding="utf-8") as f: return f.read()
def wr(p, s):
    with open(p, "w", encoding="utf-8") as f: f.write(s)

def patch(path, steps, optional=False):
    if not os.path.isfile(path):
        print("MISSING " + path); 
        if not optional: sys.exit(1)
        return
    s = rd(path); done = 0
    for old, new, marker in steps:
        if marker in s: done += 1; continue
        if old not in s:
            print("%s  %s: anchor not found: %s" % ("SKIPPED" if optional else "FAILED", path, old[:70]))
            if not optional: sys.exit(1)
            continue
        s = s.replace(old, new, 1)
    wr(path, s); print("ok  " + path)

SC = "src/screens/search.c"
patch(SC, [
  ("sb_suggest(p, on_sug, (void *)(uintptr_t)S.tok);",
   "S.topDone = 1; S.nsug = 0; (void)on_sug; (void)on_coll; /* IPTV only: no IMDb suggestions */", "/* IPTV only: no IMDb"),
  ("if (strlen(p) >= 3) { char enc[200], path[400];",
   "if (0 && strlen(p) >= 3) { char enc[200], path[400];", "if (0 && strlen(p) >= 3)"),
  ("int n = sb_search_defs(p, defs, NCAT); /* (static: each holds its addon's whole address) */",
   "int n = sb_search_defs(p, defs, NCAT); /* (static: each holds its addon's whole address) */\n"
   "  { int k = 0; for (int i = 0; i < n; i++) if (strstr(defs[i].path, \"/xt_search\") || strstr(defs[i].path, \"/xtm_search\") || strstr(defs[i].path, \"/xts_search\")) { if (k != i) defs[k] = defs[i]; k++; } n = k; } /* IPTV only: the IPTV account's own searches */",
   "/* IPTV only: the IPTV account's own searches */"),
  ("if (!n) { char enc[200]; urlenc(p, enc, sizeof enc);", "if (0 && !n) { char enc[200]; urlenc(p, enc, sizeof enc);", "if (0 && !n)"),
  ("for (int c = 0; c < S.ncat; c++) itemlist_clear(&S.cat[c]); S.ncat = n;",
   "if (!n) { for (int c = 0; c < S.ncat; c++) itemlist_clear(&S.cat[c]); S.ncat = 0; merge(); return; }\n  for (int c = 0; c < S.ncat; c++) itemlist_clear(&S.cat[c]); S.ncat = n;", "S.ncat = 0; merge(); return; }"),
])

JV = "androidtv/app/src/main/java/app/stremioorigin/tv/XtreamAddon.java"
patch(JV, [
  ("Snap<Vid> sn = vidAll(series);\n        if (catalogId.equals(pre + \"more\")) {",
   "if (!catalogId.equals(pre + \"more\") && (series ? serB : vodB).snap == null) { /* whole list not in yet: only this category from the panel (fast) */\n"
   "            String id0 = catalogId.startsWith(pre) ? catalogId.substring(pre.length()) : catalogId;\n"
   "            for (int i = 0; i < cap; i++) if (cs.get(i).id.equals(id0)) return vidsOne(series, id0);\n"
   "            return Collections.emptyList(); }\n"
   "        Snap<Vid> sn = vidAll(series);\n        if (catalogId.equals(pre + \"more\")) {", "whole list not in yet"),
  ("try { vodCats(); serCats(); } catch (Exception e) { }",
   "try { vodCats(); serCats(); } catch (Exception e) { }\n            try { vidAll(false); vidAll(true); } catch (Exception e) { } /* (the whole lists, in the background: search and big catalogs answer from them) */", "the whole lists, in the background"),
], optional=True)
print("\nDone. Rebuild the app (Android part too).")
