# linnove.com

Source of the Linnove website, [www.linnove.com](https://www.linnove.com/). Static files, served by GitHub Pages from the `docs/` folder of the `main` branch: what is pushed to `main` is online about a minute later.

## What is where

| Path | What it is |
| --- | --- |
| `docs/index.html` | The page. One self-contained file: styles, fonts and script are inside it. |
| `docs/og.png` | The preview picture shown when the site is shared (1200 × 630). |
| `docs/favicon.svg`, `favicon.png`, `apple-touch-icon.png`, `logo.png` | Icons and logo. |
| `docs/privacy-policy.html` | The privacy page, served at `/privacy-policy`. To update when a form service or audience measurement is added. |
| `docs/404.html` | The page shown for an address that does not exist. |
| `docs/robots.txt`, `docs/sitemap.xml` | What search engines read first. |
| `docs/.nojekyll` | Tells GitHub Pages to serve the files as they are. |
| `docs/CNAME` | The site's own address (`www.linnove.com`). Added the day the domain is switched, not before: with it, the test address redirects to the domain. |
| `tools/check.py` | Checks to run before publishing. |
| `tools/make_assets.py` | Rebuilds the pictures from the page. |

## Changing the site

1. Edit `docs/index.html`.
2. If the headline or the line above it changed, rebuild the pictures: `python3 tools/make_assets.py`.
3. Check, and write today's date into the page and the sitemap: `python3 tools/check.py --stamp`.
4. Commit and push to `main`.

The scripts need Python with Playwright and its Chromium (`pip install playwright && playwright install chromium`).

## Things to keep in step inside `docs/index.html`

- The sentence under the headline appears three times: in the page, in `<meta name="description">` (its first two sentences) and in `og:description` (in full). The structured data repeats the description too.
- The structured data (`<script type="application/ld+json">`) repeats the six services and the seven questions word for word. Change them in both places.
- Each node of the before/after drawings carries `data-s`, its position along its line. A node without it still works: the page then measures it when it loads, which is slower on phones.
- A copy served from `*.github.io` marks itself "noindex" (small script in the head), so the test address never competes with the real one. Nothing to remove when going live.

## Addresses and redirects

`https://www.linnove.com/` is the one official address (canonical tag, sitemap, sharing tags). GitHub Pages redirects `linnove.com` to `www`, and `http` to `https` once "Enforce HTTPS" is ticked in the repository's Pages settings. GitHub Pages cannot redirect one page address to another: keep existing addresses alive when pages are added or renamed.
