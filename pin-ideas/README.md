# Idea lists and the Pinterest feed engine

Public home: https://honest-little-idea-lists.pages.dev (Cloudflare Pages project `honest-little-idea-lists`, direct upload).

- `pins.json` holds every idea (one app per idea), grouped by Pinterest board.
- `img/<id>.jpg` is the 1000x1500 pin image for each idea.
- The Cloudflare site serves `/feeds/<board>.xml`. Each feed is built on request from `pins.json` in this repository and only
  includes ideas whose `date` has arrived (Eastern time). Pinterest reads the six feeds once a day and publishes new items as Pins.
- Ideas marked `"rss": false` were scheduled on Pinterest by CSV on 2026-11-14 and never appear in the feeds.

## Schedule a new Pin
1. Add a row to the right board in `pins.json` and raise `rev` by one (the site uses whichever copy has the higher `rev`: this repository or the one bundled with the deployment) with a unique `id`, the `app` id and a future `date` (YYYY-MM-DD).
2. Upload `img/<id>.jpg`.
That is all: the feed picks the row up on its date. No build or deploy is needed for the Pin itself.

## Refresh the guide pages (optional, so new ideas also show on the site)
```
RAW=https://raw.githubusercontent.com/honestlittleapps/honestlittleapps.github.io/main
PIN_OUT=site PIN_PREFIX="" PIN_IMG=$RAW/pin-ideas/img PIN_ICON=$RAW/icons PIN_HOME=https://honestlittleapps.github.io \
PIN_HEAD='<meta name="p:domain_verify" content="491c35f79987dd25c63547081359b023"/>' python3 pin-ideas/build.py
cp pin-ideas/pins.json site/data/pins.json; cp pin-ideas/cloudflare-worker.js site/_worker.js; cp pin-ideas/printables/*.pdf site/printables/
```
Keep the Google and IndexNow verification files from the live site in `site/`, zip it and upload it as a new deployment of the Pages project.

Rules: one app per idea, facts only, no health or outcome promises, developer named in every description.

## Printable PDFs
Every idea has a one-page Letter-size PDF at `/printables/<id>.pdf` on the Cloudflare site, with a QR code to the app's App Store page
(campaign token `printable-<board>`). The 102 current PDFs are in `printables.zip`; unzip it to `pin-ideas/printables/` before running the
build so the guide pages get their "Free printable (PDF)" buttons, then copy the PDFs to `site/printables/`.
`make_printables.py` is the generator (headless Chrome via Playwright plus the `qrcode` package; adjust its font and icon paths).

## App pins and prices
Rows with `"kind": "app"` are app showcase pins: the image is built from the app's own App Store screenshots (first two from the
iTunes lookup API) and the guide page shows it under "Meet <app>". There is one per app, released one a day from 2026-11-15.
Apps with `"free": false` in `apps` cost money on the App Store (six were $2.99 on 2026-11-14 and are planned to go free on Dec 24).
Pages, printables and pin images say "On the App Store" for those and "Free on the App Store" for the rest; flip the flag when a price changes
and re-render that app's images and printables.

## App pages and share cards

`make_apps.py` adds one landing page per app (`/apps/<slug>/`, 37 pages plus `/apps/`) to the Cloudflare copy of the site.
Each page uses the app's App Store description and screenshots (`app-store.json`, refreshed from the iTunes Lookup API) and a
1200x630 share card in `og/<slug>.jpg` built from the app's real screenshots (`python3 make_apps.py cards`, needs `render_pins.py`
saved as `render.py` beside it, Playwright and Chrome).

Build order for the Cloudflare upload: run `build.py` with `PIN_OUT=<folder>`, then `python3 make_apps.py site <folder>`, then zip the folder.
Skipping the second step removes the app pages from the site.

Price wording follows `"free": false` in `pins.json` (six paid apps); paid pages say "Get it on the App Store" and carry no price.

The same share cards are posted on Flipboard (flipboard.com/@HonestLittleApp, six magazines, one post per app, App Store links tagged `ct=flipboard`).
Flipboard refuses links to `*.pages.dev`, so posts there use an uploaded card plus the App Store link.
