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

## Conversion lab (growth directive part 5), 2026-12-13 01:10 UTC

Product page against the directive's nine questions (phone, screenshots in project files `store-preview/cro-2026-12-13/`):

| Question | On the page? | Where |
|---|---|---|
| What it is | yes | title, first description line, photos |
| What it does (verified) | yes | "Inside the cartridge": vitamin C reacts with chlorine (USDA Forest Service); no removal percentages |
| Why buy it | yes | keep your own shower head, refills, free shipping |
| Does it fit | yes, but no dimensions | "Will it fit?" + photo fit-check note; length/thread size unknown until the sample |
| How it installs | yes | 3 steps + install guide |
| What's included | yes | "What's in the box" (supplier listing; verify on sample) |
| Cost | yes | price; **now also the Starter set price in the pick note** (Baymard: show price differences on options) |
| When it arrives | **improved** | was "10 to 20 days"; now a date range ("most orders arrive between Dec 23 and Jan 2"), computed from today |
| Returns | yes | 30-day returns under the button |

Fixes in theme commit 77b9a3d6 + FAQ commit d7ae8cef (published 2026-12-13 01:13 UTC, owner tap): delivery date range, Starter set price,
keyboard focus outlines switched from sage (3.1:1 on the page background, below 3:1 on sand) to the text colour (13:1).

Accessibility spot checks (WCAG 2.2 AA): body text 13.2:1; muted text 8.2:1; hero secondary text at 70% opacity on sand 4.97:1
(passes 4.5:1); step numbers in sage 3.1:1 are 64 px (large text, 3:1 ok); one h1 per page; email field has a label.

Not done, and why:
- **PageSpeed Insights / Lighthouse: blocked.** The keyless PSI API returned "Queries per day quota exceeded" (shared
  quota), and the store host wnejeq-hg.myshopify.com is refused by this cloud environment's network, so a local
  Lighthouse run can't reach it. Unblock: owner adds the store host to the environment allowlist, or a PSI API key in
  the environment. Static check instead: hero image eager + fetchpriority high, gallery and cards lazy-loaded, no
  popups, the only extra script is the cart refill form (plain HTML, no JS).
- **Tablet view:** the screenshot tool only renders 390 px and 1440 px. Needs the allowlist above for Playwright at 768 px.
- **Checkout:** not exercised (placing an order is a commercial action; store host blocked).
- Material design changes are committed on the live theme without publishing (visitors see nothing until the owner's
  tap), which keeps them as reviewable as a separate unpublished theme, without duplicating the theme.
- FAQ update from the strategy thread's customer-language brief (theme commit after 77b9a3d6, same grouped publish): new questions on leaks, coloured first water and chloramine (we make no chloramine claim); handheld answer now mentions the added length; removed "the maker lists the filter as a universal fit" (breaks the no-universal-fit rule). Applied on home, product and /pages/start.

## SEO theme fixes from the SEO audit (project files marketing/SEO_AUDIT.md), 2026-12-13 01:20 UTC

- Product JSON-LD: theme default replaced by `snippets/kw-product-jsonld.liquid`: per-variant Offers with
  OfferShippingDetails (free, US, transit 10-20 days; handling/transit split left out until confirmed) and a
  BreadcrumbList. Rendered JSON checked with python-liquid and mock data (valid JSON); not yet checked in Google's
  Rich Results Test (store host blocked from this environment).
- Article pages: BreadcrumbList added (Home > Guides > article).
- Organization JSON-LD url now `{{ shop.url }}` (was the current page URL).
- og:image now https.
- /pages/start: `seo.hidden = 1` (noindex + out of sitemap), live immediately (store data).
- Not done: logo (none uploaded yet; Organization markup already outputs it once `settings.logo` is set);
  per-offer return policy (Organization-level MerchantReturnPolicy already present; refill return terms to confirm);
  FAQ markup deliberately not added.

## Laptop pass via the owner's Chrome, 2026-12-13 ~19:50 UTC (2:50 PM ET)

**Abandoned-checkout email (directive section 10): done, verified in the editor.** Shopify Messaging automation
"Récupérer le paiement abandonné" (flow 47762407578; the automation name is admin-only). Message now:
subject "Your Kindwater order isn't finished yet", preview "Your cart is saved. Free US shipping and 30-day returns.",
heading "Still thinking it over?", body and button "Finish my order" from docs/marketing/LIFECYCLE_EMAILS.md,
footer "Don't want these emails? Unsubscribe". No French text left in the message. Editing put it in Draft; set back
to **Active** (status shown Active on the automation page). No discount, no urgency. Not yet test-sent.
Footer shows the store address from Shopify settings (legal requirement for marketing email).

**PageSpeed Insights (pagespeed.web.dev, mobile, run in the owner's Chrome), 2026-12-13 14:48 ET:**

| Page | Performance | Accessibility | Best practices | SEO | LCP | CLS | TBT |
|---|---|---|---|---|---|---|---|
| Home | 98 | 96 | 96 | 92 | 2.3 s | 0.004 | 0 ms |
| Product /products/shower-filter | 99 | 82 | 96 | 100 | 1.9 s | 0 | 0 ms |

No field data (not enough traffic). Failing audits and what we did (theme commit e7aabd93, awaiting the owner's
publish tap together with 603294a6):
- Footer small print contrast (#1F2A26 at 60% on #F6F1E9, about 4.2:1): raised to 85% opacity (about 8:1).
- Sticky add-to-cart button had no accessible name on mobile (icon only): `aria-label="Add to cart"`.
- Home page had no meta description (shop description empty): theme fallback description on the index template.
- Not fixed (Horizon core, low impact): gallery dot buttons use aria-selected without role="tab" and are under
  24 px targets; heading order on the product page; render-blocking CSS and image-delivery hints.

**Tablet check: done.** The Chrome window is maximized so resizing had no effect; the live pages were rendered
in same-origin frames at 820 px (home) and 768 px (product). No horizontal overflow on either; the hero switches
to the split layout, the product page keeps the gallery left and buy box right. Screenshot:
project files store-preview/cro-2026-12-13/tablet-820-home_768-product.jpg. Small point: at 768 px the product
gallery thumbnails are small (about 100 px); left as is.

Note: the owner's Chrome had a preview cookie for the old theme 191913951386, so it showed the old rain-shower hero.
The live theme is 191926403226 (role MAIN; its name still says "UX staging ... (unpublished)", which is only a label).

## Money-model store items (from strategy/COMPETITOR_MONEY_MODELS.md section 3), 2026-12-13 21:40 UTC

- Email capture: new section `kw-signup` (Shopify customer form, tags `newsletter,kw-signup`) on the home page
  before the FAQ: "Get refill reminders and install tips" (cartridge reminder, install + fit-check tips, early sale
  notice). No welcome code: ops says 10% breaks the $8/15% floor at list cost. Theme commit 6cb6a935, awaiting the
  owner's publish tap. Checked on 390 px and 1440 px.
- Two bathrooms variant (2 filters, $74.99, added by ops): variant picker checked on phone and desktop; product
  description "Which set" and box list updated (live, product text).
- Declined: "fits standard 1/2-inch arms" (thread size unverified), "refills always in stock" (drop-ship, can't
  promise). Fit-trial return promise waits for ops to confirm the refund terms (cartridge water-contact rule).
- Review app + post-delivery review request: needs an owner install and sends customer messages; held until first order.
- 21:40 UTC LIVE after owner tap: refund policy fit-trial paragraph (ops L-006; saved in admin via Chrome because the
  app lacks write_legal_policies), fit line under the buy buttons (commit 42d21b08), email signup (6cb6a935 + schema
  fix c71b8bdd). Verified on the live store (signup form present, no Liquid error, fit line, policy text).
  store/policies/refund.html updated to match ("shower head" -> "shower filter").

## Night pass as a first-time phone visitor, 2026-12-14 ~04:40 UTC

Seen live (390 px theme screenshots + cart in the owner's Chrome):
- /pages/start and home: hero shows the real fitted filter (no rain shower); footer Help menu has Shipping,
  Returns & refunds, Contact. Old open items are closed.
- Abandoned-checkout email: English and Active since 2026-12-13 (checked in the editor then).
- Product page first screen: only title + price above the fold, no line saying what it is. Gallery had no picture
  of the filter in a real shower.
- Cart (1 filter): refill offer "Add a spare cartridge? $24.99" shows and works; total right. Cart note said
  "Taxes and shipping calculated at checkout" although US shipping is free. (Shop Pay installments line showed
  "20,00 $": the browser's French locale, not a store setting.) Test cart cleared.
Done:
- LIVE (product media): AI illustration from the real product photo (filter on an arm in a tiled shower) added as
  gallery image 2, alt text says it is AI-made; real photo stays first for Google.
- Committed dba0fda9, awaiting the owner's tap: one-line explainer under the product price; cart note now
  "Free US shipping. Taxes calculated at checkout." Before/after: project files
  store-preview/cro-2026-12-13/before-night-product-mobile-top.png, after-night-product-mobile-top.png.
