#!/usr/bin/env python3
# Run from the project root:  python3 apply_fix3.py
import os, sys
def rd(p):
    with open(p, encoding="utf-8") as f: return f.read()
def wr(p, s):
    with open(p, "w", encoding="utf-8") as f: f.write(s)
def patch(path, steps, optional=False):
    if not os.path.isfile(path):
        print("MISSING " + path)
        if not optional: sys.exit(1)
        return
    s = rd(path)
    for old, new, marker in steps:
        if marker in s: continue
        if old not in s:
            print("%s %s: anchor not found: %s" % ("SKIPPED" if optional else "FAILED", path, old[:70]))
            if not optional: sys.exit(1)
            continue
        s = s.replace(old, new, 1)
    wr(path, s); print("ok  " + path)

# 1) Home: the IPTV account lists hundreds of LIVE categories first; they used up all of Home's slots, so the films/series
#    catalogs (listed after them) never got in. Home's own list now leaves the live categories out (Live TV reads them with its own big list).
patch("src/core/stremio.c", [
  ("*cid && iptv_home_ok(ad, ctype, cid) && addon_cat_default_extra(cat, ex, sizeof ex) == 0 && seen++ >= from",
   "*cid && iptv_home_ok(ad, ctype, cid) && !(iptv_addon(ad) && max < 1000 && !strcmp(ctype, \"tv\")) /*IPTVLIVESKIP*/ && addon_cat_default_extra(cat, ex, sizeof ex) == 0 && seen++ >= from",
   "/*IPTVLIVESKIP*/"),
])

# 2) Search: at most 60 films / series per answer (it was up to 3000 each: slow, and heavy on the TV's memory)
patch("androidtv/app/src/main/java/app/stremioorigin/tv/XtreamAddon.java", [
  ("for (int i = 0; i < Math.min(MAX_FOUND, a.size()); i++) b.append(i > 0 ? \",\" : \"\").append(card(a.get(i), series));",
   "for (int i = 0; i < Math.min(60, a.size()); i++) b.append(i > 0 ? \",\" : \"\").append(card(a.get(i), series)); /*SEARCH60*/",
   "/*SEARCH60*/"),
], optional=True)
print("\nDone. Rebuild.")
