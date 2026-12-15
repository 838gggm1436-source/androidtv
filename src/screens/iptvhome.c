/* Home catalogs: every films and series catalog of the IPTV account; OK turns one on or off for Home (up to IPTV_HOME_MAX). */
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
