#!/usr/bin/env python3
# Run from the project root: python3 apply_menus.py
import re, sys

files = {}

def load(p):
    if p not in files:
        files[p] = open(p, encoding="utf-8", errors="surrogateescape").read()
    return files[p]

def rep(p, old, new, count=1):
    s = load(p)
    if s.count(old) != count:
        sys.exit("STOP %s: expected %d, found %d: %s\nNothing was changed." % (p, count, s.count(old), old))
    files[p] = s.replace(old, new)

def line(p, start, fn):
    s = load(p)
    found = re.findall("^" + re.escape(start) + ".*$", s, re.M)
    if len(found) != 1:
        sys.exit("STOP %s: line not found: %s\nNothing was changed." % (p, start))
    files[p] = s.replace(found[0], fn(found[0]), 1)

A, S, M, C = "src/core/app.c", "src/screens/settings.c", "src/main.c", "src/screens/cwmenu.c"

if "navShow_" in load(A):
    sys.exit("Already applied.")

HELPERS = r'''/* tabs: slots NAV_DISC..NAV_IPTV = Library, Home, Files, IPTV; shown and ordered from Settings > Menus */
static int navShown(int i) { static const char *const K[4] = { "lib", "home", "files", "iptv" }; char k[24]; snprintf(k, sizeof k, "navShow_%s", K[i - NAV_DISC]); return strcmp(store_get(k, "true"), "false") != 0; }
static int navPos(int i) { static const char *const K[4] = { "lib", "home", "files", "iptv" }, *const D[4] = { "2", "1", "3", "4" }; char k[24]; snprintf(k, sizeof k, "navPos_%s", K[i - NAV_DISC]); return atoi(store_get(k, D[i - NAV_DISC])); }
static void navOrder(int *o) { for (int i = 0; i < 4; i++) { int c = NAV_DISC + i, j = i; while (j > 0 && navPos(o[j - 1]) > navPos(c)) { o[j] = o[j - 1]; j--; } o[j] = c; } }
static int navVis(int i) { if (i == NAV_SEARCH || i == NAV_SET) return 1; if (i < NAV_DISC || i > NAV_IPTV) return 0; if (navShown(i)) return 1;
  return i == NAV_IPTV && !navShown(NAV_DISC) && !navShown(NAV_HOME) && !navShown(NAV_LIB); } /* (never an empty bar) */
static int navFirst(void) { if (navVis(NAV_HOME)) return NAV_HOME; int o[4]; navOrder(o); for (int j = 0; j < 4; j++) if (navVis(o[j])) return o[j]; return NAV_IPTV; }
static int navLast(void) { int o[4]; navOrder(o); for (int j = 3; j >= 0; j--) if (navVis(o[j])) return o[j]; return NAV_IPTV; }'''

# Library tab (uses the hidden Discover slot)
rep(A, 'i == NAV_DISC ? T("Discover")', 'i == NAV_DISC ? T("Library")')
rep(A, 'i == NAV_DISC ? SCR_DISC', 'i == NAV_DISC ? SCR_LIB', 2)
line(A, "static int navVis(int i)", lambda l: HELPERS)
rep(A, "int ci = app_rtl() ? NAV_DISC + 3 - i : NAV_DISC + i;", "int o[4]; navOrder(o); int ci = o[app_rtl() ? 3 - i : i];")
line(A, "static void caps_span(", lambda l: "static void caps_span(float *x0, float *x1) { float a = 1e9f, b = -1e9f; for (int i = NAV_DISC; i <= NAV_IPTV; i++) if (topNav.chipW[i] > 0) { a = fminf(a, topNav.chipX[i]); b = fmaxf(b, topNav.chipX[i] + topNav.chipW[i]); } *x0 = a - 8; *x1 = b + 8; }")

# remote navigation follows the chosen order
rep(A, "if (!profiles_on()) topNav.idx = NAV_IPTV;", "if (!profiles_on()) topNav.idx = navLast();")
rep(A, "topNav.idx = NAV_IPTV; for (int j = 2; j < NAV_FACE; j++)", "topNav.idx = navLast(); for (int j = 2; j < NAV_FACE; j++)")
rep(A, "profiles_on() && topNav.idx == NAV_IPTV && k == K_RIGHT", "profiles_on() && topNav.idx == navLast() && k == K_RIGHT")
line(A, "    int dir = k == K_RIGHT ? 1 : -1, i = topNav.idx + dir;", lambda l:
    "    int dir = k == K_RIGHT ? 1 : -1, o[4], q[6] = { NAV_SET, NAV_SEARCH }, n = 2, at = 0; navOrder(o); for (int j = 0; j < 4; j++) if (navVis(o[j])) q[n++] = o[j];\n"
    "    if (topNav.idx == NAV_FACE) at = n; else for (int j = 0; j < n; j++) if (q[j] == topNav.idx) at = j;\n"
    "    int i = at + dir >= 0 && at + dir < n ? q[at + dir] : topNav.idx;")

# Back and startup go to Home, or the first shown tab when Home is hidden
for start in ("  if (topNav.active) { if (SCR != SCR_HOME)", "  if (SCR != SCR_HOME) { navf.kind = NAV_BACKZ"):
    line(A, start, lambda l: l.replace("SCR != SCR_HOME", "SCR != chipScr(navFirst())").replace("topNav.idx = NAV_HOME", "topNav.idx = navFirst()").replace("app_go(SCR_HOME,", "app_go(chipScr(navFirst()),"))
rep(A, "void topnav_focus(void) { topNav.active = 1;", "void topnav_start(void) { topNav.idx = navFirst(); app_go(chipScr(topNav.idx), NULL, 1); }\nvoid topnav_focus(void) { topNav.active = 1;")
rep(M, "topNav.idx = NAV_HOME; app_go(SCR_HOME, NULL, 1); splash_start(1, 0);", "extern void topnav_start(void); topnav_start(); splash_start(1, 0);")

# the "added to Library" animation lands on the Library tab
files[C] = load(C).replace("NAV_LIB", "NAV_DISC")

# Settings > Menus
ROWS = r'''static void nav_rows(void) {
  static const Opt PO[] = { { "1", "1" }, { "2", "2" }, { "3", "3" }, { "4", "4" } };
  static const char *const K[4] = { "home", "lib", "files", "iptv" }, *const N[4] = { "Home", "Library", "Files", "IPTV" };
  for (int i = 0; i < 4; i++) { char k[24], lb[40];
    snprintf(k, sizeof k, "navShow_%s", K[i]); snprintf(lb, sizeof lb, "Show %s", N[i]); set_s(&menuS[i * 2], k, lb, "", OO, 2, "true");
    snprintf(k, sizeof k, "navPos_%s", K[i]); snprintf(lb, sizeof lb, "%s position", N[i]); set_s(&menuS[i * 2 + 1], k, lb, "", PO, 4, PO[i].v); menuS[i * 2 + 1].sub = 1; }
}
static void nav_swap(const Setting *o, const char *v) { /* two tabs never share a place */
  char old[4]; snprintf(old, sizeof old, "%s", store_get(o->k, o->d));
  for (int i = 1; i < 8; i += 2) if (strcmp(menuS[i].k, o->k) && !strcmp(store_get(menuS[i].k, menuS[i].d), v)) store_set(menuS[i].k, old);
}
static void build(void) {
'''

rep(S, "static Setting lookAcc, lookB[4],", "static Setting menuS[8];\nstatic Setting lookAcc, lookB[4],")
rep(S, "static void build(void) {\n", ROWS)
rep(S, "  Cat c[NCAT] = {\n", '  nav_rows();\n  Cat c[NCAT] = {\n    { "General", "Menus", "set_look", "Show, hide and reorder the tabs", NULL, menuS, 8, 0 },\n')
rep(S, "static void set_val(Setting *o, const char *v, int dir) {\n",
    'static void set_val(Setting *o, const char *v, int dir) {\n  if (!strncmp(o->k, "nav", 3)) { if (!strncmp(o->k, "navPos_", 7)) nav_swap(o, v); topNav.laidOut = 0; S.dirty = 1; }\n')

for p, s in files.items():
    open(p, "w", encoding="utf-8", errors="surrogateescape").write(s)
print("OK: " + ", ".join(files))
