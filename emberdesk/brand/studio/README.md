# Emberloop Studio logo

| File | Use |
| --- | --- |
| `emberloop-studio-on-light.png` / `-on-dark.png` | **Primary logo** (A): the second "o" is the Hot Lap mark |
| `emberloop-studio-icon-wordmark-on-*.png` | B: app icon beside the wordmark (store listings, app pages) |
| `emberloop-studio-stacked-on-*.png` | C: icon over the wordmark (splash screens, social, slide covers) |
| `*-600w.png` | the same at 600 px wide, for email signatures and docs |
| `emberloop-icon-512/180/32.png`, `favicon.ico` | icon only (profile pictures, apple-touch-icon, favicons) |
| `src/*.html` | the editable source of each lockup |

`-on-light` files have dark text for light backgrounds; `-on-dark` files have light text.
All PNGs have transparent backgrounds.

**Type:** Manrope ExtraBold (wordmark) and Bold (STUDIO, letter-spaced), SIL Open Font
Licence. **Colours:** ink `#211C18`, coal `#1D1915`, ember `#F0562A`, amber `#F6A23A`,
ash `#E9DFD2`, warm grey `#6F6358`.

Regenerate with `python3 emberdesk/brand/studio/make_studio_logos.py` (needs network for the
font, Pillow, and Edge or Chrome).
