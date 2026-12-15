/* The theme: one background for the whole app, the weight of its surfaces, the vividness of its colours, and the
   glass. Read from the store (Settings > Appearance), applied by gfx to every shape it draws, so a change shows on
   every page, sheet and card at once and nothing of the app's own layout moves. */
#include "core/theme.h"
#include "core/store.h"
#include "ui/palette.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>

/* the backgrounds: the hue and how much of it the dark surfaces take (the default, "oled", is the app as it was:
   near black with a breath of violet). A surface keeps its own depth; only the hue and the strength change here. */
typedef struct { const char *key; float h, s; } ThBg;
static const ThBg BG[] = {
  { "oled", 258.0f, 0.24f },     /* near black, a breath of violet (the app's own) */
  { "charcoal", 220.0f, 0.10f }, /* a flat, cool grey: the least colour */
  { "navy", 221.0f, 0.62f },     /* deep blue, as a cinema at night */
  { "plum", 276.0f, 0.50f },     /* deep plum */
  { "warm", 26.0f, 0.45f },      /* warm brown-black, as paper lit by a lamp */
};
#define NBG ((int)(sizeof BG / sizeof BG[0]))

static int bgIx, liqOn = 1;
static float bright = 1, sat = 1, glassA = 1, liqK = 1;
static int plainAsIs = 1;         /* every value at its default: colours go through untouched (the app as it was) */
static unsigned seenSerial;       /* the store's serial when the theme was last read */

/* the colours asked for again and again (a page draws hundreds of pieces in the same few shades): worked out once
   each, kept until the theme changes */
#define TH_CACHE 512
static uint32_t thKey[TH_CACHE], thVal[TH_CACHE]; static unsigned thGen[TH_CACHE], gen = 1;

static float clampf_(float v, float lo, float hi) { return v < lo ? lo : v > hi ? hi : v; }
static float num(const char *k, const char *d, float def) { const char *v = store_get(k, d); if (!v || !*v) return def; float f = (float)atof(v); return f > 0 ? f : def; }

void theme_reload(void) {
  const char *b = store_get("themeBg", "oled");
  bgIx = 0; for (int i = 0; i < NBG; i++) if (!strcmp(b, BG[i].key)) bgIx = i;
  /* the sliders: 100% is the app as it is; each is widened a little so a step reads from across a room */
  bright = 1 + (num("themeBright", "100", 100) - 100) / 100 * 1.6f;
  sat = clampf_(num("themeSat", "100", 100) / 100, 0.4f, 1.6f);
  glassA = clampf_(num("themeGlass", "100", 100) / 100, 0.4f, 1.5f);
  liqOn = strcmp(store_get("themeLiquid", "true"), "false") != 0;
  int k = atoi(store_get("themeLiquidK", "1"));
  liqK = k <= 0 ? 0.6f : k >= 2 ? 1.45f : 1.0f;
  plainAsIs = bgIx == 0 && bright > 0.999f && bright < 1.001f && sat > 0.999f && sat < 1.001f;
  gen++;                             /* (the colours kept are worked out again: the theme may be another) */
  seenSerial = store_serial();
}
void theme_sync(void) { if (store_serial() != seenSerial) theme_reload(); }

int theme_liquid(void) { return liqOn; }
float theme_liquid_k(void) { return liqK; }
float theme_glass_a(void) { return glassA; }

/* A colour, themed. Dark near-neutral ones are the app's paper: the page, the panels, the cards, the bars, the
   sheets, the shading over a picture. They take the background's hue, their own depth and the brightness asked for
   (so a card still sits above the page). Colours proper (the accent, a chip, a mark, a badge) keep their hue and
   take the vividness asked for. Pure black (the shading over a film) and whites (glass sheens, plates behind words)
   are left alone: the film's blacks stay black, and nothing that must read turns grey. */
static uint32_t th_make(uint32_t rgb) {
  int r = (int)((rgb >> 16) & 255), g = (int)((rgb >> 8) & 255), b = (int)(rgb & 255);
  int mx = r > g ? (r > b ? r : b) : (g > b ? g : b), mn = r < g ? (r < b ? r : b) : (g < b ? g : b);
  if (mx <= 10) return rgb;        /* black: the film's shading, a hole */
  if (mn >= 190) return rgb;       /* white and near white: sheens, plates behind words */
  int spread = mx - mn;            /* how much colour a colour has, measured on its channels: HSL's saturation misleads near black */
  float h, s, l; rgb2hsl((float)r, (float)g, (float)b, &h, &s, &l);
  uint32_t o;
  if (spread <= 34 && l <= 0.42f) { /* a dark surface: the background's hue, its own depth */
    float S = BG[bgIx].s * sat, L = l * bright;
    o = hsl2rgb(BG[bgIx].h, S > 1 ? 1 : S, L > 0.5f ? 0.5f : L);
  } else if (spread > 34) {         /* a colour proper: its own hue, more or less vivid */
    float S = s * sat;
    o = hsl2rgb(h, S > 1 ? 1 : S, l < 0.04f ? 0.04f : l);
  } else return rgb;
  return o & 0x00ffffffu;
}
uint32_t theme_shape(uint32_t c) {
  if (plainAsIs) return c;
  uint32_t rgb = c & 0x00ffffffu, a = c & 0xff000000u;
  unsigned i = ((rgb * 2654435761u) >> 21) & (TH_CACHE - 1);
  if (thGen[i] == gen && thKey[i] == rgb) return a | thVal[i];
  uint32_t o = th_make(rgb);
  thGen[i] = gen; thKey[i] = rgb; thVal[i] = o;
  return a | o;
}
