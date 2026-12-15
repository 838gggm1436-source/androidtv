/* The app's colours in one place: the background under every page, how light its surfaces (panels, cards, bars,
   sheets) are, how vivid its colours are, and the glass (how clear it is, and whether it bends what is behind it).
   gfx applies it to the shapes it draws, so every screen, card and sheet follows without its own code changed;
   words and pictures are left exactly as they were. */
#ifndef SB_THEME_H
#define SB_THEME_H
#include <stdint.h>

void     theme_reload(void);       /* read the settings again (at the start, and after one changes) */
void     theme_sync(void);         /* per frame: read them again when one changed */
uint32_t theme_shape(uint32_t c);  /* a shape's colour, themed (backgrounds, cards, bars, accents) */
int      theme_liquid(void);       /* 1: the glass bends and lights what is behind it; 0: plain frosted glass */
float    theme_liquid_k(void);     /* its strength: about 0.6 (subtle) to 1.45 (strong) */
float    theme_glass_a(void);      /* the glass body's alpha: about 0.6 (clear) to 1.3 (solid) */

#endif
