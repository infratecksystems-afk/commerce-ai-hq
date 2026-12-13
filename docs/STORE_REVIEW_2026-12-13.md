# Store review, 2026-12-13 (shopper walk-through)

Reviewed the live Kindwater store (theme `gid://shopify/OnlineStoreTheme/191926403226`) with `theme_screenshot` at phone (390 px) and desktop (1440 px): home, product page, cart, Guides list, one guide article, footer.

## Found and fixed

| # | Problem a shopper sees | Fix | Status |
|---|---|---|---|
| 1 | All 9 guide articles had no image, so the theme showed a placeholder T-shirt drawing on every guide and on the Guides list | Each article got a real supplier photo with alt text (`articleUpdate`) | live, verified by screenshot |
| 2 | Contact, Shipping and Returns pages had no SEO title tag | `global.title_tag` set on all three pages | live (store data) |
| 3 | Home hero showed a ceiling rain shower, which the inline filter cannot fit | `kw-hero` gains a `layout` setting (`overlay` or `split`) and a `caption`; home uses `split` with the supplier photo of the filter fitted between arm and head | committed 06da1425, waiting for owner's publish tap |
| 4 | Footer had no shipping, returns or contact links | Footer menu block (`footer` menu, heading "Help") added | committed, waiting for publish |
| 5 | Social icons pointed at generic facebook.com / instagram.com etc. | URLs cleared until real accounts exist | committed, waiting for publish |

Guide SEO title tags: all 9 articles already had `global.title_tag` (earlier note that 4 lacked them is out of date).

## Not changed here
- Prices (temporary market match owned by another thread).
- Abandoned-checkout email language: not readable through the API; still the owner's admin step.
- Product photos: still the 2 clean supplier photos; the others carry Amazon logos or health claims.
