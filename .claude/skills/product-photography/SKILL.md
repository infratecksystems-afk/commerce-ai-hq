---
name: product-photography
description: Creative direction for Kindwater product photos and video - brand visual brief, shot list, phone-shoot instructions for the real sample, AI lifestyle rules and a repeatable editing workflow. Use for any product image, store visual or demonstration footage.
---

# Commercial product photography, video and creative direction

## Purpose
Make Kindwater look like an established, trustworthy brand using real product imagery, and never show
a product, package or result that does not exist.

## Methodology
- **Truth first.** The product in every image is the real item (supplier photos we are allowed to use,
  later our own sample photos). AI may create bathroom settings or mood shots only where no product is
  drawn, or where the real product photo is composited without changing its shape, colour, size or labels.
  Never invent packaging, certifications, dimensions or "before/after" water results.
- **Brand look:** soft daylight (window or 5000-5600 K), clean light backgrounds (warm white / sand,
  matching the store palette), one accent colour, generous negative space, consistent angle per image
  slot, no clutter, no stock-photo models posing with water claims.
- **Image set per product (square 2048x2048, product filling ~80-85% of the main image, plain
  background for the main image):** 1 hero, 2 angles (side, top/thread end), 1 materials close-up,
  1 connection/thread detail, 3-step installation sequence, 1 size-in-hand or dimension image (only
  measured values), 1 what's-in-the-box flat-lay, 1 refill cartridge, 1-2 bathroom lifestyle.
- **Video:** 9:16, 1080x1920, 15-45 s; demonstration (unbox, fit, water on), install tutorial,
  refill swap. Hook in the first 2 s, captions on, no claims beyond the supplier spec.

## Approved tools
Phone camera (owner, once the sample arrives), Pillow scripts in project files `photos/edited/edit.py`
(crop, square, background, sharpen, export WebP/JPEG), Canva connector (layouts, background removal is
Pro-only), `image`, `video` and `frontend-design` skills, Shopify connector `upload_file` (draft media),
ffmpeg for video edits where installed.

## Procedure
1. Check rights: supplier image allowed for resale use? no third-party logos (e.g. marketplace marks)?
2. Phone-shoot brief for the owner (one page, plain steps): clean the item, window light from the side,
   white sheet or poster board, phone at product height, gridlines on, 2x lens, tap to focus, no flash,
   shoot every slot in the list above plus a 20-second install clip in vertical video.
3. Edit with the script: straighten, square crop, neutral white balance, consistent background, export
   2048 px JPEG (and WebP for theme sections), descriptive alt text (what is shown, no claims).
4. QA against the checklist, then upload as drafts / unpublished theme; publishing needs the owner.

## Quality checklist
- [ ] Product looks exactly like the real item; nothing added or removed.
- [ ] No text claims burned into images unless sourced; no competitor or marketplace branding.
- [ ] Square main image, sharp at 100%, file < 500 KB for theme images.
- [ ] Alt text written; AI-assisted images labelled internally as such.

## KPIs
Image slots filled per product (target 11/11), product page conversion and add-to-cart before/after
new images, Merchant Center image disapprovals (0).

## Sources
- Google Merchant Center image requirements (image_link): https://support.google.com/merchants/answer/6324350
- Shopify product photography guide: https://www.shopify.com/blog/product-photography
- FTC Health Products Compliance Guidance (visual claims count as claims): https://www.ftc.gov/business-guidance/resources/health-products-compliance-guidance

## Limitations
No sample in hand yet, so fit/thread/box-content shots cannot be made truthfully; until then use the
two clean supplier photos only. Canva credits and background removal may need the owner's paid plan.
