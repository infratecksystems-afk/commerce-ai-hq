# Store review, 2026-12-13 (shopper walk-through)

Reviewed the live Kindwater store (theme `gid://shopify/OnlineStoreTheme/191926403226`) with `theme_screenshot` at phone (390 px) and desktop (1440 px): home, product page, cart, Guides list, one guide article, footer.

## Found and fixed

| # | Problem a shopper sees | Fix | Status |
|---|---|---|---|
| 1 | All 9 guide articles had no image, so the theme showed a placeholder T-shirt drawing on every guide and on the Guides list | Each article got a real supplier photo with alt text (`articleUpdate`) | live, verified by screenshot |
| 2 | Contact, Shipping and Returns pages had no SEO title tag | `global.title_tag` set on all three pages | live (store data) |
| 3 | Home hero showed a ceiling rain shower, which the inline filter cannot fit | `kw-hero` gains a `layout` setting (`overlay` or `split`) and a `caption`; home uses `split` with the supplier photo of the filter fitted between arm and head | published 00:28 UTC |
| 4 | Footer had no shipping, returns or contact links | Footer menu block (`footer` menu, heading "Help") added | published |
| 5 | Social icons pointed at generic facebook.com / instagram.com etc. | URLs cleared until real accounts exist | published |

Guide SEO title tags: all 9 articles already had `global.title_tag` (earlier note that 4 lacked them is out of date).

## Not changed here
- Prices (temporary market match owned by another thread).
- Abandoned-checkout email language: not readable through the API; still the owner's admin step.
- Product photos: still the 2 clean supplier photos; the others carry Amazon logos or health claims.

## Marketing pass (CRO + SEO skills), 2026-12-13 00:35 UTC

- Product page already passes the phone first-screen check (photo, title, price, set picker, Add to cart); sticky add-to-cart is on.
- Structured data already present: Product (product-information), Article (main-blog-post), Organization with return policy (header).
- Fixes (theme commit aabcdad6, published 2026-12-13 00:31 UTC after owner tap):
  - Home hero note shows the live starting price ("From $29.99 · Free US shipping · 30-day returns") via a new `price_product` setting (reads the product price, so it follows any price change).
  - Product card links "View" -> "Shop the filter" / "Shop refills".
  - Every guide article ends with a product block ("Ready to filter your shower?"), so organic readers get a buy path.
- Deliberately not added: star ratings, review counts, "bestseller" or scarcity badges (no real data).

## UX ideas round, 2026-12-13 00:40 UTC

- Home: products section moved directly under the hero/promise bar (was after steps and "why filter"). Theme commit 7ffd8466, published 00:38 UTC (owner tap).
- Product page: "Not sure it will fit? Send us a photo" note (text block `text_kw_fit`) under the shipping/returns line.
- Cart (drawer and page): `snippets/kw-cart-refill.liquid`, rendered at the top of `cart-summary`, offers one refill cartridge when the cart has the shower filter and no refill (plain form post to /cart/add, returns to /cart). Not visually verified: theme_screenshot cannot fill a cart.
- Theme commits 3d99abc3, cbc298dd, 68ec81f9 published 2026-12-13 00:41 UTC (owner tap).
- Landing page `/pages/start` (page 168754741402, template `page.start.json`) for video/social traffic: hero copy matches pro video hooks ("Don't replace your shower head."), products second. Bio link with UTM: `/pages/start?utm_source=tiktok&utm_medium=social` (shared with the video thread via coordinator).
- Next ideas not built: fold "What's in the box" and Starter set card into product cards for a shorter phone home page; real install photos/clip once the sample arrives.

## Photo editing pass, 2026-12-13 00:45 UTC

- Supplier photos edited in code (PIL, script copied to project files `commerce-ai-hq/photos/edited/edit.py`): white background flood-filled to the brand sand colour #EDE4D6 (white refill cartridge masked and kept white), plus a close-up crop of the cartridge layers. No AI-drawn product; the product pixels are the supplier's.
- Uploaded via stagedUploadsCreate; Shower filter media now: cut-open on sand, fitted on sand, cartridge close-up. Refill: cut-open on sand, close-up. Old white versions detached from the products (kept in Files; the home hero still uses the white fitted photo inside its white card).
- Alt text says "supplier photo, background recolored" / "crop of supplier photo".
