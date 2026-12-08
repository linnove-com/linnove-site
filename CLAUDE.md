# Working on this repository

This is the source of www.linnove.com. Read `README.md` first: it says what is where and how a change goes online.

## Rules for any change

- **A push to `main` publishes** once GitHub Pages is on. Ask the site's owner for a go-ahead in the chat before each push, and say what changed.
- **Nothing confidential in the repository.** The site is public and this repository is meant to become public: no drafts, no client names that are not already on the page, no keys. The Cloudflare Turnstile secret key never goes in the page or in the repository.
- **Keep the owner's wording.** The page is in French, with French typography: a non-breaking space before `:` `;` `?` `!` and inside `« »`. Propose rewording; do not reword on your own.
- **No invented proof.** Every figure on the page comes from material the owner validated. Proof that does not exist yet stays a visible placeholder.
- **Check before pushing.** `python3 tools/check.py --stamp` must end with "ready to publish". If the headline or the line above it changed, run `python3 tools/make_assets.py` first.
- **Keep in step** what `README.md` lists: the description tags, the structured data, `data-s` on the drawing nodes.
- **Addresses stay alive.** GitHub Pages cannot redirect one page address to another, so a page that has been online keeps its address.
