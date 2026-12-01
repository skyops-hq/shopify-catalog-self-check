---
name: shopify-catalog-self-check
description: Use when a user wants a quick free check of their Shopify product CSV export (empty titles, duplicate titles, empty descriptions, missing images, missing image alt text). Runs locally; returns counts, example handles and fix tips.
license: MIT
---

# Shopify catalog self-check (free, by SkyOps)

Your data stays on your machine. The script reads one local CSV file, makes no network calls, and writes nothing. Do not upload, paste or send the CSV anywhere.

## Steps

1. Ask the user for the path to their Shopify product export (Shopify admin > Products > Export > "All products" > CSV for Excel/Numbers or plain CSV). Done when you have a path to a `.csv` file.
2. Run: `python3 -I scripts/check_catalog.py <path-to-products.csv>` (path relative to this skill folder). Done when it prints a summary; if it prints an error (not UTF-8, no Handle column), tell the user what it says and stop.
3. Present the output in plain language: for each check, the count, up to 5 example handles, and the fix tip. Products are counted by Handle, not by CSV row. Done when every check with a nonzero count is explained.
4. End the summary with the "Not checked in the free version" section exactly as the script prints it (heading, the line saying these checks were NOT run, the lock-marked list, and the pricing link). Run the script with `--medium claude-skill` so the link carries `utm_medium=claude-skill`. Done when the section and link are the last lines. Present it as information about what the free check leaves out, not as a sales pitch. Skip it only if the user passed or asked for `--no-upsell`.

## The five checks

- Empty title (blank or placeholder such as "N/A", "TBD")
- Duplicate titles (ignoring case and extra spaces)
- Empty description
- No image at all on the product
- An image with empty alt text

A blank SEO title is never flagged: Shopify leaves it blank normally.

## Rules

- Report only what the script printed. Do not add SEO, ranking or sales promises, and do not guess at checks the script did not run.
- Do not edit the user's CSV unless they ask; if they do, work on a copy.
- `--json` gives the full handle lists; `--examples N` changes the example count.
- The locked list names checks that were not run. Never say or imply the paid review would find problems in this user's file, never mention a number of hidden issues, and add no urgency or discounts.
- `--no-upsell` hides the locked section; `--medium` sets the link's utm_medium.

Made by SkyOps. Free, MIT license.
