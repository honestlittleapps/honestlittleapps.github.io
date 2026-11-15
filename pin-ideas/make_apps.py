#!/usr/bin/env python3
"""One landing page per app for the idea-lists site, plus a 1200x630 share card built from the app's real App Store screenshots.
  python3 make_apps.py cards [short ...]   render share cards to out/pin-ideas/og/<slug>.jpg
  python3 make_apps.py site <cfsite dir>   write apps/<slug>/index.html, apps/index.html and extend sitemap.xml / llms.txt / index.html
Run "site" after build.py has filled the folder (see README.md). "cards" needs render.py, Playwright, Chrome and the screenshots in shots/<appid>-N.jpg."""
import json, os, re, sys, html, datetime as dt

W = os.path.dirname(os.path.abspath(__file__))
SITE = os.environ.get("HLA_SITE", os.path.dirname(W) if os.path.isdir(os.path.join(os.path.dirname(W), "icons")) else "/home/claude/honestlittleapps.github.io")
PI = W if os.path.exists(f"{W}/pins.json") else f"{W}/out/pin-ideas"   # the pin-ideas folder (this script sits in it inside the repo)
D = json.load(open(f"{PI}/pins.json", encoding="utf-8"))
APPS, PT, CANON = D["apps"], D["pt"], D["canonical"]
LK = json.load(open(f"{W}/shots/lookup.json" if os.path.exists(f"{W}/shots/lookup.json") else f"{PI}/app-store.json", encoding="utf-8"))
RAW = "https://raw.githubusercontent.com/honestlittleapps/honestlittleapps.github.io/main"
HOME = "https://honestlittleapps.github.io"
OG = f"{PI}/og"
h = lambda s: html.escape(str(s), quote=True)
today = dt.datetime.now(dt.timezone(dt.timedelta(hours=-5))).date()


def slug(a):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", a["name"].lower().replace("&", "and"))).strip("-")


SHOW = {str(p["app"]): p for b in D["boards"] for p in b["pins"] if p.get("kind") == "app"}
CAT = {"Health & Fitness": "Health and habits", "Medical": "Health and habits", "Lifestyle": "Life and faith", "Reference": "Life and faith", "Games": "Games and puzzles",
       "Education": "Learning", "Productivity": "Focus and home", "Business": "Work and money", "Finance": "Work and money", "Weather": "Focus and home"}

FB = "https://flipboard.com/@honestlittleapp/"
GROUPS = [
    ("sleep-and-health-habits", "Sleep and Healthy Habit Apps for iPhone", "Sleep and health habits",
     "Apps from Honest Little Apps for winding down at night, drinking enough water, keeping strength, quitting vaping, tracking menopause symptoms and remembering medication.",
     FB + "better-sleep-healthy-habit-apps-vc4vif2cy", ["Sleepward", "Dropkin", "CraveBreaker", "Sturdy", "My Midlife Story", "DoseBeacon", "Body Unpacked"]),
    ("bible-study", "Bible Study Apps for iPhone", "Bible study",
     "Apps from Honest Little Apps for daily Bible reading, chapter-by-chapter study, Scripture for everyday situations, the fruit of the Spirit and Bible trivia.",
     FB + "bible-study-christian-living-apps-ag4jimcay", ["FORGED", "Wayfold", "Lampstep", "Ninefruit", "Scrollway"]),
    ("puzzles-and-brain-games", "Calm Puzzle and Brain Games for iPhone", "Puzzles and brain games",
     "Number puzzles, brain training, arcade runners and thoughtful games from Honest Little Apps that fit into a few minutes.",
     FB + "calm-puzzles-brain-games-for-iphone-tsi424qky", ["Sumbriska", "Sumthread", "Cognilo", "SkillArena", "Fluxo", "RushOrb", "Cash Empire", "Puffgrove", "PastRush"]),
    ("focus-and-screen-time", "Focus, Screen Time and ADHD Tools for iPhone", "Focus and screen time",
     "Apps from Honest Little Apps for blocking distracting apps, starting hard tasks and measuring your focus.",
     FB + "focus-screen-time-adhd-tools-afu4jbigy", ["FocusPass", "Time Debt", "Now", "Attention Age"]),
    ("family-and-home", "Family, Home and Everyday Life Apps for iPhone", "Family and home",
     "Apps from Honest Little Apps for family emergency plans, journaling, relationships, kids' learning, looking after a home and planning an evening outdoors.",
     FB + "family-home-everyday-life-apps-rrt72gbky", ["Family Ready", "Dear You", "UnFight", "SecondYes", "RoomMend", "Brainy Bucks", "Number Beasts", "Asterfold"]),
    ("freelance-and-money", "Freelance, Pay and Money Tools for iPhone", "Freelance and money",
     "Apps from Honest Little Apps for client bookings, estimates and invoices, checking shift pay and keeping track of subscriptions.",
     FB + "freelance-pay-money-tools-ungnpm1vy", ["BookingSolved", "ScopeBid", "EarnCheck", "MoneyShield"]),
]
BYSHORT = {a["short"]: k for k, a in APPS.items()}
GROUP_OF = {BYSHORT[s]: g for g in GROUPS for s in g[5]}


def cap(s):
    return s[0].upper() + s[1:]


# ---------------------------------------------------------------- share cards
def cards(only):
    from playwright.sync_api import sync_playwright
    src = open(f"{W}/render.py", encoding="utf-8").read().split("\nFIT = ")[0]
    ns = {"__file__": f"{W}/render.py"}
    exec(compile(src, "render.py", "exec"), ns)
    theme, FONTS, deco = ns["theme"], ns["FONTS"], ns["deco"]
    os.makedirs(OG, exist_ok=True)
    with sync_playwright() as pw:
        br = pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox", "--allow-file-access-from-files"])
        pg = br.new_page(viewport={"width": 1200, "height": 630}, device_scale_factor=1)
        for k, a in APPS.items():
            if only and a["short"] not in only:
                continue
            t = theme(int(k)); p = SHOW[k]; L = len(p["h"])
            hsz = 58 if L <= 24 else 52 if L <= 34 else 46 if L <= 46 else 41
            shots = [f"{W}/shots/{k}-{i}.jpg" for i in (1, 2, 3) if os.path.exists(f"{W}/shots/{k}-{i}.jpg")]
            css = f"""{FONTS}
*{{box-sizing:border-box;margin:0;padding:0}}html,body{{width:1200px;height:630px}}
.pin{{position:relative;width:1200px;height:630px;overflow:hidden;background:{t['bg']};color:{t['fg']};font-family:{t['bf']}}}
.txt{{position:absolute;left:60px;top:54px;bottom:50px;width:478px;display:flex;flex-direction:column;z-index:3}}
.kick{{align-self:flex-start;font-size:19px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;background:{t['chip']};color:{t['chipfg']};padding:9px 16px;border-radius:999px}}
h1{{font-family:{t['hf']};font-weight:{t['hw']};font-style:{t['hs']};font-size:{hsz}px;line-height:1.08;letter-spacing:-.022em;margin:24px 0 0;text-wrap:balance}}
.foot{{margin-top:auto;display:flex;align-items:center;gap:18px}}
.foot img{{width:84px;height:84px;border-radius:20px;box-shadow:0 8px 22px rgba(0,0,0,.28)}}
.foot b{{display:block;font-size:26px;font-weight:800;letter-spacing:-.01em;line-height:1.15}}.foot span{{display:block;font-size:20px;color:{t['mu']};margin-top:5px;font-weight:500}}
.shots{{position:absolute;left:574px;top:48px;display:flex;gap:22px;z-index:2}}
.shots img{{height:560px;width:259px;object-fit:cover;border-radius:30px;box-shadow:0 22px 50px rgba(0,0,0,.42),0 0 0 2px rgba(255,255,255,.10)}}
.shots img:nth-child(2){{margin-top:46px}}.shots img:nth-child(3){{margin-top:92px}}
.orb{{position:absolute;left:-190px;bottom:-230px;width:520px;height:520px;border-radius:50%;background:{t['ac']};opacity:.12}}
.band{{position:absolute;left:0;right:0;top:0;height:16px;background:repeating-linear-gradient(-45deg,#c0620e 0 30px,#1f1911 30px 60px);z-index:4}}
.bar{{position:absolute;left:60px;top:0;width:130px;height:16px;background:#F2671B;z-index:4}}
"""
            extra = "<div class='band'></div>" if t["deco"] == "band" else "<div class='bar'></div>" if t["deco"] == "bar" else ""
            doc = (f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body><div class='pin'><div class='orb'></div>{extra}"
                   f"<div class='txt'><div class='kick'>{h(p['k'])}</div><h1>{h(p['h'])}</h1>"
                   f"<div class='foot'><img src='file://{SITE}/icons/{k}.jpg'><div><b>{h(a['name'])}</b><span>{'Free on' if a.get('free', True) else 'On'} the App Store · iPhone</span></div></div></div>"
                   f"<div class='shots'>{''.join(f'<img src=file://{s}>' for s in shots)}</div></div></body></html>")
            f = f"{W}/tmp_og_{k}.html"
            open(f, "w", encoding="utf-8").write(doc)
            pg.goto("file://" + f); pg.evaluate("document.fonts.ready")
            pg.wait_for_function("[...document.images].every(i => i.complete && i.naturalWidth > 0)")
            over = pg.evaluate("(() => { const t=document.querySelector('.txt'); const h1=t.querySelector('h1'); const f=t.querySelector('.foot'); return h1.getBoundingClientRect().bottom > f.getBoundingClientRect().top - 14 || h1.scrollWidth > t.clientWidth + 1; })()")
            out = f"{OG}/{slug(a)}.jpg"
            pg.screenshot(path=out, type="jpeg", quality=80)
            os.remove(f)
            print(f"{a['short']:18s} {os.path.getsize(out) // 1024}KB {'OVERFLOW' if over else ''}")
        br.close()


# ---------------------------------------------------------------- pages
CSS = """*{box-sizing:border-box}body{margin:0;font:18px/1.6 -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;background:#f6f4ef;color:#1d1d1f}
a{color:inherit}.w{max-width:820px;margin:0 auto;padding:0 20px 56px}header.top{padding:16px 0;font-size:14px;color:#6e6e73}header.top a{text-decoration:none}
.hero{display:flex;gap:18px;align-items:center;margin:8px 0 14px}.hero img{width:96px;height:96px;border-radius:22px;flex:none;box-shadow:0 8px 22px rgba(0,0,0,.14)}
h1{font-size:34px;line-height:1.12;letter-spacing:-.02em;margin:0 0 4px}.meta{font-size:15px;color:#6e6e73;margin:0}.lead{font-size:21px;color:#3a3a3c;margin:0 0 18px}
.btn{display:inline-block;background:var(--a);color:#fff;text-decoration:none;font-weight:700;padding:13px 20px;border-radius:13px;font-size:17px}
.card{display:block;width:100%;height:auto;border-radius:20px;margin:24px 0 8px;box-shadow:0 10px 30px rgba(0,0,0,.12)}
.shots{display:flex;gap:14px;overflow-x:auto;padding:8px 2px 16px;margin:14px -2px 6px;scroll-snap-type:x mandatory}.shots img{height:440px;width:auto;border-radius:22px;flex:none;scroll-snap-align:start;box-shadow:0 8px 22px rgba(0,0,0,.14)}
h2{font-size:25px;line-height:1.2;margin:32px 0 10px;letter-spacing:-.01em}h3{font-size:19px;margin:18px 0 4px}p{margin:0 0 12px}ul{margin:0 0 14px;padding-left:24px}li{margin:6px 0}
.box{background:#fff;border-radius:20px;padding:6px 24px 14px;margin:18px 0;box-shadow:0 8px 26px rgba(0,0,0,.06)}
.grid{display:grid;gap:14px;grid-template-columns:repeat(auto-fill,minmax(240px,1fr))}.app{display:flex;gap:13px;align-items:center;background:#fff;border-radius:18px;padding:14px 16px;text-decoration:none;box-shadow:0 6px 20px rgba(0,0,0,.05)}
.app img{width:58px;height:58px;border-radius:14px;flex:none}.app b{display:block;font-size:17px;line-height:1.25}.app span{display:block;color:#6e6e73;font-size:14px;line-height:1.35;margin-top:3px}
footer{font-size:14px;color:#6e6e73;margin-top:34px}footer a{color:#6e6e73}
@media(max-width:480px){h1{font-size:27px}.lead{font-size:18px}.shots img{height:360px}.hero img{width:76px;height:76px}}"""

# App Store links carry a campaign token; a visit that arrives from another site (or with ?src=name) is labelled with that source.
JS = """(function(){try{var q=new URLSearchParams(location.search).get('src')||'';var r='';try{r=document.referrer?new URL(document.referrer).hostname:''}catch(e){}
if(r===location.hostname)r='';var s=(q||r).toLowerCase().replace(/^www\\./,'').replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');if(!s)return;
var ct=('app-'+s).slice(0,40);[].forEach.call(document.querySelectorAll('a[href*="apps.apple.com"]'),function(a){a.href=a.href.replace(/ct=[^&]*/,'ct='+ct)})}catch(e){}})();"""


def store(k, ct="app-page"):
    return f"https://apps.apple.com/app/id{k}?pt={PT}&ct={ct}&mt=8"


def about(k):
    """Opening of the app's own App Store description, cut at a paragraph break."""
    out, n = [], 0
    for para in [x.strip() for x in LK[k].get("description", "").split("\n") if x.strip()]:
        if n and n + len(para) > 1150:
            break
        out.append(para); n += len(para)
        if len(out) >= 14:
            break
    res, lst = [], []
    for para in out:
        m = re.match(r"^[•\-–—*·]\s*(.+)$", para)
        if m:
            lst.append(m.group(1)); continue
        if lst:
            res.append("<ul>" + "".join(f"<li>{h(x)}</li>" for x in lst) + "</ul>"); lst = []
        res.append(f"<h3>{h(para)}</h3>" if len(para) < 46 and para.upper() == para and re.search(r"[A-Z]", para) else f"<p>{h(para)}</p>")
    if lst:
        res.append("<ul>" + "".join(f"<li>{h(x)}</li>" for x in lst) + "</ul>")
    return "".join(res)


def extras(k):
    rows = []
    for b in D["boards"]:
        for p in b["pins"]:
            if str(p["app"]) == k and p.get("kind") != "app":
                pdf = (os.path.exists(f"{PI}/printables/{p['id']}.pdf") or os.path.exists(f"{PI}/printables.zip"))
                rows.append(f"<li><a href='/{b['slug']}/#{h(p['id'])}'>{h(p['t'])}</a>" + (f" · <a href='/printables/{h(p['id'])}.pdf'>printable PDF</a>" if pdf else "") + "</li>")
    return rows

def related(k):
    g = GROUP_OF[k]
    cards = "".join(f"<a class='app' href='/apps/{slug(APPS[BYSHORT[x]])}/'><img loading='lazy' width='58' height='58' src='{RAW}/icons/{BYSHORT[x]}.jpg' alt=''><div><b>{h(APPS[BYSHORT[x]]['name'])}</b>"
                    f"<span>{h(cap(APPS[BYSHORT[x]]['line']))}</span></div></a>" for x in g[5] if BYSHORT[x] != k)
    return f"<h2>More {h(g[2].lower())} apps</h2><div class='grid'>{cards}</div><p style='margin-top:14px'><a href='/apps/{g[0]}/'>All {h(g[2].lower())} apps</a></p>"


def hub_page(g):
    gs, title, short, intro, fb, shorts = g
    url = f"{CANON}/apps/{gs}/"
    items = []
    for x in shorts:
        k = BYSHORT[x]; a = APPS[k]; s_ = slug(a); free = a.get("free", True)
        items.append(f"<section class='box' style='--a:{a['color']};padding:18px 20px 16px'><a href='/apps/{s_}/'><img class='card' style='margin:0 0 12px' loading='lazy' width='1200' height='630' src='{RAW}/pin-ideas/og/{s_}.jpg' alt='{h(a['name'])} on iPhone: {h(SHOW[k]['h'])}'></a>"
                     f"<h2 style='margin:6px 0 6px'><a href='/apps/{s_}/' style='text-decoration:none'>{h(a['name'])}</a></h2><p>{h(cap(a['line']))}.</p>"
                     f"<p><a class='btn' href='{h(store(k, 'app-hub'))}'>{'Get it free on the App Store' if free else 'Get it on the App Store'}</a> &nbsp; <a href='/apps/{s_}/'>Screenshots and details</a></p></section>")
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "name": title, "description": intro, "url": url, "publisher": {"@type": "Organization", "name": "Honest Little Apps", "url": HOME + "/"}},
        {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": APPS[BYSHORT[x]]["name"], "url": f"{CANON}/apps/{slug(APPS[BYSHORT[x]])}/"} for i, x in enumerate(shorts)]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Honest Little Apps", "item": HOME + "/"},
            {"@type": "ListItem", "position": 2, "name": "Apps", "item": CANON + "/apps/"},
            {"@type": "ListItem", "position": 3, "name": short, "item": url}]}]}
    og = f"{RAW}/pin-ideas/og/{slug(APPS[BYSHORT[shorts[0]]])}.jpg"
    return (f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{h(title)} | Honest Little Apps</title>"
            f"<meta name='description' content='{h(intro)}'><link rel='canonical' href='{url}'><meta property='og:type' content='website'><meta property='og:title' content='{h(title)}'>"
            f"<meta property='og:description' content='{h(intro)}'><meta property='og:url' content='{url}'><meta property='og:image' content='{og}'><meta property='og:site_name' content='Honest Little Apps'>"
            f"<meta name='twitter:card' content='summary_large_image'><link rel='icon' href='{HOME}/favicon.png'><style>{CSS}</style><script type='application/ld+json'>{json.dumps(ld, ensure_ascii=False)}</script></head>"
            f"<body><div class='w'><header class='top'><a href='{HOME}/'>Honest Little Apps</a> › <a href='/apps/'>Apps</a></header><h1>{h(title)}</h1>"
            f"<p class='lead' style='margin-top:10px'>{h(intro)} {len(shorts)} apps, each shown with real screenshots.</p>{''.join(items)}"
            f"<p>Follow this collection on <a href='{fb}'>Flipboard</a>.</p>"
            f"<footer><p>Made by <a href='{HOME}/'>Honest Little Apps</a>, a small iPhone app studio. Screenshots are from each app's App Store page.</p>"
            f"<p><a href='/apps/'>All apps</a> · <a href='/'>Idea lists</a> · <a href='/printables/'>Free printables</a></p></footer></div><script>{JS}</script></body></html>")


def app_page(k, a):
    x = LK[k]; s = slug(a); free = a.get("free", True); url = f"{CANON}/apps/{s}/"
    og = f"{RAW}/pin-ideas/og/{s}.jpg"
    shots = [re.sub(r"/[^/]+$", "/600x1300bb.jpg", u) for u in x.get("screenshotUrls", [])[:5]]
    genre = x.get("primaryGenreName", "Apps"); ios = x.get("minimumOsVersion", "")
    title = f"{a['name']} for iPhone | Honest Little Apps"
    desc = f"{a['name']} is {a['line']}. {'Free on' if free else 'On'} the App Store for iPhone, from Honest Little Apps."[:300]
    ex = extras(k)
    faq = [(f"What is {a['short']}?", f"{a['name']} is {a['line']}. It is an iPhone app made by Honest Little Apps, a small independent app studio."),
           (f"Is {a['short']} free?", f"Yes. {a['name']} is free to download from the App Store." if free else f"{a['name']} is a paid app. The App Store page shows the current price before you buy."),
           (f"What do I need to run {a['short']}?", f"An iPhone" + (f" with iOS {ios} or later" if ios else "") + ". It is available on the App Store.")]
    if ex:
        faq.append((f"Are there free extras for {a['short']}?", f"Yes. Honest Little Apps publishes free idea lists and one-page printable PDFs that go with {a['short']}. They are linked on this page and need no sign-up."))
    ld = {"@context": "https://schema.org", "@graph": [
        dict({"@type": "SoftwareApplication", "name": a["name"], "operatingSystem": "iOS", "applicationCategory": genre, "description": cap(a["line"]) + ".",
              "url": url, "installUrl": f"https://apps.apple.com/app/id{k}", "image": og, "screenshot": shots[:3],
              "publisher": {"@type": "Organization", "name": "Honest Little Apps", "url": HOME + "/"}},
             **({"offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}} if free else {})),
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": t}} for q, t in faq]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Honest Little Apps", "item": HOME + "/"},
            {"@type": "ListItem", "position": 2, "name": "Apps", "item": CANON + "/apps/"},
            {"@type": "ListItem", "position": 3, "name": a["name"], "item": url}]}]}
    btn = f"<a class='btn' href='{h(store(k))}'>{'Get it free on the App Store' if free else 'Get it on the App Store'}</a>"
    return (f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{h(title)}</title><meta name='description' content='{h(desc)}'><link rel='canonical' href='{url}'><meta name='apple-itunes-app' content='app-id={k}'>"
            f"<meta property='og:type' content='website'><meta property='og:title' content='{h(a['name'])}: {h(SHOW[k]['h'])}'><meta property='og:description' content='{h(desc)}'>"
            f"<meta property='og:url' content='{url}'><meta property='og:image' content='{og}'><meta property='og:image:width' content='1200'><meta property='og:image:height' content='630'>"
            f"<meta property='og:site_name' content='Honest Little Apps'><meta name='twitter:card' content='summary_large_image'><meta name='twitter:image' content='{og}'>"
            f"<link rel='icon' href='{HOME}/favicon.png'><link rel='apple-touch-icon' href='{HOME}/apple-touch-icon.png'>"
            f"<style>{CSS}</style><script type='application/ld+json'>{json.dumps(ld, ensure_ascii=False)}</script></head>"
            f"<body style='--a:{a['color']}'><div class='w'><header class='top'><a href='{HOME}/'>Honest Little Apps</a> › <a href='/apps/'>Apps</a></header>"
            f"<div class='hero'><img width='96' height='96' src='{RAW}/icons/{k}.jpg' alt='{h(a['name'])} app icon'><div><h1>{h(a['name'])}</h1><p class='meta'>iPhone app · {h(genre)} · {'Free' if free else 'Paid'}</p></div></div>"
            f"<p class='lead'>{h(cap(a['line']))}.</p>{btn}"
            f"<img class='card' width='1200' height='630' src='{og}' alt='{h(a['name'])} on iPhone: {h(SHOW[k]['h'])}'>"
            f"<h2>Screenshots</h2><div class='shots'>" + "".join(f"<img loading='lazy' height='440' src='{h(u)}' alt='{h(a['name'])} iPhone screenshot {i + 1}'>" for i, u in enumerate(shots)) + "</div>"
            f"<h2>About {h(a['short'])}</h2><div class='box'>{about(k)}</div><p>{btn}</p>"
            + (f"<h2>Free extras that go with {h(a['short'])}</h2><ul>{''.join(ex[:10])}</ul>" if ex else "")
            + related(k)
            + "<h2>Common questions</h2>" + "".join(f"<h3>{h(q)}</h3><p>{h(t)}</p>" for q, t in faq)
            + f"<footer><p>Made by <a href='{HOME}/'>Honest Little Apps</a>, a small iPhone app studio. Screenshots are from the app's App Store page.</p>"
              f"<p><a href='/apps/'>All apps</a> · <a href='/'>Idea lists</a> · <a href='/printables/'>Free printables</a> · <a href='{HOME}/calendars/'>Free calendars</a></p></footer></div><script>{JS}</script></body></html>")


def site(out):
    os.makedirs(f"{out}/apps", exist_ok=True)
    urls, groups = [f"{CANON}/apps/"], {}
    for k, a in APPS.items():
        s = slug(a)
        os.makedirs(f"{out}/apps/{s}", exist_ok=True)
        open(f"{out}/apps/{s}/index.html", "w", encoding="utf-8").write(app_page(k, a))
        urls.append(f"{CANON}/apps/{s}/")
        groups.setdefault(GROUP_OF[k][0], []).append((k, a, s))
    t = f"{len(APPS)} Small, Useful iPhone Apps"
    dsc = "Every iPhone app from Honest Little Apps on one page: bedtime and focus tools, Bible study, calm number puzzles, learning games, and planners for work and home. Real screenshots, plain descriptions."
    for g in GROUPS:
        os.makedirs(f"{out}/apps/{g[0]}", exist_ok=True)
        open(f"{out}/apps/{g[0]}/index.html", "w", encoding="utf-8").write(hub_page(g))
        urls.append(f"{CANON}/apps/{g[0]}/")
    name = {g[0]: g for g in GROUPS}
    secs = "".join(f"<h2><a href='/apps/{g}/' style='text-decoration:none'>{h(name[g][2])}</a></h2><div class='grid'>" + "".join(
        f"<a class='app' href='/apps/{s}/'><img loading='lazy' width='58' height='58' src='{RAW}/icons/{k}.jpg' alt=''><div><b>{h(a['name'])}</b><span>{h(cap(a['line']))}</span></div></a>" for k, a, s in v) + "</div>"
        for g, v in sorted(groups.items(), key=lambda t: [x[0] for x in GROUPS].index(t[0])))
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": t, "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": APPS[k]["name"], "url": u}
                                                                                               for i, (k, u) in enumerate(zip(APPS.keys(), urls[1:len(APPS) + 1]))]}
    open(f"{out}/apps/index.html", "w", encoding="utf-8").write(
        f"<!doctype html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{h(t)} | Honest Little Apps</title>"
        f"<meta name='description' content='{h(dsc)}'><link rel='canonical' href='{CANON}/apps/'><meta property='og:title' content='{h(t)}'><meta property='og:description' content='{h(dsc)}'>"
        f"<meta property='og:image' content='{RAW}/pin-ideas/og/{slug(next(iter(APPS.values())))}.jpg'><meta name='twitter:card' content='summary_large_image'>"
        f"<link rel='icon' href='{HOME}/favicon.png'><style>{CSS}</style><script type='application/ld+json'>{json.dumps(ld, ensure_ascii=False)}</script></head>"
        f"<body><div class='w'><header class='top'><a href='{HOME}/'>Honest Little Apps</a></header><h1>{h(t)}</h1><p class='lead' style='margin-top:10px'>{h(dsc)}</p>{secs}"
        f"<footer><p>Made by <a href='{HOME}/'>Honest Little Apps</a>, a small iPhone app studio.</p><p><a href='/'>Idea lists</a> · <a href='/printables/'>Free printables</a></p></footer></div></body></html>")
    # extend the files build.py wrote
    sm = open(f"{out}/sitemap.xml").read()
    add = "".join(f"<url><loc>{u}</loc><lastmod>{today.isoformat()}</lastmod></url>" for u in urls if u not in sm)
    open(f"{out}/sitemap.xml", "w").write(sm.replace("</urlset>", add + "</urlset>"))
    ll = open(f"{out}/llms.txt", encoding="utf-8").read()
    if "## App pages" not in ll:
        ll += "\n## App pages\n\n" + "\n".join(f"- [{a['name']}]({CANON}/apps/{slug(a)}/): {cap(a['line'])}. Screenshots, description and common questions." for a in APPS.values()) + "\n"
        open(f"{out}/llms.txt", "w", encoding="utf-8").write(ll)
    ix = open(f"{out}/index.html", encoding="utf-8").read()
    if "/apps/" not in ix:
        ix = ix.replace("<footer>", "<p style='margin-top:12px'><a class='pdfbtn' style='--a:#2b2b2e' href='/apps/'>See all " + str(len(APPS)) + " apps</a></p><footer>", 1)
        open(f"{out}/index.html", "w", encoding="utf-8").write(ix)
    import glob
    for f in glob.glob(f"{out}/*/index.html"):      # guide pages: app names link to their app pages
        if "/apps/" in f or "/printables/" in f:
            continue
        t = open(f, encoding="utf-8").read(); n0 = t
        for a in APPS.values():
            t = t.replace(f"<p><b>{h(a['name'])}</b> is ", f"<p><b><a href='/apps/{slug(a)}/'>{h(a['name'])}</a></b> is ")
        if t != n0:
            open(f, "w", encoding="utf-8").write(t)
    print("app pages:", len(APPS), "hubs:", len(GROUPS), "sitemap urls:", open(f"{out}/sitemap.xml").read().count("<loc>"))


if __name__ == "__main__":
    if sys.argv[1] == "cards":
        cards(set(sys.argv[2:]))
    else:
        site(sys.argv[2])
