import sys, shutil
T='src/screens/iptvtab.c'; S='src/screens/iptv.c'; H='src/core/iptv.h'; P='src/platform/androidtv/iptv_atv.c'
if sys.argv[1:]==['undo']:
    for f in (T,S,H,P): shutil.copy(f+'.bak-vod',f)
    sys.exit(print('UNDONE'))
E={T:[
('#define NTYPE 1','#define NTYPE 3'),
('#define MAXC 520','#define MAXKEEP 3000                 /* titles kept of one catalog (the rest: Search) */\n#define PAGEN 100                     /* a page of a film or series catalog */\n#define MAXC 520'),
('#define TOP_Y 118.0f','#define TOP_Y 108.0f'),('#define BTN_H 72.0f','#define BTN_H 56.0f'),
('#define CHIP_Y 128.0f','#define CHIP_Y 176.0f'),('#define GRID_TOP 222.0f','#define GRID_TOP 262.0f'),
('static const char *TY[NTYPE] = { "tv" };','static const char *TY[NTYPE] = { "tv", "movie", "series" };'),
('static const char *TY_LB[NTYPE] = { "Live TV" };','static const char *TY_LB[NTYPE] = { "Live TV", "Movies", "Series" };'),
('static const Geo GEO[NTYPE] = { { 6, 288, 176, 312, 232 } };','static const Geo GEO[NTYPE] = { { 6, 288, 176, 312, 232 }, { 7, 232, 348, 256, 428 }, { 7, 232, 348, 256, 428 } };'),
('unsigned gen; int loading, failed;','unsigned gen; int loading, failed, paging, more, skipAt; int cnt[6]; double cntAt, pageAt;'),
('itemlist_clear(&Z.items); Z.items = *l; free(l); Z.have = 1; Z.loading = 0; Z.failed = Z.items.total < 0;',
 'itemlist_clear(&Z.items); Z.items = *l; free(l); Z.have = 1; Z.loading = 0; Z.failed = Z.items.total < 0;\n  Z.paging = 0; Z.skipAt = Z.items.n; Z.more = !Z.sMode && ncat() && Z.defs[Z.type][Z.sel[Z.type]].skip && Z.items.n >= PAGEN;'),
('static void request(void) {', r'''static int type_ready(void) { return Z.type == 0 || Z.cnt[Z.type] >= 0; }   /* a film or series list is on the device (downloaded once, the first time) */
static void on_page(ItemList *l, int more, void *ud) {   /* a further page: added at the end */
  if ((unsigned)(uintptr_t)ud != Z.gen) { if (l) itemlist_free(l); return; }
  Z.paging = 0; if (!l) { Z.pageAt = app_now() + 4; return; }
  int got = l->n;
  if (got > 0) { Item *a = realloc(Z.items.items, sizeof(Item) * (size_t)(Z.items.n + got));
    if (a) { memcpy(a + Z.items.n, l->items, sizeof(Item) * (size_t)got); Z.items.items = a; Z.items.n += got; Z.skipAt += l->total > got ? l->total : got; } else got = 0; }
  itemlist_free(l); if (!got || more == 0 || Z.items.n >= MAXKEEP) Z.more = 0; refilter();
}
static void page_more(void) {
  if (!ncat() || Z.sMode || Z.paging || !Z.more || Z.items.n >= MAXKEEP) return;
  const CatalogDef *d = &Z.defs[Z.type][Z.sel[Z.type]]; Z.paging = 1; sb_catalog_page(d, Z.skipAt, on_page, (void *)(uintptr_t)Z.gen); }
static void request(void) {'''),
('if (!ncat()) { Z.loading = 0; return; }','Z.paging = Z.more = Z.skipAt = 0; if (!ncat() || !type_ready()) { Z.loading = 0; return; }'),
('sb_catalog_url(d->url, d->type, MAXTITLES, on_catalog,','sb_catalog_url(d->url, d->type, d->skip ? PAGEN : MAXTITLES, on_catalog,'),
('snprintf(out, cap, "%.*s/catalog/tv/xt_search/search=%s.json%s", (int)(c - u), u, enc, tail); return 1; }',
 '{ static const char *const SP[3] = { "xt_", "xtm_", "xts_" }; snprintf(out, cap, "%.*s/catalog/%s/%ssearch/search=%s.json%s", (int)(c - u), u, TY[Z.type], SP[Z.type], enc, tail); } return 1; }'),
('if (!Z.q[0] || !search_url(url, sizeof url, Z.q)) {','if (!Z.q[0] || !type_ready() || !search_url(url, sizeof url, Z.q)) {'),
('sb_catalog_url(url, "tv", MAXTITLES, on_catalog,','sb_catalog_url(url, TY[Z.type], MAXTITLES, on_catalog,'),
('void iptvtab_from_bar(void) { Z.zone = ncat() > 1 ? 1 : 2;','void iptvtab_from_bar(void) { Z.zone = 0;'),
('if (first) { Z.type = 0; for (int t = 0; t < NTYPE; t++) if (Z.nd[t]) { Z.type = t; break; } Z.zone = ncat() > 1 ? 1 : 2;',
 'if (first) { for (int i = 0; i < 6; i++) Z.cnt[i] = -1; { int c[6]; if (iptv_configured() && iptv_plat_counts(c)) for (int i = 0; i < 6; i++) Z.cnt[i] = c[i]; } Z.type = 0; for (int t = 0; t < NTYPE; t++) if (Z.nd[t]) { Z.type = t; break; } Z.zone = 0;'),
('else if (k == K_UP) { topnav_focus(); return 1; }\n    else if (k == K_BACK) { if (Z.q[0])','else if (k == K_UP) { Z.zone = 0; sound_play(SND_FILTER); }\n    else if (k == K_BACK) { if (Z.q[0])'),
('else if (k == K_UP) { topnav_focus(); return 1; }\n    else if (k == K_DOWN || k == K_OK) { if (Z.pendCat >= 0)','else if (k == K_UP) { Z.zone = 0; sound_play(SND_FILTER); }\n    else if (k == K_DOWN || k == K_OK) { if (Z.pendCat >= 0)'),
('  if (Z.sPend && app_now() >= Z.sAt) search_go();','''  if (Z.sPend && app_now() >= Z.sAt) search_go();
  if (iptv_configured() && app_now() - Z.cntAt > 1.0) { int c[6]; Z.cntAt = app_now(); if (iptv_plat_counts(c)) { int was = type_ready(); for (int i = 0; i < 6; i++) Z.cnt[i] = c[i]; if (!was && type_ready() && Z.type) request(); } }
  if (Z.more && !Z.paging && app_now() >= Z.pageAt && Z.have && !Z.sMode && !Z.q[0] && Z.nv && Z.idx >= Z.nv - 3 * geo()->cols) page_more();'''),
('gfx_rect(0, 0, SB_W, SB_H, RGBA(12, 11, 17, 235));',r'''gfx_rect(0, 0, SB_W, SB_H, RGBA(12, 11, 17, 235));
  { float lx = 0; for (int i = 0; i < NTYPE; i++) { float w = text_width(T(TY_LB[i]), 28, 600, 0) + 64, bx = rtl ? SB_W - 48 - lx - w : 48 + lx; lx += w + 12;
      int f = Z.zone == 0 && !topNav.active && Z.bi == i, cur = Z.type == i; hit_add(bx, TOP_Y, w, BTN_H, btn_focus, btn_act, i, 0);
      float nx = f ? nudge_x(&Z.nudge) : 0, ny = f ? nudge_y(&Z.nudge) : 0;
      gfx_rrect(bx + nx, TOP_Y + ny, w, BTN_H, BTN_H / 2, f ? WHITE_A(255) : cur ? WHITE_A(41) : WHITE_A(18));
      text_draw(T(TY_LB[i]), bx + w / 2 + nx, TOP_Y + BTN_H / 2 - text_line_height(28) / 2.0f + ny, 28, 600, f ? RGB(0x15, 0x13, 0x1c) : WHITE_A(cur ? 255 : 217), 0, w - 24, ALIGN_CENTER); } }'''),
('else if (Z.loading) text_draw(T("Loading\\xe2\\x80\\xa6"), hx, GRID_TOP + 60, 30, 500, WHITE_A(191), 0, SB_W - 96, al);',
 r'''else if (!type_ready()) { char m[96]; int nn = Z.cnt[Z.type + 3]; if (nn > 0) snprintf(m, sizeof m, "%s  %d", T("Downloading your list\xe2\x80\xa6"), nn); else snprintf(m, sizeof m, "%s", T("Downloading your list\xe2\x80\xa6"));
    text_draw(m, hx, GRID_TOP + 60, 30, 500, WHITE_A(191), 0, SB_W - 96, al);
    text_draw(T("This happens once: the lists stay on this TV."), hx, GRID_TOP + 60 + text_line_height(30) + 10, 26, 400, WHITE_A(150), 0, SB_W - 96, al); }
  else if (Z.loading) text_draw(T("Loading\xe2\x80\xa6"), hx, GRID_TOP + 60, 30, 500, WHITE_A(191), 0, SB_W - 96, al);'''),
],S:[
('R_NLIVE, R_NMOVIE, R_NSERIES, R_LIST,','R_NLIVE, R_NMOVIE, R_NSERIES, R_UPDATE, R_LIST,'),
('if (r == R_NMOVIE || r == R_NSERIES) return 0; /* (films and series are not offered in this fork) */','if (r == R_NMOVIE || r == R_NSERIES) return iptv_configured();'),
('if (r == R_FORGET || r == R_NLIVE) return iptv_configured();','if (r == R_FORGET || r == R_NLIVE || r == R_UPDATE) return iptv_configured();'),
('case R_FORGET: return T("Remove the IPTV account"); }','case R_UPDATE: return T("Update the lists now"); case R_FORGET: return T("Remove the IPTV account"); }'),
('case R_FORGET: iptv_forget(); load_drafts(); toast(T("IPTV account removed"), 2000, NULL); break;','case R_UPDATE: iptv_plat_update(); toast(T("Updating the lists in the background"), 2400, NULL); break;\n    case R_FORGET: iptv_forget(); load_drafts(); toast(T("IPTV account removed"), 2000, NULL); break;'),
('int actionRow = r == R_CONNECT || r == R_LOAD || r == R_FILE || r == R_FORGET;','int actionRow = r == R_CONNECT || r == R_LOAD || r == R_FILE || r == R_FORGET || r == R_UPDATE;'),
('__attribute__((weak)) int iptv_plat_counts(int out[6]) { (void)out; return 0; }','__attribute__((weak)) int iptv_plat_counts(int out[6]) { (void)out; return 0; }\n__attribute__((weak)) void iptv_plat_update(void) { }'),
],H:[
('int   iptv_plat_counts(int out[6]);','void  iptv_plat_update(void);                        /* the lists downloaded again now (in the background) */\nint   iptv_plat_counts(int out[6]);'),
],P:[]}
St={}
for f,l in E.items():
    St[f]=open(f,encoding='utf-8').read()
    for o,n in l:
        if St[f].count(o)!=1: sys.exit('STOP in %s: %s'%(f,o[:80]))
for f,l in E.items():
    shutil.copy(f,f+'.bak-vod'); s=St[f]
    for o,n in l: s=s.replace(o,n)
    if f==P: s=s.rstrip('\n')+'\nvoid iptv_plat_update(void) { JNIEnv *e = atv_env(); jmethodID m = atv_method(e, VP, "iptvUpdate", "()V"); if (m) { (*e)->CallStaticVoidMethod(e, atv_class(e, VP), m); atv_check(e); } }\n'
    open(f,'w',encoding='utf-8').write(s)
print('OK')
