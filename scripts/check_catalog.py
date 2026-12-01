#!/usr/bin/env python3
"""Shopify catalog self-check (free, by SkyOps). Stdlib only, no network.

Reads one Shopify product CSV export and runs five basic checks. Products
are counted by Handle, not by CSV row. A blank SEO title is NOT flagged
(Shopify leaves it blank normally).

Usage: python3 -I check_catalog.py products.csv [--json] [--examples N]
       [--no-upsell] [--medium cli|claude-skill|chatgpt]
"""
import argparse, csv, io, json, re, sys

VERSION = "skyops-self-check-1"
PLACEHOLDERS = {"n/a", "na", "tbd", "unknown", "?", "??", "todo", "null", "none"}
CHECKS = [
    ("empty_title", "Products with an empty title",
     "Add a clear title: what the product is, plus the detail a shopper searches for."),
    ("duplicate_title", "Products sharing a title with another product",
     "Make each title unique, e.g. add the variant, material or model."),
    ("empty_description", "Products with an empty description",
     "Write a short description: what it is, who it is for, size/material/care."),
    ("missing_image", "Products with no image",
     "Add at least one product photo."),
    ("missing_alt", "Products with an image that has no alt text",
     "Describe each image in a short plain sentence (what is shown)."),
]

# Checks the paid SkyOps Professional Review lists on its pricing page and that
# this free script does NOT run. Source: https://skyops-awt.pages.dev/pricing
NOT_INCLUDED = [
    "Empty SEO title and SEO description fields",
    "Length checks on SEO title, SEO description and image alt text",
    "Stray whitespace, all-capital titles and replacement characters in text",
    "Cells that begin with a character a spreadsheet can treat as a formula",
    "Evidence appendix: row and column references for each finding",
    "Method and limits note: what was checked and what was not",
]
UPGRADE_BASE = "https://skyops-awt.pages.dev/pricing"


def upgrade_url(medium="cli"):
    medium = re.sub(r"[^a-z-]", "", (medium or "cli").lower()) or "cli"
    return f"{UPGRADE_BASE}?utm_source=free-skill&utm_medium={medium}"


def lock_mark():
    enc = (getattr(sys.stdout, "encoding", None) or "").lower().replace("_", "-")
    return "\U0001F512" if enc in ("utf-8", "utf8") else "[locked]"


def norm(s):
    return " ".join(s.lower().split())


def blank(v):
    return v is None or v.strip() == "" or v.strip().lower() in PLACEHOLDERS


def analyze(data):
    if data.startswith(b"\xef\xbb\xbf"):
        data = data[3:]
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        raise SystemExit("File is not UTF-8. Re-export from Shopify (Products > Export).")
    recs = list(csv.reader(io.StringIO(text, newline="")))
    if not recs:
        raise SystemExit("The file is empty.")
    col = {h.strip(): i for i, h in enumerate(recs[0])}
    if "Handle" not in col:
        raise SystemExit("No 'Handle' column: this does not look like a Shopify product export.")
    notes = [f"Column not found, check skipped: {c}" for c in
             ("Title", "Body (HTML)", "Image Src", "Image Alt Text") if c not in col]

    def cell(r, n):
        i = col.get(n)
        return r[i] if i is not None and i < len(r) else None

    order, first, imgs, noalt = [], {}, {}, {}
    skipped = 0
    for r in recs[1:]:
        if not r or all(c == "" for c in r):
            continue
        h = (cell(r, "Handle") or "").strip()
        if not h:
            skipped += 1
            continue
        if h not in first:
            first[h] = r
            order.append(h)
        src = cell(r, "Image Src")
        if src and src.strip():
            imgs[h] = True
            if "Image Alt Text" in col and blank(cell(r, "Image Alt Text")):
                noalt[h] = True
    if skipped:
        notes.append(f"{skipped} row(s) without a Handle were ignored.")
    found = {k: [] for k, _, _ in CHECKS}
    titles = {}
    for h in order:
        r = first[h]
        if "Title" in col:
            t = cell(r, "Title")
            if blank(t):
                found["empty_title"].append(h)
            else:
                titles.setdefault(norm(t), []).append(h)
        if "Body (HTML)" in col and blank(cell(r, "Body (HTML)")):
            found["empty_description"].append(h)
        if "Image Src" in col:
            if h not in imgs:
                found["missing_image"].append(h)
            elif h in noalt:
                found["missing_alt"].append(h)
    for hs in titles.values():
        if len(hs) > 1:
            found["duplicate_title"].extend(hs)
    found["duplicate_title"].sort(key=order.index)
    return {"version": VERSION, "products": len(order), "notes": notes, "found": found}


def render(res, n, upsell=True, medium="cli"):
    out = [f"Shopify catalog self-check: {res['products']} products (counted by Handle)", ""]
    for k, label, tip in CHECKS:
        hs = res["found"][k]
        out.append(f"- {label}: {len(hs)}")
        if hs:
            more = f" (+{len(hs) - n} more)" if len(hs) > n else ""
            out.append(f"    Examples: {', '.join(hs[:n])}{more}")
            out.append(f"    Fix: {tip}")
    for x in res["notes"]:
        out.append(f"Note: {x}")
    if upsell:
        mark = lock_mark()
        out += ["", "Not checked in the free version (SkyOps full review).",
                "These checks were NOT run on your file:"]
        out += [f"  {mark} {x}" for x in NOT_INCLUDED]
        out += ["See the full review and prices: " + upgrade_url(medium)]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--json", action="store_true", help="full machine-readable output")
    ap.add_argument("--examples", type=int, default=5)
    ap.add_argument("--no-upsell", action="store_true",
                    help="hide the list of checks not included in the free version")
    ap.add_argument("--medium", default="cli",
                    help="utm_medium for the pricing link (cli, claude-skill, chatgpt)")
    a = ap.parse_args()
    with open(a.csv, "rb") as f:
        res = analyze(f.read())
    if a.json:
        if not a.no_upsell:
            res["not_included"] = list(NOT_INCLUDED)
            res["not_included_note"] = "These checks were not run by the free tool."
            res["upgrade_url"] = upgrade_url(a.medium)
        print(json.dumps(res, indent=2))
    else:
        print(render(res, a.examples, not a.no_upsell, a.medium))


if __name__ == "__main__":
    main()
