#!/usr/bin/env python3
"""Checks the site before it is published. Run from the repository:  python3 tools/check.py
   Add --stamp to write today's date into the page's structured data and into sitemap.xml first.

   What it checks
   - head: title and description lengths, official address, sharing tags, structured data that parses
   - every in-page link points to something that exists
   - the page opens without script errors and without sideways scrolling, from phone to desktop
   - nothing is fetched from another server before the visitor uses the form
   - the pictures and files the page refers to are there

   Needs Python with Playwright and its Chromium (pip install playwright && playwright install chromium)."""
import datetime, json, re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parent.parent / "docs"
INDEX = DOCS / "index.html"
BASE = "https://www.linnove.com/"
problems = []


def need(ok, message):
    print(("  ok   " if ok else "  FAIL ") + message)
    if not ok:
        problems.append(message)


src = INDEX.read_text(encoding="utf-8")

if "--stamp" in sys.argv:
    today = datetime.date.today().isoformat()
    src, n1 = re.subn(r'"dateModified":"\d{4}-\d{2}-\d{2}"', f'"dateModified":"{today}"', src)
    INDEX.write_text(src, encoding="utf-8")
    sm = DOCS / "sitemap.xml"
    xml, n2 = re.subn(r"<lastmod>\d{4}-\d{2}-\d{2}</lastmod>", f"<lastmod>{today}</lastmod>", sm.read_text(encoding="utf-8"))
    sm.write_text(xml, encoding="utf-8")
    print(f"Dates set to {today} (page: {n1}, sitemap: {n2})")

head = src[:src.index("<style>")]
print("Head")
title = re.search(r"<title>(.*?)</title>", head).group(1)
desc = re.search(r'<meta name="description" content="([^"]*)">', head).group(1)
need(30 <= len(title) <= 65, f"title has {len(title)} characters (30 to 65): {title}")
need(110 <= len(desc) <= 170, f"description has {len(desc)} characters (110 to 170)")
need(f'<link rel="canonical" href="{BASE}">' in head, "official address (canonical) is " + BASE)
need(f'<meta property="og:url" content="{BASE}">' in head, "og:url matches")
need(f'<meta property="og:image" content="{BASE}og.png">' in head and (DOCS / "og.png").exists(), "sharing image declared and present")
need('name="robots" content="noindex' not in head, "no noindex written in the page")
blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', src, re.S)
try:
    graph = json.loads(blocks[0])["@graph"]
    kinds = sorted(str(n["@type"]) for n in graph)
    need({"Organization", "WebSite", "WebPage"} <= set(kinds), "structured data parses: " + ", ".join(kinds))
except Exception as exc:  # noqa: BLE001
    need(False, f"structured data does not parse: {exc}")
for name in ("favicon.svg", "favicon.png", "apple-touch-icon.png", "logo.png", "404.html", "privacy-policy.html", "robots.txt", "sitemap.xml", ".nojekyll"):
    need((DOCS / name).exists(), f"{name} is there")

print("Pictures")
refs = set()
for m in re.finditer(r'\s(?:src|srcset)="([^"]+)"', src):
    for part in m.group(1).split(","):
        u = part.strip().split(" ")[0]
        if u and not u.startswith(("data:", "http:", "https:", "#")):
            refs.add(u)
gone = sorted(u for u in refs if not (DOCS / u).exists())
need(not gone, f"{len(refs)} picture files referenced, missing: {gone or 'none'}")
imgs = re.findall(r"<img\b[^>]*>", src)
bare = [i[:80] for i in imgs if " alt=" not in i or " width=" not in i or " height=" not in i]
need(not bare, f"{len(imgs)} pictures in the page, each with a description, a width and a height")

print("Links inside the page")
ids = set(re.findall(r'\sid="([^"]+)"', src))
anchors = set(re.findall(r'href="#([^"]+)"', src))
missing = sorted(a for a in anchors if a not in ids)
need(not missing, f"{len(anchors)} in-page links, missing targets: {missing or 'none'}")
need(len(re.findall(r"<h1[\s>]", src)) == 1, "one main heading (h1)")

print("In a browser")
with sync_playwright() as p:
    browser = p.chromium.launch(args=["--no-sandbox"])
    for width, height in ((1440, 900), (1100, 800), (820, 1100), (390, 844), (320, 640)):
        ctx = browser.new_context(viewport={"width": width, "height": height}, reduced_motion="reduce")
        page = ctx.new_page()
        errors, outside = [], []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("request", lambda r: outside.append(r.url) if not r.url.startswith(("file:", "data:", "about:")) else None)
        page.goto(INDEX.as_uri())
        page.wait_for_timeout(700)
        page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
        page.wait_for_timeout(300)
        over = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        hidden = page.evaluate("document.documentElement.classList.contains('fw')")
        need(not errors and not outside and over <= 0 and not hidden,
             f"{width} px: errors {len(errors)}, outside calls {len(outside)}, sideways overflow {over} px, text shown {not hidden}")
        for e in errors[:3] + outside[:3]:
            print("         ", e[:160])
        ctx.close()
    browser.close()

print("\nResult:", "ready to publish" if not problems else f"{len(problems)} problem(s) to fix before publishing")
sys.exit(1 if problems else 0)
