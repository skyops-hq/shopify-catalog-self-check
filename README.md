# Shopify catalog self-check

You know your catalog has gaps. Somewhere in there are products with no photo, two products with the same title, a description someone never finished. You just don't have a free afternoon to scroll through every row of the export.

This free skill does that scroll for you. Point it at your Shopify product CSV and it tells you, in a short summary, which of five basics are missing, how many products are affected, which handles to look at first, and a one-line fix tip for each. You then decide what to change. It never touches your store.

Made by SkyOps. Free, MIT license. No account, no sign-up.

## What it checks

- Empty title (blank or a placeholder such as "N/A" or "TBD")
- Duplicate titles
- Empty description
- Products with no image
- Images with no alt text

Products are counted by Handle, not by CSV row. A blank SEO title is not flagged, because Shopify leaves it blank normally.

## Try it on your own products

### Claude Code

1. Copy this folder (`shopify-catalog-self-check`) into your skills folder: `~/.claude/skills/` for all projects, or `.claude/skills/` inside one project.
2. Export your products from Shopify admin: Products > Export > All products > CSV.
3. In Claude Code, ask: "Run the Shopify catalog self-check on ~/Downloads/products_export.csv".

### ChatGPT

1. Create a custom GPT and paste the text from `CHATGPT_INSTRUCTIONS.md` (below the line) into its Instructions field.
2. Share a small sample of your export. Handle, Title, Body (HTML), Image Src and Image Alt Text are enough; leave out customer and cost data.

ChatGPT cannot run the script on a private file, and anything you paste is processed by ChatGPT. For a full check that stays on your machine, use Claude Code or the script.

### Run the script directly

    python3 -I scripts/check_catalog.py products_export.csv

Needs Python 3.8 or newer and the standard library only. Add `--json` for full handle lists (it also includes a `not_included` list and `upgrade_url`), `--examples N` to change how many examples are shown, or `--no-upsell` to hide the list of checks not included.

## What the free check does not cover

The checks below are part of the paid SkyOps Professional Review. The free check does not run them, so its results say nothing about them:

- Empty SEO title and SEO description fields
- Length checks on SEO title, SEO description and image alt text
- Stray whitespace, all-capital titles and replacement characters in text
- Cells that begin with a character a spreadsheet can treat as a formula
- Evidence appendix: row and column references for each finding
- Method and limits note: what was checked and what was not

The script prints this list after its results; add `--no-upsell` to hide it. Prices and details: https://skyops-awt.pages.dev/pricing?utm_source=free-skill&utm_medium=readme

## Privacy

Runs locally. No network access. Nothing is stored or sent.

## Want a deeper look?

This check covers the basics. If you would like a review of your whole catalog with row-and-field evidence, SkyOps does that: https://skyops-awt.pages.dev/

## License

MIT. See `LICENSE`.
