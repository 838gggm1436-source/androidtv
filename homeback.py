import sys, shutil, glob
A='src/core/app.c'; B='src/screens/settings.c'
if sys.argv[1:]==['undo']:
    for f in (A,B): shutil.copy(f+'.bak-home',f)
    sys.exit(print('UNDONE'))
E={A:[
('static int navVis(int i) { return i == NAV_SET || i == NAV_IPTV || i == NAV_LIB; }',
 'static int navVis(int i) { return i == NAV_SEARCH || i == NAV_SET || i == NAV_HOME || i == NAV_IPTV || i == NAV_LIB; }'),
('float wI = text_width(chipLabel(NAV_IPTV), 32, 700, 0) + 80, wF = text_width(chipLabel(NAV_LIB), 32, 700, 0) + 80, x = SB_W / 2 - (wI + wF) / 2;',
 'float w[4], tot = 0; for (int i = 0; i < 4; i++) { int ci = NAV_DISC + i; if (!navVis(ci)) { w[i] = 0; continue; } int f = chipFocused(ci) || chipCur(ci); w[i] = text_width(chipLabel(ci), 32, f ? 700 : 400, 0) + 80; tot += w[i] + 18; } float x = SB_W / 2 - (tot - 18) / 2;'),
('for (int i = NAV_DISC; i < NAV_LIB; i++) { topNav.chipX[i] = x; topNav.chipW[i] = 0; }',
 'for (int i = 0; i < 4; i++) { int ci = app_rtl() ? NAV_DISC + 3 - i : NAV_DISC + i; topNav.chipX[ci] = x; topNav.chipW[ci] = w[ci - NAV_DISC]; if (w[ci - NAV_DISC] > 0) x += w[ci - NAV_DISC] + 18; }'),
('if (app_rtl()) { topNav.chipX[NAV_IPTV] = x; topNav.chipW[NAV_IPTV] = wI; topNav.chipX[NAV_LIB] = x + wI; topNav.chipW[NAV_LIB] = wF; }',
 '/* (the tabs are placed above) */'),
('else { topNav.chipX[NAV_LIB] = x; topNav.chipW[NAV_LIB] = wF; topNav.chipX[NAV_IPTV] = x + wF; topNav.chipW[NAV_IPTV] = wI; }', ''),
('topNav.chipX[NAV_SET] = px; topNav.chipW[NAV_SET] = pw;',
 'topNav.chipX[NAV_SET] = app_rtl() ? px + pw / 2 : px; topNav.chipW[NAV_SET] = pw / 2;'),
('topNav.chipX[NAV_SEARCH] = px; topNav.chipW[NAV_SEARCH] = 0; }',
 'topNav.chipX[NAV_SEARCH] = app_rtl() ? px : px + pw / 2; topNav.chipW[NAV_SEARCH] = pw / 2; }'),
('if (i != NAV_IPTV && i != NAV_LIB) continue; /* (the other tabs are hidden in this fork) */',
 'if (!navVis(i)) continue; /* (Discover stays hidden) */'),
('int a = app_rtl() ? NAV_IPTV : NAV_LIB, b = app_rtl() ? NAV_LIB : NAV_IPTV;',
 'int a = app_rtl() ? NAV_IPTV : NAV_HOME, b = app_rtl() ? NAV_HOME : NAV_IPTV;'),
('corner_draw(NAV_SET, "nav_set", RGB(0xef, 0x3b, 0x3b), 0);',
 '{ float hx = corner_pill_x() + corner_pill_w() / 2; gfx_rrect(hx - 0.75f, 50 - 14, 1.5f, 28, 0.75f, WHITE_A(56)); } corner_draw(NAV_SEARCH, "nav_search", RGB(0x2f, 0xd6, 0x6b), 0); corner_draw(NAV_SET, "nav_set", RGB(0xef, 0x3b, 0x3b), 0);'),
('if (k == K_RED && SCR != SCR_LOGIN) {', 'if ((k == K_RED || k == K_GREEN) && SCR != SCR_LOGIN) {'),
('int t = NAV_SET; sound_play(SND_TAB);', 'int t = k == K_RED ? NAV_SET : NAV_SEARCH; sound_play(SND_TAB);'),
('navf.y = 50; topNav.idx = ci >= 0 ? ci : NAV_IPTV;', 'navf.y = 50; topNav.idx = ci >= 0 ? ci : NAV_HOME;'),
],B:[
('playS, 6, 0 }, /* (the counts: play_layout) */',
 'playS, 6, 0 }, /* (the counts: play_layout) */\n    { "General", home_rows_only() ? "Arrange rows" : "Home Studio", "pf_edit", "", "hdemo", NULL, 0, 0, 2 }, /* (the tab itself opens it, on Home) */'),
]}
S={}
for f,l in E.items():
    S[f]=open(f,encoding='utf-8').read()
    for o,n in l:
        if S[f].count(o)!=1: sys.exit('STOP in %s: %s'%(f,o[:70]))
for f,l in E.items():
    shutil.copy(f,f+'.bak-home'); s=S[f]
    for o,n in l: s=s.replace(o,n)
    open(f,'w',encoding='utf-8').write(s)
if not glob.glob('assets/**/*nav_search*',recursive=True): print('WARNING: no nav_search icon found in assets')
print('OK')
