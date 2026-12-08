#!/usr/bin/env python3
"""Rebuilds the pictures that go with the page, from the page itself:
   docs/og.png (1200 x 630, the preview shown when the site is shared), docs/favicon.png, docs/apple-touch-icon.png, docs/logo.png.
   Run again whenever the headline or the line above it changes:  python3 tools/make_assets.py
   Needs Python with Playwright and its Chromium (pip install playwright && playwright install chromium)."""
import re, html
from pathlib import Path
from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parent.parent / "docs"
page_src = (DOCS / "index.html").read_text(encoding="utf-8")
fonts = page_src[page_src.index("<style>") + 7:page_src.index(":root {")]          # the three embedded @font-face rules
m = re.search(r'<h1 id="h-hero"><span class="folio"><span>[^<]*</span> <span>([^<]*)</span></span>\s*(.*?)</h1>', page_src, re.S)
label, headline = m.group(1), m.group(2).strip()                                   # headline keeps its <em>…</em>
icon = (DOCS / "favicon.svg").read_text(encoding="utf-8")
card_headline = re.sub(r",\s+", ",<br>", headline)                               # on the card, one clause per line

CARD = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><style>{fonts}
* {{ box-sizing: border-box; margin: 0; }}
body {{ width: 1200px; height: 630px; overflow: hidden; background: #0D0B2B; color: #fff; font-family: "Archivo", Arial, sans-serif; position: relative; }}
body::before {{ content: ""; position: absolute; inset: 0; background: radial-gradient(900px 560px at 88% 0%, rgba(19, 8, 242, .62), transparent 64%), radial-gradient(700px 420px at 0% 100%, rgba(19, 8, 242, .34), transparent 62%); }}
.in {{ position: absolute; inset: 0; padding: 58px 68px 54px; display: flex; flex-direction: column; }}
.top {{ display: flex; align-items: center; justify-content: space-between; }}
.logo {{ font-stretch: 125%; font-weight: 800; font-size: 40px; line-height: 1; letter-spacing: -.01em; }}
.logo .i {{ position: relative; display: inline-block; }}
.logo .i::after {{ content: ""; position: absolute; left: 0; top: .05em; width: .52em; height: .12em; background: currentColor; }}
.chip {{ border: 1px solid rgba(160, 168, 255, .45); padding: 11px 15px; font-family: "JetBrains Mono", monospace; font-weight: 500; font-size: 16px; line-height: 1; letter-spacing: .09em; text-transform: uppercase; color: #E6E7FF; }}
h1 {{ margin-top: auto; max-width: 1040px; font-stretch: 120%; font-weight: 800; font-size: 82px; line-height: .98; letter-spacing: -.035em; text-wrap: balance; }}
h1 em {{ display: block; font-style: normal; color: #FFD240; text-wrap: balance; }}
.foot {{ margin-top: auto; display: flex; align-items: center; justify-content: space-between; gap: 40px; font-family: "JetBrains Mono", monospace; font-size: 17px; letter-spacing: .06em; color: #B9BEFF; }}
.flow {{ display: flex; align-items: center; }}
.flow i {{ display: block; width: 15px; height: 15px; border-radius: 3px; background: #1308F2; box-shadow: 0 0 0 1.5px #A9AFFF, 0 0 14px rgba(128, 136, 255, .9); }}
.flow u {{ display: block; width: 46px; height: 2px; background: #8088FF; }}
.flow b {{ display: block; width: 17px; height: 17px; border-radius: 50%; background: #FFD240; box-shadow: 0 0 14px rgba(255, 210, 64, .55); }}
.flow span {{ margin-left: 18px; }}
</style></head><body><div class="in">
<div class="top"><div class="logo">l<span class="i">ı</span>nnove</div><div class="chip">{label}</div></div>
<h1>{card_headline}</h1>
<div class="foot"><div class="flow"><i></i><u></u><i></i><u></u><i></i><u></u><b></b><span>Des agents IA au travail. Vos experts valident.</span></div><div>www.linnove.com</div></div>
</div></body></html>"""

def icon_page(size, square):
    svg = icon.replace("rx=\"14\"", "rx=\"0\"") if square else icon
    return f'<!DOCTYPE html><html><head><style>html,body{{margin:0;background:transparent}}svg{{display:block;width:{size}px;height:{size}px}}</style></head><body>{svg}</body></html>'

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    pg = b.new_page(viewport={"width": 1200, "height": 630})
    pg.set_content(CARD); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400)
    pg.screenshot(path=str(DOCS / "og.png"))
    for name, size, square in (("favicon.png", 96, False), ("apple-touch-icon.png", 180, True), ("logo.png", 512, False)):
        pg = b.new_page(viewport={"width": size, "height": size})
        pg.set_content(icon_page(size, square)); pg.wait_for_timeout(100)
        pg.screenshot(path=str(DOCS / name), omit_background=not square)
    b.close()
print("label:", html.unescape(label), "| headline:", re.sub(r"<[^>]+>", "", html.unescape(headline)))
for f in ("og.png", "favicon.png", "apple-touch-icon.png", "logo.png"):
    print(f, (DOCS / f).stat().st_size, "bytes")
