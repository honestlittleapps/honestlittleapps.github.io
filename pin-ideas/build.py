#!/usr/bin/env python3
"""Runs on GitHub Actions after tools/daily.py (stdlib only). The public home of these guides is the
"canonical" address in pins.json (a Cloudflare Pages copy built with PIN_OUT etc.); this build keeps a mirror here.
Builds from pin-ideas/pins.json:
  /pin-ideas/<board>/index.html   one guide page per board (all ideas)
  /pin-ideas/feeds/<board>.xml    RSS feed holding only the ideas whose date has arrived
  /pin-ideas/index.html           list of guides
  /sitemap-pins.xml
Pinterest reads each connected feed once a day and publishes any new item as a Pin, so adding a row
to pins.json (without "rss": false) schedules a Pin. Rows marked "rss": false were already scheduled
on Pinterest through a CSV upload and only appear on the guide pages. Safe to run locally: python3 pin-ideas/build.py"""
import json, os, html, datetime as dt, email.utils

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
D = json.load(open(os.path.join(HERE, "pins.json"), encoding="utf-8"))
BASE, PT, APPS = D["base"], D["pt"], D["apps"]
E = os.environ.get
PREFIX = E("PIN_PREFIX", "/pin-ideas")   # where the guides live on this host
OUT = E("PIN_OUT", HERE)                  # folder the guides and feeds are written to
IMG = E("PIN_IMG", "/pin-ideas/img")      # pin images (path on this host, or an absolute URL)
ICON = E("PIN_ICON", "/icons")            # app icons
HOME = E("PIN_HOME", "")                  # main site, for links back
HEAD = E("PIN_HEAD", "")                  # extra tags for the index page head
CANON = D.get("canonical") or (BASE + PREFIX)   # public home of the guides (used for canonical URLs and feed links)
IMGABS = IMG if IMG.startswith("http") else BASE + IMG
PDF = E("PIN_PDF", PREFIX + "/printables") if os.path.isdir(os.path.join(HERE, "printables")) else ""   # printable PDFs, if present
today = dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).date()
h = lambda s: html.escape(str(s), quote=True)


def store(app, ct):
    return f"https://apps.apple.com/app/id{app}?pt={PT}&ct={ct[:40]}&mt=8"


def pin_date(b, i):
    p = b["pins"][i]
    if p.get("date"):
        return dt.date.fromisoformat(p["date"])
    return dt.date.fromisoformat(b["start"]) + dt.timedelta(days=i * b["every"])


CSS = """*{box-sizing:border-box}body{margin:0;font:18px/1.6 -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;background:#f6f4ef;color:#1d1d1f}
a{color:inherit}.w{max-width:760px;margin:0 auto;padding:0 20px 56px}header.top{padding:16px 0;font-size:14px;color:#6e6e73}header.top a{text-decoration:none}
h1{font-size:36px;line-height:1.12;letter-spacing:-.02em;margin:10px 0 14px}.lead{font-size:20px;color:#3a3a3c;margin:0 0 22px}
.toc{background:#fff;border-radius:18px;padding:16px 22px;margin:0 0 26px;box-shadow:0 6px 20px rgba(0,0,0,.05)}.toc ol{margin:6px 0 0;padding-left:22px}.toc a{text-decoration:none;border-bottom:1px solid #d9d6cf}
section.idea{background:#fff;border-radius:22px;padding:24px;margin:0 0 22px;box-shadow:0 8px 26px rgba(0,0,0,.06);scroll-margin-top:16px}
.kick{font-size:13px;letter-spacing:.09em;text-transform:uppercase;font-weight:700;color:var(--a)}h2{font-size:26px;line-height:1.2;margin:6px 0 12px;letter-spacing:-.01em}
.idea ol,.idea ul{margin:0 0 14px;padding-left:24px}.idea li{margin:6px 0}.idea ul.check{list-style:none;padding-left:0}.idea ul.check li{padding-left:34px;position:relative}
.idea ul.check li:before{content:"";position:absolute;left:0;top:5px;width:20px;height:20px;border:2px solid var(--a);border-radius:6px}
blockquote{margin:0 0 14px;padding:16px 18px;background:#f3f6f5;border-left:4px solid var(--a);border-radius:12px;font-size:18px}
.pdfbtn{display:inline-block;margin:0 0 14px;padding:9px 13px;border:1.5px solid var(--a);color:var(--a);border-radius:11px;text-decoration:none;font-weight:700;font-size:15px}
.copy{font:inherit;font-size:15px;font-weight:650;border:1px solid #d5d5d5;background:#fff;border-radius:10px;padding:8px 12px;cursor:pointer;margin:0 0 14px}
.pinimg{display:block;width:100%;max-width:330px;height:auto;border-radius:16px;margin:4px 0 16px;box-shadow:0 6px 18px rgba(0,0,0,.12)}
.app{display:flex;gap:14px;align-items:center;border-top:1px solid #eee;padding-top:16px;margin-top:6px}.app img{width:60px;height:60px;border-radius:14px;flex:none}
.app p{margin:0;font-size:15px;color:#48484a}.app b{color:#1d1d1f}.btn{display:inline-block;margin-top:8px;background:var(--a);color:#fff;text-decoration:none;font-weight:700;padding:11px 16px;border-radius:12px;font-size:16px}
.faq h2{font-size:24px;margin-top:34px}.faq h3{font-size:19px;margin:18px 0 4px}.faq p{margin:0 0 10px}
footer{font-size:14px;color:#6e6e73;margin-top:34px}footer a{color:#6e6e73}.grid{display:grid;gap:14px}.card{display:block;background:#fff;border-radius:18px;padding:18px 20px;text-decoration:none;box-shadow:0 6px 20px rgba(0,0,0,.05)}.card b{font-size:19px;display:block}.card span{color:#6e6e73;font-size:15px}
@media(max-width:480px){h1{font-size:29px}h2{font-size:23px}.lead{font-size:18px}}
@media(min-width:700px){section.idea{display:grid;grid-template-columns:1fr 250px;gap:22px}.idea .txt{grid-column:1}.idea .pinimg{grid-column:2;grid-row:1 / span 3;max-width:250px;margin:0}.idea .app{grid-column:1 / span 2}}"""

JS = """document.addEventListener('click',function(e){var b=e.target.closest('.copy');if(!b)return;var t=b.previousElementSibling.innerText;
try{navigator.clipboard.writeText(t).then(function(){b.textContent='Copied';setTimeout(function(){b.textContent='Copy message'},1600)})}catch(x){}});
(function(){try{var p=new URLSearchParams(location.search).get('pin');if(p&&!location.hash){var el=document.getElementById(p);if(el)el.scrollIntoView()}}catch(x){}})();"""


def idea_html(b, p):
    a = APPS[str(p["app"])]
    free = a.get("free", True)
    if p.get("kind") == "app":   # app showcase: the image is built from the app's own App Store screenshots
        body = ""
    elif p["lay"] == "script":
        body = f"<blockquote>{h(p['li'][0])}</blockquote><button class='copy' type='button'>Copy message</button>"
    elif p["lay"] == "check":
        body = "<ul class='check'>" + "".join(f"<li>{h(x)}</li>" for x in p["li"]) + "</ul>"
    else:
        body = "<ol>" + "".join(f"<li>{h(x)}</li>" for x in p["li"]) + "</ol>"
    if p.get("x"):
        body += f"<details><summary>Show the answer</summary><p>{h(p['x'])}</p></details>"
    if PDF and os.path.exists(os.path.join(HERE, "printables", p["id"] + ".pdf")):
        body += f"<p><a class='pdfbtn' href='{PDF}/{h(p['id'])}.pdf'>Free printable (PDF)</a></p>"
    st = store(p["app"], b["ct"])
    return (f"<section class='idea' id='{h(p['id'])}' style='--a:{a['color']}'><div class='txt'><div class='kick'>{h(p['k'])}</div><h2>{h(('Meet ' + a['short'] + ': ' + p['h']) if p.get('kind') == 'app' else p['h'])}</h2>"
            f"<p>{h(p['d'])}</p>{body}</div>"
            f"<img class='pinimg' loading='lazy' width='1000' height='1500' src='{IMG}/{h(p['id'])}.jpg' alt='{h(p['t'])}'>"
            f"<div class='app'><img loading='lazy' width='60' height='60' src='{ICON}/{p['app']}.jpg' alt='{h(a['name'])} app icon'>"
            f"<p><b>{h(a['name'])}</b> is {h(a['line'])}. Made by Honest Little Apps.<br><a class='btn' href='{h(st)}'>{'Get it free on the App Store' if free else 'Get it on the App Store'}</a></p></div></section>")


def page(b):
    url = f"{CANON}/{b['slug']}/"
    single = b.get("app")
    color = APPS[str(single)]["color"] if single else "#2b2b2e"
    banner = f"<meta name='apple-itunes-app' content='app-id={single}'>" if single else ""
    toc = "".join(f"<li><a href='#{h(p['id'])}'>{h(('Meet ' + APPS[str(p['app'])]['short']) if p.get('kind') == 'app' else p['h'])}</a></li>" for p in b["pins"])
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": b["title"], "description": b["desc"], "url": url, "isAccessibleForFree": True, "inLanguage": "en",
         "dateModified": today.isoformat(), "publisher": {"@type": "Organization", "name": "Honest Little Apps", "url": BASE + "/"}},
        {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": p["h"], "url": f"{url}#{p['id']}"} for i, p in enumerate(b["pins"])]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in b["faq"]]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Honest Little Apps", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Ideas", "item": CANON + "/"},
            {"@type": "ListItem", "position": 3, "name": b["board"], "item": url}]}]}
    og = f"{IMGABS}/{b['pins'][0]['id']}.jpg"
    faq = "".join(f"<h3>{h(q)}</h3><p>{h(a)}</p>" for q, a in b["faq"])
    return (f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{h(b['title'])}</title><meta name='description' content='{h(b['desc'])}'><link rel='canonical' href='{url}'>{banner}"
            f"<meta property='og:type' content='article'><meta property='og:title' content='{h(b['title'])}'><meta property='og:description' content='{h(b['desc'])}'>"
            f"<meta property='og:url' content='{url}'><meta property='og:image' content='{og}'><meta property='og:site_name' content='Honest Little Apps'><meta name='twitter:card' content='summary_large_image'>"
            f"<link rel='icon' href='{HOME}/favicon.png'><link rel='apple-touch-icon' href='{HOME}/apple-touch-icon.png'>"
            f"<link rel='alternate' type='application/rss+xml' title='{h(b['board'])}' href='{PREFIX}/feeds/{b['slug']}.xml'>"
            f"<style>{CSS}</style><script type='application/ld+json'>{json.dumps(ld, ensure_ascii=False)}</script></head>"
            f"<body style='--a:{color}'><div class='w'><header class='top'><a href='{HOME}/'>Honest Little Apps</a> › <a href='{PREFIX}/'>Ideas</a></header>"
            f"<h1>{h(b['title'])}</h1><p class='lead'>{h(b['intro'])}</p><nav class='toc'><b>On this page</b><ol>{toc}</ol></nav>"
            + "".join(idea_html(b, p) for p in b["pins"]) +
            f"<div class='faq'><h2>Common questions</h2>{faq}</div>"
            f"<footer><p>Made by <a href='{HOME}/'>Honest Little Apps</a>, a small iPhone app studio. These guides are general information, not medical, legal or financial advice.</p>"
            f"<p><a href='{PREFIX}/'>More idea lists</a> · <a href='{HOME}/calendars/'>Free calendars</a></p></footer></div><script>{JS}</script></body></html>")


def feed(b):
    out = []
    for i, p in enumerate(b["pins"]):
        d = pin_date(b, i)
        if d > today or p.get("rss") is False:  # rss:false = already pinned another way
            continue
        a = APPS[str(p["app"])]
        link = f"{CANON}/{b['slug']}/?pin={p['id']}#{p['id']}"
        img = f"{IMGABS}/{p['id']}.jpg"
        size = p.get("sz", 0)
        desc = f"{p['d']} From Honest Little Apps, makers of {a['name']} for iPhone: {a['line']}."
        pub = email.utils.format_datetime(dt.datetime(d.year, d.month, d.day, 9, 0, tzinfo=dt.timezone.utc))
        out.append((d, f"<item><title>{h(p['t'])}</title><link>{h(link)}</link><guid isPermaLink=\"false\">hla-idea-{h(p['id'])}</guid><pubDate>{pub}</pubDate>"
                       f"<description>{h(desc[:495])}</description><enclosure url=\"{img}\" length=\"{size}\" type=\"image/jpeg\"/>"
                       f"<media:content url=\"{img}\" type=\"image/jpeg\" medium=\"image\" width=\"1000\" height=\"1500\"/></item>"))
    out.sort(key=lambda t: t[0], reverse=True)
    last = email.utils.format_datetime(dt.datetime(today.year, today.month, today.day, 9, 0, tzinfo=dt.timezone.utc))
    xml = (f"<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<rss version=\"2.0\" xmlns:media=\"http://search.yahoo.com/mrss/\"><channel>"
           f"<title>Honest Little Apps: {h(b['board'])}</title><link>{CANON}/{b['slug']}/</link>"
           f"<description>{h(b['desc'])}</description><language>en-us</language><lastBuildDate>{last}</lastBuildDate>"
           + "".join(x for _, x in out) + "</channel></rss>\n")
    return xml, [d for d, _ in out]


def main():
    os.makedirs(os.path.join(OUT, "feeds"), exist_ok=True)
    urls, fresh = [f"{CANON}/"], []
    for b in D["boards"]:
        os.makedirs(os.path.join(OUT, b["slug"]), exist_ok=True)
        open(os.path.join(OUT, b["slug"], "index.html"), "w", encoding="utf-8").write(page(b))
        xml, dates = feed(b)
        open(os.path.join(OUT, "feeds", b["slug"] + ".xml"), "w", encoding="utf-8").write(xml)
        u = f"{CANON}/{b['slug']}/"
        urls.append(u)
        if today in dates:
            fresh.append(u)
        print(b["slug"], "items in feed:", len(dates), "of", len(b["pins"]))
    cards = "".join(f"<a class='card' href='{PREFIX}/{b['slug']}/'><b>{h(b['title'])}</b><span>{h(b['desc'])}</span></a>" for b in D["boards"])
    t, dsc = "Idea Lists and Checklists You Can Save", "Short idea lists, checklists and message templates from Honest Little Apps: bedtime routines, letters to your future self, family emergency plans, client booking messages and New Year habits."
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(
        f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{h(t)} | Honest Little Apps</title>"
        f"<meta name='description' content='{h(dsc)}'><link rel='canonical' href='{CANON}/'>{HEAD}<link rel='icon' href='{HOME}/favicon.png'><style>{CSS}</style></head>"
        f"<body><div class='w'><header class='top'><a href='{HOME}/'>Honest Little Apps</a></header><h1>{h(t)}</h1><p class='lead'>{h(dsc)}</p><div class='grid'>{cards}</div>{('<p style=\'margin-top:22px\'><a class=\'pdfbtn\' style=\'--a:#2b2b2e\' href=\'' + PDF + '/\'>All free printables (PDF)</a></p>') if PDF and E('PIN_OUT') else ''}"
        f"<footer><p>Made by <a href='{HOME}/'>Honest Little Apps</a>, a small iPhone app studio.</p></footer></div></body></html>")
    if E("PIN_OUT") and PDF:   # printable index + plain-text summary for AI assistants
        os.makedirs(os.path.join(OUT, "printables"), exist_ok=True)
        pt_, pd_ = "Free Printable Checklists, Prompts and Templates (PDF)", "Free one-page printables from Honest Little Apps: bedtime routine charts, journal and letter prompts, family emergency checklists, client message templates, brain breaks and New Year habit sheets. Letter size, no sign-up."
        secs = "".join(f"<h2>{h(b['board'])}</h2><ul>" + "".join(f"<li><a href='{PDF}/{h(p['id'])}.pdf'>{h(p['t'])}</a> (PDF)</li>" for p in b["pins"] if p.get("kind") != "app") + "</ul>" for b in D["boards"])
        open(os.path.join(OUT, "printables", "index.html"), "w", encoding="utf-8").write(
            f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{h(pt_)} | Honest Little Apps</title>"
            f"<meta name='description' content='{h(pd_)}'><link rel='canonical' href='{CANON}/printables/'><link rel='icon' href='{HOME}/favicon.png'><style>{CSS}h2{{margin-top:28px}}li{{margin:6px 0}}</style></head>"
            f"<body><div class='w'><header class='top'><a href='{HOME}/'>Honest Little Apps</a> › <a href='{PREFIX}/'>Ideas</a></header><h1>{h(pt_)}</h1><p class='lead'>{h(pd_)}</p>{secs}"
            f"<footer><p>Made by <a href='{HOME}/'>Honest Little Apps</a>, a small iPhone app studio. Each sheet names the app it comes from.</p></footer></div></body></html>")
        urls.append(f"{CANON}/printables/")
        urls += [f"{CANON}/printables/{p['id']}.pdf" for b in D["boards"] for p in b["pins"] if p.get("kind") != "app"]
        llm = ["# Honest Little Apps: idea lists and free printables", "", "> Short idea lists, checklists and message templates, each paired with one free iPhone app from Honest Little Apps, a small independent app studio. Every idea also has a one-page printable PDF.", "", "## Guides", ""]
        llm += [f"- [{b['title']}]({CANON}/{b['slug']}/): {b['desc']}" for b in D["boards"]]
        llm += ["", "## Apps mentioned", ""] + [f"- [{a['name']}](https://apps.apple.com/app/id{k}): {a['line'][0].upper() + a['line'][1:]}. {'Free on' if a.get('free', True) else 'On'} the App Store for iPhone." for k, a in APPS.items()]
        llm += ["", "## Printables", "", f"- [All free printable PDFs]({CANON}/printables/)"]
        open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8").write("\n".join(llm) + "\n")
    sm = "".join(f"<url><loc>{u}</loc><lastmod>{today.isoformat()}</lastmod></url>" for u in urls)
    smx = f"<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<urlset xmlns=\"http://www.sitemaps.org/schemas/sitemap/0.9\">{sm}</urlset>\n"
    if E("PIN_OUT"):   # standalone copy of the guides (their public home)
        open(os.path.join(OUT, "sitemap.xml"), "w").write(smx)
        open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\n\nSitemap: {CANON}/sitemap.xml\n")
    elif CANON.startswith(BASE):   # guides are canonical on this site: list them and ping IndexNow
        open(os.path.join(ROOT, "sitemap-pins.xml"), "w").write(smx)
        lst = os.path.join(ROOT, "today", "urls.txt")
        if fresh and os.path.exists(lst):
            open(lst, "a").write("\n" + "\n".join(fresh) + "\n")


if __name__ == "__main__":
    main()
